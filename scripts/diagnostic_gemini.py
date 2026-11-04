"""US25 : diagnostic du délai Gemini par paliers (consigne 18). Chaque palier n'a lieu que si le précédent a réussi.

Usage (service Docker « fumee », le seul qui reçoit AGRO_GEMINI_CLE et AGRO_GEMINI_MODELE depuis .env) :
    docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py --appel-reel-diagnostic-confirme-par-saliou
* Palier 1 : appel minimal (instruction fixe seule, demande triviale, aucune question du jeu ni passage), low, 60 s ;
* Palier 2 : question F1 complète par la chaîne de l'assistant (3 passages, alias, journal), low, 90 s ;
* Palier 3 : même question, medium (défaut supposé), 90 s ;
* Palier 4 : les 5 questions de docs/rag/questions_fumee.csv (vérifications de la consigne 17), low, 90 s,
  SEULEMENT si les paliers 1 et 2 ont réussi en moins de 30 s chacun.
Garde-fous : drapeau exigé ; présence des variables sans valeur affichée ; au plus PLAFOND_APPELS appels HTTP pour
tout le diagnostic ; arrêt à la première réponse non-200 ou au premier dépassement de délai ; aucune relance ; une
seule exécution (état dans artefacts/diagnostic_gemini/, ignoré par Git). Un appel par niveau : pas une médiane.
Sortie : docs/resultats/diagnostic_gemini.md (identifiants de parcelle remplacés par leur alias).

Série 2 (consigne 19), nouvelle exécution décidée par Saliou et désignée explicitement :
    docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py \\
        --appel-reel-diagnostic-confirme-par-saliou --serie consigne19
* Palier 2 bis : question F1 complète, low, sans température (D-74), 90 s ;
* Palier 3 : même question, medium, 90 s, seulement si le palier 2 bis a réussi ;
* Essai de fumée : les 5 questions, low, 90 s, seulement si 2 bis a réussi en moins de 30 s et 3 a réussi.
Même plafond (12 appels pour la série), mêmes arrêts ; état séparé dans artefacts/diagnostic_gemini/<série>/ ; taille
et generationConfig de chaque corps envoyé notés. Sorties : docs/resultats/diagnostic_gemini_serie2.md et, si l'essai
a lieu, docs/resultats/essai_fumee_gemini_serie2.md.

Série 3 (consigne 20) :
    docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py \\
        --appel-reel-diagnostic-confirme-par-saliou --serie consigne20 --modele gemini-3.8-flash
* --modele remplace AGRO_GEMINI_MODELE pour la série seulement (le .env n'est pas modifié) ;
* Palier 2 ter : F1, low, 90 s. Réussi en moins de 30 s : palier 3 (medium) puis essai de fumée sur ce modèle ;
* échec de DISPONIBILITÉ (503, 500, 504, 429, délai) : pause de 60 s enregistrée, UN appel avec le modèle de repli
  suivant (MODELES_DE_REPLI) ; s'il répond, seul l'essai de fumée est enchaîné sur ce modèle ;
* erreur de CONFIGURATION (400, 401, 403, 404) ou autre : STOP immédiat, corps de l'erreur recopié.
Relance et repli D-75 désactivés ; 12 appels HTTP au plus ; chaque appel journalisé (heure UTC, modèle, réflexion,
code, temps, jetons, corps d'erreur sans la clé ni les en-têtes). Sorties : docs/resultats/diagnostic_gemini_serie3.md
et, si l'essai a lieu, docs/resultats/essai_fumee_gemini_serie3.md.

Série 4 (consigne 21) : F4 et F5 seulement, sur le modèle de D-76 :
    docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py \\
        --appel-reel-diagnostic-confirme-par-saliou --serie consigne21 --modele gemini-3.6-flash
Réflexion low, 90 s, limiteur partagé (D-77), relance et repli désactivés, 6 appels HTTP au plus, arrêt à la
première erreur ; texte brut du LLM et cause de l'écart (D-70, D-72, langue) gardés pour les questions de parcelle.
Sortie : docs/resultats/essai_fumee_gemini_serie4.md.

Série du modèle de relais (consigne 23) : F1 et F2 seulement, 3 appels HTTP au plus, même chemin et mêmes arrêts :
    docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py \\
        --appel-reel-diagnostic-confirme-par-saliou --serie consigne23 --modele gemini-3.5-flash-lite
Sortie : docs/resultats/essai_modele_relais.md.
"""

import json
import os
import re
import sys
import time
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

import essai_fumee_gemini as E  # noqa: E402
import evaluer_questions_reference as Q  # noqa: E402

from agroprevision.rag.agent import UNITE_DE_RENDEMENT, _lire, contient_un_nombre, sans_accents  # noqa: E402
from agroprevision.rag.chaine import (  # noqa: E402
    CONSIGNE_SYSTEME,
    STATUTS_CONFIGURATION,
    STATUTS_DISPONIBILITE,
    ClientGemini,
    ErreurLLM,
    Journal,
    creer_transport_httpx,
    est_francais,
)

DRAPEAU = "--appel-reel-diagnostic-confirme-par-saliou"
PLAFOND_APPELS = 12
DEMANDE_TRIVIALE = "Réponds en un seul mot : de quelle couleur est le ciel par beau temps ?"
SEUIL_PALIER4_S = 30.0
PALIERS = {1: ("appel minimal (instruction fixe et demande triviale)", "low", 60.0),
           2: ("question F1 complète (3 passages, alias, journal)", "low", 90.0),
           3: ("question F1 complète, niveau moyen", "medium", 90.0),
           4: ("essai de fumée, 5 questions de test", "low", 90.0)}
PROUVE = {
    1: ("si réussi : la clé, le modèle, le réseau du conteneur et le format de la requête sont acceptés ; temps d'un appel "
        "minimal", "la latence sur un vrai prompt ; une seule mesure, pas une médiane"),
    2: ("si réussi : la question F1 complète aboutit en low ; temps et jetons de CET appel",
        "la qualité de la réponse ; une médiane ; le délai du premier jeton"),
    3: ("si réussi : l'écart de temps entre low et medium sur la même question, un appel chacun",
        "une différence stable (un appel par niveau ; ordre fixe low puis medium, effets de cache inconnus)"),
    4: ("si réussi : le circuit complet (chaîne, agent, alias, gabarit, refus) avec un vrai LLM sur 5 questions de test",
        "EVA-01 à 05 (20 questions de référence non écrites), ENF-02 (pas de médiane), la qualité"),
}
PISTES_PALIER_1 = ("Le problème ne vient alors ni du prompt ni de F1. Trois pistes, sans en privilégier une : réseau de "
                   "l'hôte ou du conteneur ; clé ou projet Google ; modèle ou quota. Proposition : tester la clé et le "
                   "modèle dans Google AI Studio.")

# Série 2 (consigne 19) : nouvelle exécution décidée par Saliou, désignée par --serie et journalisée ; état séparé
SERIE = "--serie"
SERIES = ("consigne19", "consigne20", "consigne21", "consigne23")
REPERE_AI_STUDIO_S = 3.5             # test manuel de Saliou, AI Studio, 01/11/2026 vers 19:10 UTC (une mesure, à l'œil)
PALIERS_SERIE2 = {"2bis": ("question F1 complète (3 passages, alias, journal), sans température", "low", 90.0),
                  "3": ("question F1 complète, niveau moyen, sans température", "medium", 90.0),
                  "fumee": ("essai de fumée, 5 questions de test", "low", 90.0)}
PROUVE_SERIE2 = {
    "2bis": ("si réussi : la question F1 complète aboutit par notre chemin (conteneur, client httpx, sans température) ; "
             "temps et jetons de CET appel", "que la température était la cause (d'autres choses ont changé : heure, "
             "césures retirées, état du service de Google) ; une médiane ; le délai du premier jeton ; la qualité"),
    "3": ("si réussi : l'écart de temps entre low et medium sur la même question, un appel chacun",
          "une différence stable (un appel par niveau ; ordre fixe low puis medium, effets de cache inconnus)"),
    "fumee": ("si réussi : le circuit complet (chaîne, agent, alias, gabarit, refus) avec un vrai LLM sur 5 questions de "
              "test", "EVA-01 à 05 (20 questions de référence non écrites), ENF-02 (pas de médiane), la qualité"),
}
PISTES_SERIE2 = ["taille de la requête envoyée depuis le conteneur ;", "réseau de l'hôte (ou du conteneur) ;",
                 "quota ou projet Google de la clé, différent de celui d'AI Studio ;",
                 "en-têtes ou protocole du client HTTP (httpx, HTTP/1.1).",
                 "Test proposé à Saliou, sans appel compté ici : la même requête envoyée depuis l'hôte, hors Docker, ou "
                 "la clé du projet testée dans AI Studio."]


def sommer(jetons: list[dict[str, int]]) -> dict[str, int]:
    total: dict[str, int] = {}
    for j in jetons:
        for k, v in j.items():
            total[k] = total.get(k, 0) + v
    return total


def mesurer(n_appels: int, n_jetons: int, n_statuts: int, compteur: E.Compteur) -> dict[str, Any]:
    statuts = compteur.statuts[n_statuts:]
    return {"appels_http": compteur.appels - n_appels, "jetons": sommer(compteur.jetons[n_jetons:]),
            "statut_http": statuts[-1] if statuts else None}


def palier_minimal(client: ClientGemini, compteur: E.Compteur, journal: Journal) -> dict[str, Any]:
    messages = [{"role": "utilisateur", "contenu": DEMANDE_TRIVIALE}]
    n_appels, n_jetons, n_statuts = compteur.appels, len(compteur.jetons), len(compteur.statuts)
    journal.noter(client.nom, CONSIGNE_SYSTEME, messages)
    debut = time.monotonic()
    try:
        texte: str | None = client.generer(CONSIGNE_SYSTEME, messages)
    except ErreurLLM as erreur:
        texte = None
        if compteur.erreur is None:
            compteur.erreur = {"statut": 200, "message": str(erreur)}
    duree = time.monotonic() - debut
    return {**mesurer(n_appels, n_jetons, n_statuts, compteur), "temps_total_s": round(duree, 3), "reponse": texte,
            "erreur": compteur.erreur, "reussi": texte is not None and compteur.erreur is None}


def palier_question(q: dict[str, str], ctx: Any, client: ClientGemini, compteur: E.Compteur, journal: Journal) -> dict:
    n_statuts = len(compteur.statuts)
    r = E.poser(q, ctx, client, compteur, journal)
    statuts = compteur.statuts[n_statuts:]
    return {**r, "statut_http": statuts[-1] if statuts else None,
            "reussi": "reponse_affichee" in r and compteur.erreur is None}


def ligne_tableau(n: int, p: dict[str, Any] | None, raison: str = "") -> str:
    description, niveau, delai = PALIERS[n]
    if p is None:
        return f"| {n} | {description} | {niveau} | {delai:.0f} s | — | — | — | — | non lancé : {raison} |"
    jetons = json.dumps(p["jetons"], ensure_ascii=False) if p["jetons"] else "non renvoyés"
    statut = p["statut_http"] if p["statut_http"] is not None else "aucun"
    resultat = "réussi" if p["reussi"] else f"échec : {p['erreur']['message'] if p.get('erreur') else 'arrêté'}"
    return (f"| {n} | {description} | {niveau} | {delai:.0f} s | {statut} | {p['temps_total_s']} s | {p['appels_http']} "
            f"| {jetons} | {resultat} |")


def rapport_md(sortie: dict[str, Any], questions: list[dict[str, str]]) -> str:
    p, raisons = sortie["paliers"], sortie["raisons"]
    lignes = ["# Diagnostic du délai Gemini (consigne 18) : sorties réelles", "",
              f"> Généré par `scripts/diagnostic_gemini.py` le {sortie['date_utc']}. Modèle : `{sortie['modele']}`. "
              f"Appels HTTP : {sortie['appels_http']} sur {PLAFOND_APPELS} autorisés. Un appel par palier et par niveau : "
              "ce sont des mesures isolées, PAS des médianes. Aucune cause n'est avancée sans mesure.", "",
              "| Palier | Contenu | Réflexion | Délai de lecture | Code HTTP | Temps total | Appels | Jetons (champs de Google) "
              "| Résultat |", "|---|---|---|---|---|---|---|---|---|"]
    for n in (1, 2, 3):
        lignes.append(ligne_tableau(n, p.get(str(n)), raisons.get(str(n), "")))
    if "4" in p:
        lignes.append(ligne_tableau(4, p["4"]))
    else:
        lignes.append(ligne_tableau(4, None, raisons.get("4", "")))
    if sortie["erreur"]:
        e = sortie["erreur"]
        origine = f"Code HTTP : {e['statut']} ; message de Google" if e["statut"] not in (None, 200) else "Erreur locale"
        lignes += ["", "## Arrêt sur erreur", "", f"- {origine} : {e['message']}"]
    if "1" in p and not p["1"]["reussi"]:
        lignes += ["", PISTES_PALIER_1]
    lignes += ["", "## Ce que chaque palier prouve et ne prouve pas", ""]
    lignes += [f"- **Palier {n}** : prouve, {PROUVE[n][0]} ; ne prouve pas : {PROUVE[n][1]}." for n in PALIERS]
    lignes += ["", "## Réponses reçues (à relire, aucune conclusion de qualité)", ""]
    if "1" in p:
        lignes += [f"**Palier 1** : {p['1']['reponse'] if p['1']['reponse'] is not None else '(aucune)'}", ""]
    for n in ("2", "3"):
        if n in p:
            texte = E.en_alias(p[n].get("reponse_affichee", "(aucune)"), p[n]["question"])
            citations = "; ".join(f"{c['doc_id']} p. {c['pages']}" for c in p[n].get("citations", [])) or "aucune"
            lignes += [f"**Palier {n}** (mode `{p[n].get('mode', '—')}`, citations : {citations}) :", ""]
            lignes += [f"> {x}" for x in texte.split("\n")] + [""]
    if "4" in p:
        fumee = E.rapport_md({"date_utc": sortie["date_utc"], "modele": sortie["modele"], "tentative": 1,
                              "appels_http": p["4"]["appels_http"], "appels_cumules": sortie["appels_http"],
                              "erreur": None, "questions": p["4"]["questions"], "verifications_globales": {}})
        corps = fumee.split("\n## ", 1)[1].split("\n## Vérifications globales", 1)[0]
        lignes += ["## Palier 4 : détail des 5 questions", ""] + ["### " + corps.replace("\n## ", "\n### ")]
    lignes += ["", "## Vérifications globales", "", "| Vérification | Résultat |", "|---|---|"]
    lignes += [f"| {k} | {'oui' if v else 'non'} |" for k, v in sortie["verifications_globales"].items()]
    lignes += ["", "## Non mesuré", "", "- délai du premier jeton (envoi progressif non implémenté) ;",
               "- temps à froid et à chaud, médiane (un seul appel par palier) ;",
               "- qualité des réponses (réservée à Saliou et aux 20 questions de référence) ;",
               "- seuil de refus : NON réglé sur ce diagnostic.", ""]
    return "\n".join(lignes)


def ligne_serie2(n: str, p: dict[str, Any] | None, raison: str = "") -> str:
    description, niveau, delai = PALIERS_SERIE2[n]
    nom = "2 bis" if n == "2bis" else ("fumée" if n == "fumee" else n)
    if p is None:
        return f"| {nom} | {description} | {niveau} | {delai:.0f} s | — | — | — | — | — | — | non lancé : {raison} |"
    jetons = json.dumps(p["jetons"], ensure_ascii=False) if p["jetons"] else "non renvoyés"
    statut = p["statut_http"] if p["statut_http"] is not None else "aucun"
    tailles = ", ".join(str(e["octets_corps"]) for e in p["envois"]) or "—"
    configs = "; ".join(sorted({json.dumps(e["generationConfig"], ensure_ascii=False) for e in p["envois"]})) or "—"
    resultat = "réussi" if p["reussi"] else f"échec : {p['erreur']['message'] if p.get('erreur') else 'arrêté'}"
    return (f"| {nom} | {description} | {niveau} | {delai:.0f} s | {statut} | {p['temps_total_s']} s | {p['appels_http']} "
            f"| {tailles} | `{configs}` | {jetons} | {resultat} |")


def rapport_serie2_md(sortie: dict[str, Any]) -> str:
    p, raisons = sortie["paliers"], sortie["raisons"]
    lignes = [f"# Diagnostic du délai Gemini, série 2 (consigne 19, série `{sortie['serie']}`) : sorties réelles", "",
              f"> Généré par `scripts/diagnostic_gemini.py {SERIE} {sortie['serie']}` le {sortie['date_utc']}. Modèle : "
              f"`{sortie['modele']}`. Appels HTTP : {sortie['appels_http']} sur {PLAFOND_APPELS} autorisés. Différences "
              "avec la série 1 (consigne 18) : aucune température envoyée (D-74, proposée) ; césures invisibles retirées à "
              "l'extraction du corpus ; heure et jour différents. Un appel par palier et par niveau : mesures isolées, PAS "
              "des médianes. Taille du corps : JSON sérialisé localement, en octets UTF-8.", "",
              "| Palier | Contenu | Réflexion | Délai de lecture | Code HTTP | Temps total | Appels | Taille du corps "
              "(octets) | generationConfig envoyé | Jetons (champs de Google) | Résultat |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    lignes += [ligne_serie2(n, p.get(n), raisons.get(n, "")) for n in PALIERS_SERIE2]
    lignes += ["", "## Repère externe (ce n'est pas la même mesure)", "",
               f"- Google AI Studio, test manuel de Saliou le 01/11/2026 vers 19:10 UTC, mêmes instructions et même message "
               f"que le palier 2, réflexion low, outils désactivés : réponse correcte en {REPERE_AI_STUDIO_S} s (une "
               "mesure, lue sur l'interface).",
               "- Palier 2 bis : " + (f"{p['2bis']['temps_total_s']} s, mesuré par une horloge monotone autour de toute "
                                      "la chaîne (recherche locale comprise, conteneur, client httpx, réseau de l'hôte)."
                                      if "2bis" in p else "non mesuré.")]
    if sortie["erreur"]:
        e = sortie["erreur"]
        origine = f"Code HTTP : {e['statut']} ; message de Google" if e["statut"] not in (None, 200) else "Erreur locale"
        lignes += ["", "## Arrêt sur erreur", "", f"- {origine} : {e['message']}"]
    if "2bis" in p and not p["2bis"]["reussi"]:
        lignes += ["", "## Pistes restantes (aucune privilégiée, aucune prouvée)", ""] + [f"- {x}" for x in PISTES_SERIE2]
    lignes += ["", "## Ce que chaque palier prouve et ne prouve pas", ""]
    lignes += [f"- **{n}** : prouve, {PROUVE_SERIE2[n][0]} ; ne prouve pas : {PROUVE_SERIE2[n][1]}." for n in PALIERS_SERIE2]
    lignes += ["", "## Réponses reçues (à relire, aucune conclusion de qualité)", ""]
    for n in ("2bis", "3"):
        if n in p:
            texte = E.en_alias(p[n].get("reponse_affichee", "(aucune)"), p[n]["question"])
            citations = "; ".join(f"{c['doc_id']} p. {c['pages']}" for c in p[n].get("citations", [])) or "aucune"
            lignes += [f"**Palier {n}** (mode `{p[n].get('mode', '—')}`, citations : {citations}) :", ""]
            lignes += [f"> {x}" for x in texte.split("\n")] + [""]
    if "fumee" in p:
        lignes += ["## Essai de fumée : bilan (détail dans `docs/resultats/essai_fumee_gemini_serie2.md`)", "",
                   "| Question | Mode | Temps total | Appels | Jetons | Toutes les vérifications |", "|---|---|---|---|---|---|"]
        for r in p["fumee"]["questions"]:
            if "reponse_affichee" not in r:
                lignes.append(f"| {r['id']} | non traitée | — | — | — | — |")
                continue
            verifs = "oui" if all(r["verifications"].values()) else "non : " + ", ".join(
                k for k, v in r["verifications"].items() if not v)
            lignes.append(f"| {r['id']} | `{r['mode']}` | {r['temps_total_s']} s | {r['appels_http']} | "
                          f"{json.dumps(r['jetons'], ensure_ascii=False) if r['jetons'] else 'non renvoyés'} | {verifs} |")
    lignes += ["", "## Vérifications globales", "", "| Vérification | Résultat |", "|---|---|"]
    lignes += [f"| {k} | {'oui' if v else 'non'} |" for k, v in sortie["verifications_globales"].items()]
    lignes += ["", "## Non mesuré", "", "- délai du premier jeton (envoi progressif non implémenté) ;",
               "- temps à froid et à chaud, médiane (un seul appel par palier) ;",
               "- la cause du blocage de la série 1 : aucune n'est démontrée par une série réussie ;",
               "- qualité des réponses (réservée à Saliou et aux 20 questions de référence) ;",
               "- seuil de refus : NON réglé sur ce diagnostic.", ""]
    return "\n".join(lignes)


def main_serie2(serie: str, env: dict[str, str], fabrique: Callable[[float], Any], racine: Path,
                preparation: Callable[[Path, list[dict[str, str]]], Any], sortie_reseau: Callable[[], str | None]) -> int:
    dossier = racine / "artefacts" / "diagnostic_gemini" / serie
    etat = E.lire_etat(dossier / "etat.json")
    if etat["tentatives"] >= 1:
        print(f"Arrêt : série {serie} déjà lancée ; une seule exécution réelle par série.")
        return 4
    questions = E.charger_questions(racine / "docs" / "rag" / "questions_fumee.csv")
    raison = sortie_reseau()
    if raison:
        print(f"Arrêt : {raison}. Aucun contournement.")
        return 5
    print(f"Série : {serie}")
    etat.update({"tentatives": 1, "serie": serie})
    E.ecrire_json(dossier / "etat.json", etat)               # compté AVANT le premier appel
    cle = env["AGRO_GEMINI_CLE"]
    envois: list[dict[str, Any]] = []                         # taille et generationConfig de chaque corps envoyé, sans clé

    def notee(delai: float) -> Any:
        transport = fabrique(delai)

        def envoyer(url: str, entetes: dict[str, str], corps: dict[str, Any]) -> Any:
            envois.append({"delai_lecture_s": delai,
                           "octets_corps": len(json.dumps(corps, ensure_ascii=False).encode("utf-8")),
                           "generationConfig": corps.get("generationConfig"),
                           "temperature_envoyee": "temperature" in corps.get("generationConfig", {})})
            return transport(url, entetes, corps)
        return envoyer

    compteur = E.Compteur(notee(PALIERS_SERIE2["2bis"][2]), 0, cle, plafond=PLAFOND_APPELS)
    journal = Journal(dossier / "journal_prompts.jsonl")
    paliers: dict[str, Any] = {}
    raisons: dict[str, str] = {}

    def client(n: str) -> ClientGemini:
        _, niveau, delai = PALIERS_SERIE2[n]
        compteur.transport = notee(delai)
        return ClientGemini(env, transport=compteur, reflexion=niveau, delai_lecture=delai, relance=E.RELANCE_ET_REPLI)

    def palier(n: str, q: dict[str, str], ctx: Any) -> dict[str, Any]:
        debut = len(envois)
        return {**palier_question(q, ctx, client(n), compteur, journal), "envois": envois[debut:]}

    modele = env["AGRO_GEMINI_MODELE"]
    with preparation(racine, questions) as ctx:
        f1 = next(q for q in questions if q["id"] == "F1")
        paliers["2bis"] = palier("2bis", f1, ctx)
        if not paliers["2bis"]["reussi"]:
            raisons.update({"3": "palier 2 bis en échec (STOP)", "fumee": "palier 2 bis en échec (STOP)"})
        else:
            paliers["3"] = palier("3", f1, ctx)
            if not paliers["3"]["reussi"]:
                raisons["fumee"] = "arrêt sur erreur au palier 3 (aucune relance)"
            elif paliers["2bis"]["temps_total_s"] >= SEUIL_PALIER4_S:
                raisons["fumee"] = f"palier 2 bis à {SEUIL_PALIER4_S:.0f} s ou plus"
            else:
                c, n_appels, n_envois, debut = client("fumee"), compteur.appels, len(envois), time.monotonic()
                resultats = []
                for q in questions:
                    if compteur.erreur is not None:
                        resultats.append({"id": q["id"], "type": q["type"], "question": q["question"],
                                          "attendu_court": q["attendu_court"], "erreur": None})
                        continue
                    resultats.append(E.poser(q, ctx, c, compteur, journal))
                paliers["fumee"] = {"questions": resultats, "appels_http": compteur.appels - n_appels,
                                    "temps_total_s": round(time.monotonic() - debut, 3),
                                    "jetons": sommer([r.get("jetons", {}) for r in resultats]),
                                    "statut_http": compteur.statuts[-1] if compteur.statuts else None,
                                    "envois": envois[n_envois:], "erreur": compteur.erreur,
                                    "reussi": compteur.erreur is None}
    etat["appels"], etat["derniere_erreur"] = compteur.appels, compteur.erreur
    E.ecrire_json(dossier / "etat.json", etat)
    sortie = {"serie": serie, "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "modele": modele,
              "appels_http": compteur.appels, "erreur": compteur.erreur, "paliers": paliers, "raisons": raisons,
              "envois": envois, "verifications_globales": {}}

    def md_fumee(verifications: dict[str, bool]) -> str:
        if "fumee" not in paliers:
            return ""
        texte = E.rapport_md({"date_utc": sortie["date_utc"], "modele": modele, "tentative": 1,
                              "appels_http": paliers["fumee"]["appels_http"], "appels_cumules": compteur.appels,
                              "erreur": paliers["fumee"]["erreur"], "questions": paliers["fumee"]["questions"],
                              "verifications_globales": verifications})
        return (texte.replace("# Essai de fumée Gemini (consigne 17)",
                              f"# Essai de fumée Gemini, série 2 (consigne 19, série `{serie}`)", 1)
                .replace("`scripts/essai_fumee_gemini.py`",
                         f"`scripts/diagnostic_gemini.py {SERIE} {serie}` (réflexion low, sans température)", 1)
                .replace("(cumul de l'essai :", "(cumul de la série, diagnostic compris :", 1))

    fumee_md = md_fumee({})
    texte_journal = journal.chemin.read_text(encoding="utf-8") if journal.chemin and journal.chemin.exists() else ""
    md = rapport_serie2_md(sortie)
    sortie["verifications_globales"] = {
        "aucune_temperature_envoyee": not any(e["temperature_envoyee"] for e in envois),
        "cle_absente_du_journal": cle not in texte_journal,
        "cle_absente_des_erreurs": cle not in json.dumps(compteur.erreur, ensure_ascii=False),
        "cle_absente_des_resultats_et_des_rapports": cle not in json.dumps(paliers, ensure_ascii=False)
        and cle not in md and cle not in fumee_md}
    E.ecrire_json(dossier / "resultats.json", sortie)
    md = rapport_serie2_md(sortie)
    (racine / "docs" / "resultats" / "diagnostic_gemini_serie2.md").write_text(md, encoding="utf-8", newline="\n")
    if fumee_md:
        (racine / "docs" / "resultats" / "essai_fumee_gemini_serie2.md").write_text(
            md_fumee(sortie["verifications_globales"]), encoding="utf-8", newline="\n")
    print(md)
    return 1 if compteur.erreur else 0


# Série 3 (consigne 20) : modèle désigné par --modele (le .env n'est pas modifié), repli de MODÈLE seulement sur une
# erreur de disponibilité (pause enregistrée), journal détaillé de chaque appel HTTP ; relance et repli D-75 désactivés
MODELE = "--modele"
NOM_DE_MODELE = re.compile(r"^[a-z0-9][a-z0-9.\-]{0,63}$")
PALIERS_SERIE3 = {"2ter": ("question F1 complète (3 passages, alias, journal), sans température", "low", 90.0),
                  "3": ("question F1 complète, niveau moyen, sans température", "medium", 90.0),
                  "fumee": ("essai de fumée, 5 questions de test", "low", 90.0)}
MODELES_DE_REPLI = ("gemini-3.6-flash", "gemini-3.5-flash-lite")
PAUSE_MODELE_S = 60.0
CHAMPS_JETONS = ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount")


def nature_erreur(erreur: dict[str, Any] | None) -> str:
    """« disponibilite » (503, 500, 504, 429, délai dépassé), « configuration » (400, 401, 403, 404) ou « autre »."""
    if erreur is None:
        return "aucune"
    if erreur.get("statut") in STATUTS_DISPONIBILITE or (erreur.get("statut") is None
                                                         and "Timeout" in str(erreur.get("message", ""))):
        return "disponibilite"
    if erreur.get("statut") in STATUTS_CONFIGURATION:
        return "configuration"
    return "autre"


def journaliser_appels(transport: Any, appels: list[dict[str, Any]], courant: dict[str, str], cle: str) -> Any:
    """Note chaque appel HTTP : heure UTC de début, palier, modèle, réflexion, code, temps, jetons, corps d'erreur
    de Google (clé retirée ; les en-têtes ne sont jamais notés)."""
    def envoyer(url: str, entetes: dict[str, str], corps: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        config = corps.get("generationConfig", {})
        ligne: dict[str, Any] = {"n": len(appels) + 1, "debut_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "palier": courant["palier"], "modele": url.rsplit("/", 1)[-1].split(":", 1)[0],
                                 "reflexion": config.get("thinkingConfig", {}).get("thinkingLevel"),
                                 "temperature_envoyee": "temperature" in config,
                                 "octets_corps": len(json.dumps(corps, ensure_ascii=False).encode("utf-8"))}
        appels.append(ligne)
        debut = time.monotonic()
        try:
            statut, donnees = transport(url, entetes, corps)
        except Exception as e:
            ligne.update({"statut": None, "temps_s": round(time.monotonic() - debut, 3), "jetons": {},
                          "erreur_google": None, "erreur_locale": type(e).__name__})
            raise
        usage = donnees.get("usageMetadata", {}) if isinstance(donnees, dict) and statut == 200 else {}
        ligne.update({"statut": statut, "temps_s": round(time.monotonic() - debut, 3),
                      "jetons": {k: usage[k] for k in CHAMPS_JETONS if isinstance(usage.get(k), int)},
                      "erreur_google": None if statut == 200 else E.nettoyer(json.dumps(donnees, ensure_ascii=False), cle),
                      "erreur_locale": None})
        return statut, donnees
    return envoyer


def lecture_appel(a: dict[str, Any]) -> tuple[str, str]:
    """Ce qu'un appel prouve et ne prouve pas, d'après ses seules valeurs mesurées."""
    if a["statut"] == 200:
        return (f"Google a répondu 200 avec `{a['modele']}` en {a['temps_s']} s (palier {a['palier']})",
                "une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2")
    if a["statut"] in STATUTS_DISPONIBILITE:
        return (f"Google a refusé CET appel ({a['statut']}) avec `{a['modele']}` à {a['debut_utc']}",
                "l'état du service à une autre heure, la cause du délai de la série 1, un effet de la température")
    if a["statut"] is None:
        return (f"aucune réponse HTTP ({a['erreur_locale']}) en {a['temps_s']} s",
                "la cause (réseau, service, requête) ; un effet de la température")
    return (f"la requête est refusée ({a['statut']}) : clé, modèle ou format, d'après le code",
            "la cause exacte au-delà du message de Google recopié")


def rapport_serie3_md(sortie: dict[str, Any]) -> str:
    appels, pauses = sortie["appels"], sortie["pauses"]
    lignes = [f"# Diagnostic Gemini, série 3 (consigne 20, série `{sortie['serie']}`) : sorties réelles", "",
              f"> Généré par `scripts/diagnostic_gemini.py {SERIE} {sortie['serie']}` le {sortie['date_utc']}. Modèle "
              f"principal de la série : `{sortie['modele_principal']}` (modèle du `.env` non modifié). Appels HTTP : "
              f"{len(appels)} sur {PLAFOND_APPELS} autorisés. Relance et repli D-75 DÉSACTIVÉS (erreur brute mesurée). "
              "Aucune température envoyée (D-74). Un appel par ligne : mesures isolées, PAS des médianes.", "",
              "| N° | Début (UTC) | Palier | Modèle | Réflexion | Code HTTP | Temps total | Jetons entrée / sortie / "
              "réflexion | Taille du corps (octets) | Erreur |", "|---|---|---|---|---|---|---|---|---|---|"]
    for a in appels:
        j = a["jetons"]
        jetons = " / ".join(str(j.get(k, "—")) for k in CHAMPS_JETONS) if j else "non renvoyés"
        erreur = "—" if a["statut"] == 200 else (f"locale : {a['erreur_locale']}" if a["statut"] is None
                                                 else "voir le corps ci-dessous")
        lignes.append(f"| {a['n']} | {a['debut_utc']} | {a['palier']} | `{a['modele']}` | {a['reflexion'] or '—'} | "
                      f"{a['statut'] if a['statut'] is not None else 'aucun'} | {a['temps_s']} s | {jetons} | "
                      f"{a['octets_corps']} | {erreur} |")
    if pauses:
        lignes += ["", "## Pauses enregistrées", ""]
        lignes += [f"- après l'appel {p['apres_appel']} : {p['pause_s']:.0f} s à partir de {p['debut_utc']} ({p['raison']})"
                   for p in pauses]
    corps_erreurs = [a for a in appels if a["erreur_google"]]
    if corps_erreurs:
        lignes += ["", "## Corps d'erreur renvoyés par Google (recopiés, clé et en-têtes exclus)", ""]
        for a in corps_erreurs:
            lignes += [f"Appel {a['n']} (`{a['modele']}`, {a['statut']}) :", "", "```json", a["erreur_google"], "```", ""]
    lignes += ["", "## Repère externe (ce n'est pas la même mesure)", "",
               f"- Google AI Studio, test manuel de Saliou le 01/11/2026 vers 19:10 UTC, réflexion low : {REPERE_AI_STUDIO_S} s "
               "(une mesure, lue sur l'interface, prompt voisin mais pas identique : voir la série 2)."]
    reussis = [a for a in appels if a["palier"] == "2ter" and a["statut"] == 200]
    if reussis:
        lignes.append(f"- Palier 2 ter réussi : {reussis[0]['temps_s']} s pour l'appel HTTP seul (`{reussis[0]['modele']}`).")
    lignes += ["", "## Issue de la série", "", f"- {sortie['issue']}"]
    if sortie["raisons"]:
        lignes += [f"- {k} non lancé : {v}" for k, v in sortie["raisons"].items()]
    lignes += ["", "## Ce que chaque appel prouve et ne prouve pas", ""]
    lignes += [f"- **Appel {a['n']}** : prouve que {lecture_appel(a)[0]} ; ne prouve pas : {lecture_appel(a)[1]}."
               for a in appels]
    reponses = [(n, p) for n, p in sortie["paliers"].items() if n != "fumee" and "reponse_affichee" in p]
    if reponses:
        lignes += ["", "## Réponses reçues (à relire, aucune conclusion de qualité)", ""]
        for n, p in reponses:
            citations = "; ".join(f"{c['doc_id']} p. {c['pages']}" for c in p.get("citations", [])) or "aucune"
            lignes += [f"**{n}** (`{p['modele']}`, mode `{p.get('mode', '—')}`, citations : {citations}) :", ""]
            lignes += [f"> {x}" for x in E.en_alias(p["reponse_affichee"], p["question"]).split("\n")] + [""]
    if "fumee" in sortie["paliers"]:
        f = sortie["paliers"]["fumee"]
        lignes += ["", f"## Essai de fumée sur `{f['modele']}` : bilan (détail dans "
                   "`docs/resultats/essai_fumee_gemini_serie3.md`)", "",
                   "| Question | Mode | Temps total | Appels | Jetons | Toutes les vérifications |", "|---|---|---|---|---|---|"]
        for r in f["questions"]:
            if "reponse_affichee" not in r:
                lignes.append(f"| {r['id']} | non traitée | — | — | — | — |")
                continue
            verifs = "oui" if all(r["verifications"].values()) else "non : " + ", ".join(
                k for k, v in r["verifications"].items() if not v)
            lignes.append(f"| {r['id']} | `{r['mode']}` | {r['temps_total_s']} s | {r['appels_http']} | "
                          f"{json.dumps(r['jetons'], ensure_ascii=False) if r['jetons'] else 'non renvoyés'} | {verifs} |")
    lignes += ["", "## Vérifications globales", "", "| Vérification | Résultat |", "|---|---|"]
    lignes += [f"| {k} | {'oui' if v else 'non'} |" for k, v in sortie["verifications_globales"].items()]
    lignes += ["", "## Non mesuré", "", "- délai du premier jeton (envoi progressif non implémenté) ;",
               "- médiane, temps à froid et à chaud (un appel par ligne) ;",
               "- effet de la température : aucune conclusion (D-74) ;",
               "- qualité des réponses (réservée à Saliou et aux 20 questions de référence) ;",
               "- seuil de refus : NON réglé sur ce diagnostic.", ""]
    return "\n".join(lignes)


def main_serie3(serie: str, env: dict[str, str], fabrique: Callable[[float], Any], racine: Path,
                preparation: Callable[[Path, list[dict[str, str]]], Any], sortie_reseau: Callable[[], str | None],
                modele_demande: str | None, attendre: Callable[[float], None] = time.sleep) -> int:
    dossier = racine / "artefacts" / "diagnostic_gemini" / serie
    etat = E.lire_etat(dossier / "etat.json")
    if etat["tentatives"] >= 1:
        print(f"Arrêt : série {serie} déjà lancée ; une seule exécution réelle par série.")
        return 4
    questions = E.charger_questions(racine / "docs" / "rag" / "questions_fumee.csv")
    raison = sortie_reseau()
    if raison:
        print(f"Arrêt : {raison}. Aucun contournement.")
        return 5
    principal = modele_demande or env["AGRO_GEMINI_MODELE"]
    print(f"Série : {serie} ; modèle principal : {principal}")
    etat.update({"tentatives": 1, "serie": serie})
    E.ecrire_json(dossier / "etat.json", etat)               # compté AVANT le premier appel
    cle = env["AGRO_GEMINI_CLE"]
    appels: list[dict[str, Any]] = []
    pauses: list[dict[str, Any]] = []
    courant = {"palier": "2ter"}
    compteur = E.Compteur(journaliser_appels(fabrique(90.0), appels, courant, cle), 0, cle, plafond=PLAFOND_APPELS)
    journal = Journal(dossier / "journal_prompts.jsonl")
    paliers: dict[str, Any] = {}
    raisons: dict[str, str] = {}
    erreurs: list[dict[str, Any]] = []

    def client(n: str, modele: str, etiquette: str) -> ClientGemini:
        _, niveau, delai = PALIERS_SERIE3[n]
        courant["palier"] = etiquette
        compteur.transport = journaliser_appels(fabrique(delai), appels, courant, cle)
        return ClientGemini({**env, "AGRO_GEMINI_MODELE": modele}, transport=compteur, reflexion=niveau,
                            delai_lecture=delai, relance=False)

    def palier(n: str, q: dict[str, str], ctx: Any, modele: str, etiquette: str) -> dict[str, Any]:
        return {**palier_question(q, ctx, client(n, modele, etiquette), compteur, journal), "modele": modele}

    modele_fumee: str | None = None
    issue = ""
    with preparation(racine, questions) as ctx:
        f1 = next(q for q in questions if q["id"] == "F1")
        paliers["2ter"] = palier("2ter", f1, ctx, principal, "2ter")
        if paliers["2ter"]["reussi"]:
            if paliers["2ter"]["temps_total_s"] >= SEUIL_PALIER4_S:
                raisons.update({"3": f"palier 2 ter à {SEUIL_PALIER4_S:.0f} s ou plus",
                                "fumee": f"palier 2 ter à {SEUIL_PALIER4_S:.0f} s ou plus"})
                issue = "Palier 2 ter réussi, mais en 30 s ou plus : STOP."
            else:
                paliers["3"] = palier("3", f1, ctx, principal, "3")
                if paliers["3"]["reussi"]:
                    modele_fumee = principal
                else:
                    erreurs.append(compteur.erreur or {})
                    raisons["fumee"] = "arrêt sur erreur au palier 3 (aucune relance)"
                    issue = "Palier 2 ter réussi, palier 3 en échec : STOP."
        else:
            raisons["3"] = "palier 2 ter en échec"
            nature = nature_erreur(compteur.erreur)
            for i, autre in enumerate(MODELES_DE_REPLI, start=1):
                if nature != "disponibilite":
                    break
                erreurs.append(compteur.erreur or {})
                pauses.append({"apres_appel": len(appels), "pause_s": PAUSE_MODELE_S,
                               "debut_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                               "raison": f"erreur de disponibilité ({compteur.erreur['statut'] if compteur.erreur else '?'})"})
                attendre(PAUSE_MODELE_S)
                compteur.erreur = None
                paliers[f"repli{i}"] = palier("2ter", f1, ctx, autre, f"2ter, repli {i}")
                if paliers[f"repli{i}"]["reussi"]:
                    modele_fumee = autre
                    break
                nature = nature_erreur(compteur.erreur)
            if modele_fumee is None:
                erreurs.append(compteur.erreur or {})
                if nature == "configuration":
                    issue = ("Erreur de CONFIGURATION (pas de disponibilité) : STOP immédiat, message de Google recopié "
                             "ci-dessous, aucune autre tentative.")
                elif nature == "disponibilite":
                    issue = ("Tous les modèles testés ont échoué pour une raison de disponibilité : le service est "
                             "indisponible aux heures testées ; le repli D-75 est donc indispensable pour la démonstration. "
                             "Aucune conclusion sur la température.")
                else:
                    issue = "Erreur d'un autre type (ni disponibilité ni configuration) : STOP."
                raisons["fumee"] = "aucun modèle n'a répondu au palier 2 ter"
            else:
                issue = (f"Le modèle principal a échoué ; `{modele_fumee}` a répondu. Seul l'essai de fumée est enchaîné "
                         "sur ce modèle (le modèle principal reste celui du `.env` tant que Saliou n'a pas décidé).")
                raisons["3"] = "palier 2 ter du modèle principal en échec (seul la fumée est permise sur le modèle de repli)"
        if modele_fumee is not None:
            c, n_appels, debut = client("fumee", modele_fumee, "fumée"), compteur.appels, time.monotonic()
            resultats: list[dict[str, Any]] = []
            for q in questions:
                if compteur.erreur is not None:
                    resultats.append({"id": q["id"], "type": q["type"], "question": q["question"],
                                      "attendu_court": q["attendu_court"], "erreur": None})
                    continue
                resultats.append(E.poser(q, ctx, c, compteur, journal))
            paliers["fumee"] = {"questions": resultats, "appels_http": compteur.appels - n_appels, "modele": modele_fumee,
                                "temps_total_s": round(time.monotonic() - debut, 3),
                                "jetons": sommer([r.get("jetons", {}) for r in resultats]), "erreur": compteur.erreur,
                                "reussi": compteur.erreur is None}
            if not issue:
                issue = "Paliers 2 ter et 3 réussis sur le modèle principal ; essai de fumée enchaîné."
            if compteur.erreur is not None:
                erreurs.append(compteur.erreur)
                issue += " Arrêt sur erreur pendant l'essai de fumée (aucune relance)."
    etat["appels"], etat["derniere_erreur"] = compteur.appels, compteur.erreur
    E.ecrire_json(dossier / "etat.json", etat)
    sortie: dict[str, Any] = {"serie": serie, "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "modele_principal": principal, "appels": appels, "pauses": pauses, "erreurs": erreurs,
              "paliers": paliers, "raisons": raisons, "issue": issue, "verifications_globales": {}}

    def md_fumee(verifications: dict[str, bool]) -> str:
        if "fumee" not in paliers:
            return ""
        f = paliers["fumee"]
        texte = E.rapport_md({"date_utc": sortie["date_utc"], "modele": f["modele"], "tentative": 1,
                              "appels_http": f["appels_http"], "appels_cumules": compteur.appels, "erreur": f["erreur"],
                              "questions": f["questions"], "verifications_globales": verifications})
        return (texte.replace("# Essai de fumée Gemini (consigne 17)",
                              f"# Essai de fumée Gemini, série 3 (consigne 20, série `{serie}`)", 1)
                .replace("`scripts/essai_fumee_gemini.py`",
                         f"`scripts/diagnostic_gemini.py {SERIE} {serie}` (réflexion low, sans température, relance et "
                         "repli désactivés, règles D-72 et D-73 actives)", 1)
                .replace("(cumul de l'essai :", "(cumul de la série, diagnostic compris :", 1))

    texte_journal = journal.chemin.read_text(encoding="utf-8") if journal.chemin and journal.chemin.exists() else ""
    brouillon = rapport_serie3_md(sortie) + md_fumee({})
    sortie["verifications_globales"] = {
        "aucune_temperature_envoyee": not any(a["temperature_envoyee"] for a in appels),
        "au_plus_12_appels": len(appels) <= PLAFOND_APPELS,
        "cle_absente_du_journal": cle not in texte_journal,
        "cle_absente_des_erreurs": cle not in json.dumps(erreurs, ensure_ascii=False)
        and cle not in json.dumps(appels, ensure_ascii=False),
        "cle_absente_des_resultats_et_des_rapports": cle not in json.dumps(paliers, ensure_ascii=False)
        and cle not in brouillon}
    E.ecrire_json(dossier / "resultats.json", sortie)
    md = rapport_serie3_md(sortie)
    (racine / "docs" / "resultats" / "diagnostic_gemini_serie3.md").write_text(md, encoding="utf-8", newline="\n")
    if "fumee" in paliers:
        (racine / "docs" / "resultats" / "essai_fumee_gemini_serie3.md").write_text(
            md_fumee(sortie["verifications_globales"]), encoding="utf-8", newline="\n")
    print(md)
    return 1 if compteur.erreur else 0


# Série 4 (consigne 21) : F4 et F5 seulement, sur gemini-3.6-flash (D-76), réflexion low, limiteur partagé (D-77 b),
# relance et repli désactivés, au plus 6 appels. Le texte BRUT du LLM est gardé pour les questions de parcelle,
# avec la règle qui écarte le commentaire (D-70, D-72, langue) ; aucun identifiant réel dans le journal.
QUESTIONS_SERIE4 = ("F4", "F5")
PLAFOND_SERIE4 = 6
# Séries courtes : questions posées, plafond d'appels, fichier de sortie, titre. Consigne 23 : essai du modèle de
# relais (D-85) sur F1 et F2, 3 appels au plus, modèle imposé par --modele (le .env n'est pas lu)
SERIES_COURTES = {
    "consigne21": (QUESTIONS_SERIE4, PLAFOND_SERIE4, "essai_fumee_gemini_serie4.md",
                   "série 4 (consigne 21, série `{serie}`) : F4 et F5"),
    "consigne23": (("F1", "F2"), 3, "essai_modele_relais.md",
                   "modèle de relais (consigne 23, série `{serie}`) : F1 et F2"),
}
ALIAS_ET_RENVOIS = re.compile(r"\b(PARCELLE|OBSERVATION|COOPERATIVE)_\d+\b|\[\d+\]")


def cause_ecart(texte: str) -> str:
    """Règle(s) qui écartent le commentaire du LLM après le gabarit ; « aucune » s'il est conservé."""
    nettoye = ALIAS_ET_RENVOIS.sub(" ", texte)
    raisons = []
    if re.search(r"\d", nettoye):
        raisons.append("chiffre (D-70)")
    if UNITE_DE_RENDEMENT.search(sans_accents(nettoye.lower())):
        raisons.append("unité de rendement (D-72)")
    if contient_un_nombre(texte) and not raisons:
        raisons.append("nombre en lettres, fraction ou « un/une » devant une unité (D-70, D-72)")
    if not est_francais(texte):
        raisons.append("pas en français")
    return " ; ".join(raisons) or "aucune (commentaire conservé)"


def texte_final(brut: str) -> str:
    objet = _lire(brut)
    return str(objet["reponse"]) if objet and "reponse" in objet else brut.strip()


def main_serie4(serie: str, env: dict[str, str], fabrique: Callable[[float], Any], racine: Path,
                preparation: Callable[[Path, list[dict[str, str]]], Any], sortie_reseau: Callable[[], str | None],
                modele_demande: str | None) -> int:
    dossier = racine / "artefacts" / "diagnostic_gemini" / serie
    etat = E.lire_etat(dossier / "etat.json")
    if etat["tentatives"] >= 1:
        print(f"Arrêt : série {serie} déjà lancée ; une seule exécution réelle par série.")
        return 4
    questions_ids, plafond, fichier_sortie, titre = SERIES_COURTES[serie]
    questions = [q for q in E.charger_questions(racine / "docs" / "rag" / "questions_fumee.csv")
                 if q["id"] in questions_ids]
    raison = sortie_reseau()
    if raison:
        print(f"Arrêt : {raison}. Aucun contournement.")
        return 5
    modele = modele_demande or env["AGRO_GEMINI_MODELE"]
    print(f"Série : {serie} ; modèle : {modele} ; questions : {', '.join(questions_ids)}")
    etat.update({"tentatives": 1, "serie": serie})
    E.ecrire_json(dossier / "etat.json", etat)               # compté AVANT le premier appel
    cle = env["AGRO_GEMINI_CLE"]
    appels: list[dict[str, Any]] = []
    _, niveau, delai = PALIERS_SERIE3["fumee"]
    compteur = E.Compteur(journaliser_appels(fabrique(delai), appels, {"palier": "fumée"}, cle), 0, cle,
                          plafond=plafond)
    client = ClientGemini({**env, "AGRO_GEMINI_MODELE": modele}, transport=compteur, reflexion=niveau,
                          delai_lecture=delai, relance=E.RELANCE_ET_REPLI)
    journal = Journal(dossier / "journal_prompts.jsonl")
    resultats: list[dict[str, Any]] = []
    with preparation(racine, questions) as ctx:
        for q in questions:
            if compteur.erreur is not None:
                resultats.append({"id": q["id"], "type": q["type"], "question": q["question"],
                                  "attendu_court": q["attendu_court"], "erreur": None})
                continue
            enregistreur = Q.Enregistreur(client)
            r = E.poser(q, ctx, enregistreur, compteur, journal)
            if q["type"] == "parcelle" and enregistreur.bruts and "mode" in r:
                texte = texte_final(enregistreur.bruts[-1])
                r["texte_brut_llm"] = Q.en_alias(texte)
                r["cause_ecart"] = cause_ecart(texte) if r["mode"] == "gabarit" else "aucune (commentaire conservé)"
                with (dossier / "causes_ecart.jsonl").open("a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps({"id": q["id"], "mode": r["mode"], "cause": r["cause_ecart"],
                                        "texte_brut_llm": r["texte_brut_llm"]}, ensure_ascii=False) + "\n")
            resultats.append(r)
    etat["appels"], etat["derniere_erreur"] = compteur.appels, compteur.erreur
    E.ecrire_json(dossier / "etat.json", etat)
    sortie: dict[str, Any] = {"serie": serie, "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                              "modele": modele, "appels": appels, "erreur": compteur.erreur, "questions": resultats}

    def rapport(verifications: dict[str, bool]) -> str:
        texte = E.rapport_md({"date_utc": sortie["date_utc"], "modele": modele, "tentative": 1,
                              "appels_http": compteur.appels, "appels_cumules": compteur.appels,
                              "erreur": compteur.erreur, "questions": resultats, "verifications_globales": verifications})
        texte = (texte.replace("# Essai de fumée Gemini (consigne 17)",
                               "# Essai de fumée Gemini, " + titre.format(serie=serie), 1)
                 .replace("`scripts/essai_fumee_gemini.py`",
                          f"`scripts/diagnostic_gemini.py {SERIE} {serie}` (réflexion low, sans température, limiteur "
                          "de 4 appels par minute, relance et repli désactivés)", 1)
                 .replace(f"sur {E.PLAFOND_APPELS})", f"sur {plafond} autorisés)", 1))
        lignes = ["", "## Appels HTTP (un par ligne)", "", "| N° | Début (UTC) | Modèle | Réflexion | Code HTTP | Temps | "
                  "Jetons entrée / sortie / réflexion |", "|---|---|---|---|---|---|---|"]
        for a in appels:
            j = a["jetons"]
            jetons = " / ".join(str(j.get(k, "—")) for k in CHAMPS_JETONS) if j else "non renvoyés"
            lignes.append(f"| {a['n']} | {a['debut_utc']} | `{a['modele']}` | {a['reflexion'] or '—'} | "
                          f"{a['statut'] if a['statut'] is not None else 'aucun'} | {a['temps_s']} s | {jetons} |")
        lignes += ["", "## Texte brut du LLM pour les questions de parcelle (alias seulement)", ""]
        for r in resultats:
            if "texte_brut_llm" in r:
                lignes += [f"**{r['id']}** (mode `{r['mode']}`) : cause de l'écart : {r['cause_ecart']}", ""]
                lignes += [f"> {x}" for x in r["texte_brut_llm"].split("\n")] + [""]
        return texte.rstrip("\n") + "\n" + "\n".join(lignes) + "\n"

    texte_journal = journal.chemin.read_text(encoding="utf-8") if journal.chemin and journal.chemin.exists() else ""
    brouillon = rapport({})
    sortie["verifications_globales"] = {
        "aucune_temperature_envoyee": not any(a["temperature_envoyee"] for a in appels),
        f"au_plus_{plafond}_appels": len(appels) <= plafond,
        "cle_absente_du_journal": cle not in texte_journal,
        "cle_absente_des_erreurs": cle not in json.dumps([compteur.erreur, appels], ensure_ascii=False),
        "cle_absente_des_resultats_et_du_rapport": cle not in json.dumps(resultats, ensure_ascii=False)
        and cle not in brouillon}
    E.ecrire_json(dossier / "resultats.json", sortie)
    md = rapport(sortie["verifications_globales"])
    (racine / "docs" / "resultats" / fichier_sortie).write_text(md, encoding="utf-8", newline="\n")
    print(md)
    return 1 if compteur.erreur else 0


def main(argv: list[str], environ: dict[str, str] | None = None,
         fabrique: Callable[[float], Any] = creer_transport_httpx, racine: Path = RACINE,
         preparation: Callable[[Path, list[dict[str, str]]], Any] = E.preparer,
         sortie_reseau: Callable[[], str | None] = E.sortie_possible,
         attendre: Callable[[float], None] = time.sleep) -> int:
    env = dict(os.environ) if environ is None else environ
    if DRAPEAU not in argv:
        print(f"Arrêt avant tout réseau : le diagnostic réel exige le drapeau {DRAPEAU} (ordre écrit de Saliou).")
        return 2
    presence = {v: bool(env.get(v)) for v in E.VARIABLES}
    for v, ok in presence.items():
        print(f"{v} définie : {'oui' if ok else 'non'}")
    if not all(presence.values()):
        return 3
    if SERIE in argv:
        position = argv.index(SERIE) + 1
        serie = argv[position] if position < len(argv) else ""
        if serie not in SERIES:
            print(f"Arrêt : série « {serie} » inconnue (séries décidées par Saliou : {', '.join(SERIES)}).")
            return 6
        if serie in ("consigne20", *SERIES_COURTES):
            modele = None
            if MODELE in argv:
                position = argv.index(MODELE) + 1
                modele = argv[position] if position < len(argv) else ""
                if not NOM_DE_MODELE.match(modele):
                    print(f"Arrêt : nom de modèle « {modele} » refusé (minuscules, chiffres, points et tirets).")
                    return 6
            if serie in SERIES_COURTES:
                return main_serie4(serie, env, fabrique, racine, preparation, sortie_reseau, modele)
            return main_serie3(serie, env, fabrique, racine, preparation, sortie_reseau, modele, attendre)
        if MODELE in argv:
            print(f"Arrêt : {MODELE} n'est accepté que pour les séries consigne20, consigne21 et consigne23.")
            return 6
        return main_serie2(serie, env, fabrique, racine, preparation, sortie_reseau)
    dossier = racine / "artefacts" / "diagnostic_gemini"
    etat = E.lire_etat(dossier / "etat.json")
    if etat["tentatives"] >= 1:
        print("Arrêt : diagnostic déjà lancé ; une seule exécution réelle est autorisée.")
        return 4
    questions = E.charger_questions(racine / "docs" / "rag" / "questions_fumee.csv")
    raison = sortie_reseau()
    if raison:
        print(f"Arrêt : {raison}. Aucun contournement.")
        return 5
    etat["tentatives"] = 1
    E.ecrire_json(dossier / "etat.json", etat)               # compté AVANT le premier appel
    cle = env["AGRO_GEMINI_CLE"]
    compteur = E.Compteur(fabrique(PALIERS[1][2]), 0, cle, plafond=PLAFOND_APPELS)
    journal = Journal(dossier / "journal_prompts.jsonl")
    paliers: dict[str, Any] = {}
    raisons: dict[str, str] = {}

    def client(n: int) -> ClientGemini:
        _, niveau, delai = PALIERS[n]
        compteur.transport = fabrique(delai)
        return ClientGemini(env, transport=compteur, reflexion=niveau, delai_lecture=delai, relance=E.RELANCE_ET_REPLI)

    c1 = client(1)
    modele = c1.modele
    paliers["1"] = palier_minimal(c1, compteur, journal)
    if not paliers["1"]["reussi"]:
        raisons.update({"2": "palier 1 en échec (STOP)", "3": "palier 1 en échec (STOP)", "4": "palier 1 en échec (STOP)"})
    else:
        with preparation(racine, questions) as ctx:
            f1 = next(q for q in questions if q["id"] == "F1")
            paliers["2"] = palier_question(f1, ctx, client(2), compteur, journal)
            if not paliers["2"]["reussi"]:
                raisons.update({"3": "palier 2 en échec", "4": "palier 2 en échec"})
            else:
                paliers["3"] = palier_question(f1, ctx, client(3), compteur, journal)
                rapides = all(paliers[n]["temps_total_s"] < SEUIL_PALIER4_S for n in ("1", "2"))
                if not paliers["3"]["reussi"]:
                    raisons["4"] = "arrêt sur erreur au palier 3 (aucune relance)"
                elif not rapides:
                    raisons["4"] = f"palier 1 ou 2 à {SEUIL_PALIER4_S:.0f} s ou plus"
                else:
                    c4, n_appels, debut = client(4), compteur.appels, time.monotonic()
                    resultats = []
                    for q in questions:
                        if compteur.erreur is not None:
                            resultats.append({"id": q["id"], "type": q["type"], "question": q["question"],
                                              "attendu_court": q["attendu_court"], "erreur": None})
                            continue
                        resultats.append(E.poser(q, ctx, c4, compteur, journal))
                    paliers["4"] = {"questions": resultats, "appels_http": compteur.appels - n_appels,
                                    "temps_total_s": round(time.monotonic() - debut, 3),
                                    "jetons": sommer([r.get("jetons", {}) for r in resultats]),
                                    "statut_http": compteur.statuts[-1] if compteur.statuts else None,
                                    "erreur": compteur.erreur, "reussi": compteur.erreur is None}
    etat["appels"], etat["derniere_erreur"] = compteur.appels, compteur.erreur
    E.ecrire_json(dossier / "etat.json", etat)
    sortie = {"date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "modele": modele,
              "appels_http": compteur.appels, "erreur": compteur.erreur, "paliers": paliers, "raisons": raisons,
              "verifications_globales": {}}
    texte_journal = journal.chemin.read_text(encoding="utf-8") if journal.chemin and journal.chemin.exists() else ""
    md = rapport_md(sortie, questions)
    sortie["verifications_globales"] = {
        "cle_absente_du_journal": cle not in texte_journal,
        "cle_absente_des_erreurs": cle not in json.dumps(compteur.erreur, ensure_ascii=False),
        "cle_absente_des_resultats_et_du_rapport": cle not in json.dumps(paliers, ensure_ascii=False) and cle not in md}
    E.ecrire_json(dossier / "resultats.json", sortie)
    md = rapport_md(sortie, questions)
    (racine / "docs" / "resultats" / "diagnostic_gemini.md").write_text(md, encoding="utf-8", newline="\n")
    print(md)
    return 1 if compteur.erreur else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
