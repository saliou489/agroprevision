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
"""

import json
import os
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

from agroprevision.rag.chaine import CONSIGNE_SYSTEME, ClientGemini, ErreurLLM, Journal, creer_transport_httpx  # noqa: E402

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


def main(argv: list[str], environ: dict[str, str] | None = None,
         fabrique: Callable[[float], Any] = creer_transport_httpx, racine: Path = RACINE,
         preparation: Callable[[Path, list[dict[str, str]]], Any] = E.preparer,
         sortie_reseau: Callable[[], str | None] = E.sortie_possible) -> int:
    env = dict(os.environ) if environ is None else environ
    if DRAPEAU not in argv:
        print(f"Arrêt avant tout réseau : le diagnostic réel exige le drapeau {DRAPEAU} (ordre écrit de Saliou).")
        return 2
    presence = {v: bool(env.get(v)) for v in E.VARIABLES}
    for v, ok in presence.items():
        print(f"{v} définie : {'oui' if ok else 'non'}")
    if not all(presence.values()):
        return 3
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
        return ClientGemini(env, transport=compteur, reflexion=niveau, delai_lecture=delai)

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
