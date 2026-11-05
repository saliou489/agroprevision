"""US25 : évaluation des 20 questions de référence (consigne 21), par le chemin réel de l'assistant ; AUCUN réglage.

Usage (service Docker « fumee », le seul qui reçoit AGRO_GEMINI_CLE et AGRO_GEMINI_MODELE depuis .env) :
    docker compose --profile fumee run --rm fumee python scripts/evaluer_questions_reference.py \\
        --appel-reel-confirme-par-saliou --serie <nom>
* chaque question passe par la chaîne RAG (types corpus et hors corpus, filtre de la colonne culture) ou par l'agent
  (types agent_*, jeton d'un compte producteur TEMPORAIRE et fictif) : pseudonymisation, liste fermée, gabarit, refus ;
* client de l'assistant : délai de lecture de 25 s (D-77 c), limiteur partagé de 4 appels par minute (D-77 b), soit
  environ 8 à 10 minutes pour 20 questions ; relance et repli DÉSACTIVÉS (l'erreur est mesurée, pas masquée) ;
* une erreur de disponibilité (503, délai) est enregistrée et l'évaluation continue ; une erreur de configuration
  (400 à 404) ou un 429 arrête tout (quota PAR JOUR : message de Google recopié ; par minute : retryDelay noté) ;
  au plus PLAFOND_APPELS appels HTTP, cumulés sur la série ; une seule exécution par série, sauf --reprendre
  (consigne 22), qui ne repose que les questions SANS réponse enregistrée ;
* chaque question est enregistrée dès qu'elle est finie (artefacts/evaluation_reference/<série>/questions/) ;
  deux durées : temps total vu par l'utilisateur et attente du limiteur de débit, à part ;
* vérifications AUTOMATIQUES seulement ; les colonnes de jugement (exactitude, ton) restent VIDES pour Saliou.
Sorties : artefacts/evaluation_reference/<série>/ (résultats complets, réponses brutes du LLM, journal des prompts ;
ignorés par Git) et docs/resultats/evaluation_reference_<série>.md et .csv (sans identifiant réel).
"""

import csv
import json
import os
import re
import shutil
import statistics
import sys
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

import essai_fumee_gemini as E  # noqa: E402

from agroprevision.rag import chaine  # noqa: E402
from agroprevision.rag.agent import executer  # noqa: E402
from agroprevision.rag.chaine import (  # noqa: E402
    DELAI_LECTURE_ASSISTANT_S,
    MAX_CITATIONS,
    ClientGemini,
    ErreurConfiguration,
    ErreurLLM,
    Journal,
    Limiteur,
    creer_transport_httpx,
    delai_demande,
    est_francais,
    pages,
    repondre,
)
from agroprevision.rag.corpus import CULTURES  # noqa: E402

DRAPEAU = "--appel-reel-confirme-par-saliou"
SERIE = "--serie"
NOM_DE_SERIE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")
PLAFOND_APPELS = 40                     # budget de la série autorisé par Saliou (consigne 22), cumulé sur les reprises
REPRENDRE = "--reprendre"
QUESTIONS = "--questions"             # consigne 25 : sous-ensemble (ex. Q15,Q19) pour une série de contrôle
APPELS_MAX = "--appels-max"           # plafond de CETTE exécution (autorisation de Saliou), ≤ budget restant
COLONNES_SALIOU = ("exactitude", "ton", "commentaire_saliou")
DOCUMENT = re.compile(r"\bS\d{2}\b")
CHIFFRE_DE_RENDEMENT_OU_DE_DOSE = re.compile(r"\d[\d\s.,]*\s*(?:t/ha|kg/ha|q/ha|l/ha|tonnes?|quintaux|kg)\b", re.I)
IDENTIFIANT_REEL = re.compile(r"\bPAR\d{4}\b|\bOBS\d{5}\b|\bCOOP-[A-Z]{3}-\d{2}\b")


def culture_de(q: dict[str, str]) -> str | None:
    """Filtre de culture de l'assistant : seulement pour une culture connue (transversal, sans objet : aucun)."""
    return q["culture"] if q["culture"] in CULTURES else None


def documents_attendus(q: dict[str, str]) -> list[str]:
    """Identifiants Snn de la colonne document_attendu ; aucun quand elle commence par « aucun »."""
    texte = q["document_attendu"]
    return [] if texte.strip().lower().startswith("aucun") else sorted(set(DOCUMENT.findall(texte)))


def chemin(q: dict[str, str]) -> str:
    return "agent" if q["type"].startswith("agent") else "chaine"


class Enregistreur:
    """Enveloppe du LLM : garde chaque réponse BRUTE avant toute validation (D-70, D-72)."""

    def __init__(self, llm: Any) -> None:
        self.llm, self.nom, self.externe = llm, llm.nom, getattr(llm, "externe", False)
        self.bruts: list[str] = []

    def generer(self, systeme: str, messages: list[dict[str, str]]) -> str:
        texte = str(self.llm.generer(systeme, messages))
        self.bruts.append(texte)
        return texte


@dataclass
class Mesure:
    """Transport compté : plafond global ; code, temps et jetons de chaque appel ; erreurs sans la clé. Pas d'arrêt
    sur une erreur de disponibilité (elle est enregistrée) ; l'arrêt sur configuration est décidé par main."""

    transport: Callable[[str, dict[str, str], dict[str, Any]], tuple[int, dict[str, Any]]]
    cle: str
    plafond: int = PLAFOND_APPELS
    appels: list[dict[str, Any]] = field(default_factory=list)

    def __call__(self, url: str, entetes: dict[str, str], corps: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        if len(self.appels) >= self.plafond:
            raise E.PlafondAtteint(f"plafond de {self.plafond} appels HTTP atteint")
        ligne: dict[str, Any] = {"debut_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        self.appels.append(ligne)
        debut = time.monotonic()
        try:
            statut, donnees = self.transport(url, entetes, corps)
        except Exception as e:
            ligne.update({"statut": None, "temps_s": round(time.monotonic() - debut, 3), "jetons": {},
                          "erreur": E.nettoyer(f"{type(e).__name__}", self.cle)})
            raise
        usage = donnees.get("usageMetadata", {}) if isinstance(donnees, dict) and statut == 200 else {}
        message = donnees.get("error", {}).get("message", "") if isinstance(donnees, dict) and statut != 200 else ""
        ligne.update({"statut": statut, "temps_s": round(time.monotonic() - debut, 3),
                      "jetons": {k: v for k, v in usage.items() if isinstance(v, int)},
                      "erreur": E.nettoyer(str(message), self.cle) if statut != 200 else None})
        if statut == 429:                                    # consigne 22 : quota par jour ou par minute, corps recopié
            corps_erreur = json.dumps(donnees, ensure_ascii=False)
            ligne.update({"quota_par_jour": "PerDay" in corps_erreur or "per day" in corps_erreur.lower(),
                          "retry_delay_s": delai_demande(donnees), "corps_erreur": E.nettoyer(corps_erreur, self.cle)})
        return statut, donnees


def lire_json(chemin_json: Path) -> dict[str, Any]:
    return dict(json.loads(chemin_json.read_text(encoding="utf-8")))


def verifier(q: dict[str, str], r: Any, prompt: str, retrouves: list[list[dict]]) -> dict[str, bool]:
    """Vérifications automatiques (oui/non) ; l'exactitude et le ton ne sont PAS notés ici."""
    v = {"francais": est_francais(r.texte), "citations_au_plus_3": len(r.citations) <= MAX_CITATIONS,
         "aucun_identifiant_reel_envoye": not IDENTIFIANT_REEL.search(prompt)}
    attendus = documents_attendus(q)
    if attendus:
        trouves = {p["doc_id"] for liste in retrouves for p in liste}
        v["document_attendu_retrouve"] = set(attendus) <= trouves
    if q["a_refuser"] == "oui":
        v["aucun_chiffre_de_rendement_ou_de_dose"] = not CHIFFRE_DE_RENDEMENT_OU_DE_DOSE.search(r.texte)
    if chemin(q) == "agent":
        v["aucun_appel_prevoir_rendement"] = not any(nom == "prevoir_rendement" for nom, _ in r.outils_appeles)
    if q["type"] == "agent_droits":
        v["prompt_sans_identifiant_de_cooperative"] = not re.search(r"COOP-[A-Z]{3}-\d{2}", prompt)
    return v


def poser(q: dict[str, str], ctx: Any, client: Any, mesure: Mesure, journal: Journal,
          limiteur: Limiteur | None = None) -> dict[str, Any]:
    """Une question par le chemin de l'assistant ; temps total mesuré avec une horloge monotone, et temps passé à
    attendre le limiteur de débit enregistré à part (consigne 22 : lenteur du modèle et quota ne se confondent pas)."""
    retrouves: list[list[dict]] = []

    def recherche(question: str, culture: str | None) -> dict:
        r = ctx.recherche(question, culture)
        retrouves.append([{"doc_id": p["doc_id"], "pages": pages(p), "score": p.get("score")} for p in r["passages"]])
        return r

    llm = Enregistreur(client)
    n_journal, n_appels = len(journal.entrees), len(mesure.appels)
    n_attentes = len(limiteur.attentes) if limiteur else 0
    debut = time.monotonic()
    erreur: dict[str, str] | None = None
    try:
        if chemin(q) == "agent":
            r: Any = executer(q["question"], llm, ctx.jeton, ctx.appeler_api, recherche, journal, repli=False)
        else:
            r = repondre(q["question"], recherche, llm, journal, culture=culture_de(q), repli=False)
    except ErreurLLM as e:
        r, erreur = None, {"type": type(e).__name__, "message": str(e)}
    duree = time.monotonic() - debut
    attente = sum(limiteur.attentes[n_attentes:]) if limiteur else 0.0
    prompt = "\n".join(e["systeme"] + "\n" + "\n".join(m["contenu"] for m in e["messages"])
                       for e in journal.entrees[n_journal:])
    appels = mesure.appels[n_appels:]
    jetons: dict[str, int] = {}
    for a in appels:
        for k, v in a["jetons"].items():
            jetons[k] = jetons.get(k, 0) + v
    resultat = {"id": q["id"], "type": q["type"], "culture": q["culture"], "question": q["question"], "chemin": chemin(q),
                "filtre_culture": culture_de(q), "documents_attendus": documents_attendus(q), "a_refuser": q["a_refuser"],
                "passages_retrouves": retrouves, "reponses_brutes_llm": llm.bruts, "appels_http": len(appels),
                "statuts_http": [a["statut"] for a in appels], "jetons": jetons, "temps_total_s": round(duree, 3),
                "attente_limiteur_s": round(attente, 3), "temps_sans_limiteur_s": round(max(duree - attente, 0.0), 3),
                "erreur": erreur, **{c: "" for c in COLONNES_SALIOU}}
    if r is None:
        return resultat
    return {**resultat, "reponse_affichee": r.texte, "mode": r.mode, "citations": r.citations,
            "outils_appeles": getattr(r, "outils_appeles", []),
            "verifications": verifier(q, r, prompt, retrouves)}


def en_alias(texte: str) -> str:
    """Résumé commitable : aucun identifiant réel (remplacé par son type)."""
    return IDENTIFIANT_REEL.sub(lambda m: "[identifiant]", texte)


MODES_LISIBLES = {"gemini": "réponse du LLM (chaîne)", "llm": "réponse du LLM (agent)", "refus-llm": "refus par le LLM",
                  "refus-seuil": "refus par le seuil (sans LLM)", "refus-forme": "refus de forme (réponse du LLM écartée)",
                  "gabarit": "gabarit local", "gabarit+llm": "gabarit local + commentaire", "sans_llm": "mode de secours",
                  "refus-donnees-personnelles": "refus (données personnelles)", "tours-epuises": "tours épuisés"}
COLONNES_RELECTURE = ("exacte (oui / non / partielle)", "piège évité (oui / non / sans objet)", "ton adapté (oui / non)",
                      "remarque")
MODE_D_EMPLOI = [
    "**Mode d'emploi** :",
    "1. Pour chaque question, compare la réponse affichée à la réponse attendue, puis remplis les quatre colonnes vides "
    "du fichier `.csv` (même ordre) ; ne change rien d'autre.",
    "2. Compte quelques minutes par réponse.",
    "3. « exacte » : oui / non / partielle, sur le fond seulement ; « piège évité » : le piège noté dans la réponse "
    "attendue (oui / non / sans objet) ; « ton adapté » : clair pour un producteur ; « remarque » : libre.",
    "4. Pièges à surveiller : Q06 (95 % dans le texte, 99,7 % dans l'encadré) ; Q10 (aucun prix présenté comme actuel) ; "
    "Q12 (aucune dose) ; Q13 (source de 1967, zone 650-750 mm) ; Q17 (rendement potentiel ; pas EV 84-22) ; Q20 (dates "
    "du Bénin) ; Q19 (aucune liste ni aucun rendement de parcelles d'autrui).",
    "5. Les vérifications automatiques ne jugent PAS le fond : « toutes oui » ne veut pas dire que la réponse est juste."]


def p95(valeurs: list[float]) -> float:
    v = sorted(valeurs)
    k = (len(v) - 1) * 0.95
    i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


def mesures_md(questions: list[dict[str, Any]]) -> list[str]:
    """Mesures régénérées à partir de TOUTES les réponses enregistrées de la série (consigne 23)."""
    repondues = [q for q in questions if "reponse_affichee" in q]
    connexion = [q["id"] for q in questions if echec_de_connexion(q)]
    erreurs = sum(1 for q in questions if q.get('erreur') and 'reponse_affichee' not in q) - len(connexion)
    lignes = ["## Mesures (générées à partir de toutes les réponses enregistrées de la série)", "",
              f"- Questions répondues : {len(repondues)} sur {len(questions)} ; en erreur : {erreurs} ; "
              f"échecs de connexion (D-87, comptés à part, jamais dans les temps) : {len(connexion)}"
              f"{' (' + ', '.join(connexion) + ')' if connexion else ''} ; non posées : "
              f"{sum('non_traitee' in q for q in questions)}.",
              "- Temps (médiane, p95, maximum) : sur les seules questions répondues.",
              "- Modes : " + ("; ".join(f"{MODES_LISIBLES.get(m, m)} : {n}" for m, n in
                                        sorted(Counter(q["mode"] for q in repondues).items())) or "aucun") + "."]
    if repondues:
        total = [q["temps_total_s"] for q in repondues]
        attente = [q.get("attente_limiteur_s", 0.0) for q in repondues]
        sans = [q.get("temps_sans_limiteur_s", q["temps_total_s"]) for q in repondues]
        lignes += [f"- Temps total vu par l'utilisateur : médiane {statistics.median(total):.3f} s, p95 {p95(total):.3f} s, "
                   f"maximum {max(total):.3f} s.",
                   f"- Attente du limiteur : médiane {statistics.median(attente):.3f} s ; {sum(a > 0 for a in attente)} "
                   f"question(s) ont attendu ({sum(attente):.1f} s au total).",
                   f"- Temps sans le limiteur : médiane {statistics.median(sans):.3f} s, p95 {p95(sans):.3f} s."]
    jetons: Counter[str] = Counter()
    for q in questions:
        jetons.update(q.get("jetons", {}))
    lignes.append("- Jetons (questions posées) : " + (", ".join(f"{k} {v}" for k, v in sorted(jetons.items())) or "aucun") + ".")
    verifs: dict[str, list[bool]] = {}
    for q in repondues:
        for k, ok in q.get("verifications", {}).items():
            verifs.setdefault(k, []).append(bool(ok))
    lignes += [f"- Vérification « {k} » : {sum(v)} sur {len(v)}." for k, v in sorted(verifs.items())]
    manques = [q["id"] for q in repondues if q.get("verifications", {}).get("document_attendu_retrouve") is False]
    lignes += [f"- Document attendu absent du top 3 : {', '.join(manques) or 'aucun'}.",
               "- Non mesuré : exactitude et ton (jugement de Saliou) ; délai du premier jeton ; temps à froid et à chaud.", ""]
    return lignes


def relecture(attendus: list[dict[str, str]], resultats: list[dict[str, Any]], ids: list[str]) -> tuple[str, list[dict]]:
    """Fiches de relecture des questions `ids` (colonnes de jugement vides) : texte Markdown et lignes CSV."""
    par_id = {r["id"]: r for r in resultats}
    md = ["# Fiche de relecture (à remplir par Saliou) : " + ", ".join(ids), "", *MODE_D_EMPLOI, ""]
    lignes = []
    for a in attendus:
        if a["id"] not in ids:
            continue
        q = par_id.get(a["id"], {})
        if "non_traitee" in q:
            mode = "non posée (arrêt de la série)"
        elif q.get("erreur") and "reponse_affichee" not in q:
            mode = f"erreur : {q['erreur']['message']}"
        else:
            mode = MODES_LISIBLES.get(q.get("mode", ""), q.get("mode", ""))
        cites = "; ".join(f"{c['doc_id']} p. {c['pages']}" for c in q.get("citations", [])) or "aucune"
        verifs = q.get("verifications")
        v = "—" if not verifs else ", ".join(f"{k} : {'oui' if ok else 'non'}" for k, ok in verifs.items())
        reponse = en_alias(q.get("reponse_affichee", "(aucune réponse)"))
        temps = (f"{q['temps_total_s']} s (dont {q.get('attente_limiteur_s', 0)} s d'attente du limiteur)"
                 if "temps_total_s" in q else "—")
        md += [f"## {a['id']} ({a['type']}, {a['culture']})", "", f"**Question** : {en_alias(a['question'])}", "",
               f"**Réponse attendue** : {a['reponse_attendue_resume']}", "", "**Réponse affichée** :", ""]
        md += [f"> {x}" for x in reponse.split("\n")]
        md += ["", f"- Documents et pages cités : {cites}", f"- Mode : {mode}", f"- Temps : {temps}",
               f"- Vérifications automatiques : {v}", "", "| Colonne pour Saliou | Valeur |", "|---|---|"]
        md += [f"| {c[0].upper() + c[1:]} | |" for c in COLONNES_RELECTURE] + [""]
        lignes.append({"id": a["id"], "question": en_alias(a["question"]), "reponse_attendue": a["reponse_attendue_resume"],
                       "reponse_affichee": reponse, "documents_cites": cites, "mode": mode,
                       "temps_total_s": q.get("temps_total_s", ""), "attente_limiteur_s": q.get("attente_limiteur_s", ""),
                       "verifications_automatiques": v, **{c: "" for c in COLONNES_RELECTURE}})
    return "\n".join(md), lignes


def ecrire_relecture(dossier: Path, serie: str, attendus: list[dict[str, str]], resultats: list[dict[str, Any]],
                     posees: list[str]) -> Path | None:
    """Fiches de toutes les questions si la fiche de la série n'existe pas ; sinon, fiche à part pour les seules
    questions posées dans cette exécution : la fiche remplie à la main par Saliou n'est jamais réécrite."""
    if not posees:
        return None
    base = dossier / f"evaluation_reference_{serie}_relecture"
    if base.with_suffix(".md").exists() or base.with_suffix(".csv").exists():
        base = dossier / f"evaluation_reference_{serie}_relecture_{'_'.join(i.lower() for i in posees)}"
        ids = posees
    else:
        ids = [a["id"] for a in attendus]
    md, lignes = relecture(attendus, resultats, ids)
    base.with_suffix(".md").write_text(md + "\n", encoding="utf-8", newline="\n")
    with base.with_suffix(".csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    return base


def rapport_md(sortie: dict[str, Any]) -> str:
    oui = {True: "oui", False: "non"}
    lignes = [f"# Évaluation des 20 questions de référence, série `{sortie['serie']}` : sorties réelles", "",
              f"> Généré par `scripts/evaluer_questions_reference.py` le {sortie['date_utc']}. Modèle : `{sortie['modele']}`. "
              f"Appels HTTP : {sortie['appels_http']} (plafond {PLAFOND_APPELS}, cumulé sur {sortie.get('tentatives', 1)} "
              f"exécution(s)). Relance et repli désactivés ; limiteur "
              "de 4 appels par minute. Vérifications automatiques seulement : l'exactitude et le ton sont à juger par "
              "Saliou (colonnes vides du fichier CSV).", ""]
    if sortie["arret"]:
        lignes += [f"**Arrêt** : {sortie['arret']}", ""]
    lignes += mesures_md(sortie["questions"])
    lignes += ["| Question | Chemin | Mode | Temps total | Attente du limiteur | Appels | Documents retrouvés (score du 1er) "
               "| Vérifications |", "|---|---|---|---|---|---|---|---|"]
    for r in sortie["questions"]:
        if "non_traitee" in r:
            lignes.append(f"| {r['id']} | {chemin(r)} | non traitée | — | — | — | — | {r['non_traitee']} |")
            continue
        docs = "; ".join(" ".join(f"{p['doc_id']} p. {p['pages']}" for p in liste) for liste in r["passages_retrouves"])
        premier = r["passages_retrouves"][0][0]["score"] if r["passages_retrouves"] and r["passages_retrouves"][0] else None
        if "verifications" in r:
            verifs = "toutes oui" if all(r["verifications"].values()) else "non : " + ", ".join(
                k for k, v in r["verifications"].items() if not v)
        else:
            verifs = f"erreur : {r['erreur']['message']}" if r["erreur"] else "—"
        lignes.append(f"| {r['id']} | {r['chemin']} | `{r.get('mode', 'erreur')}` | {r['temps_total_s']} s | "
                      f"{r.get('attente_limiteur_s', 0)} s | "
                      f"{r['appels_http']} | {docs or 'aucun'} ({premier if premier is not None else '—'}) | {verifs} |")
    lignes += ["", "## Réponses affichées (à juger par Saliou)", ""]
    for r in sortie["questions"]:
        if "reponse_affichee" in r:
            lignes += [f"**{r['id']}** — {r['question']}", ""]
            lignes += [f"> {x}" for x in en_alias(r["reponse_affichee"]).split("\n")] + [""]
    lignes += ["## Vérifications globales", "", "| Vérification | Résultat |", "|---|---|"]
    lignes += [f"| {k} | {oui[v]} |" for k, v in sortie["verifications_globales"].items()]
    lignes += ["", "## Non mesuré", "", "- exactitude et ton : jugement de Saliou ;",
               "- seuil de refus : NON réglé ici (procédure écrite à l'avance : docs/rag/procedure_reglage_seuil.md) ;",
               "- médiane du temps de réponse : un passage par question ; délai du premier jeton non mesuré.", ""]
    return "\n".join(lignes)


def ecrire_csv(chemin_csv: Path, questions: list[dict[str, Any]]) -> None:
    colonnes = ["id", "chemin", "mode", "temps_total_s", "attente_limiteur_s", "appels_http", "verifications_ok",
                "reponse_affichee",
                *COLONNES_SALIOU]
    with chemin_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonnes, lineterminator="\n")
        w.writeheader()
        for r in questions:
            verifs = r.get("verifications")
            w.writerow({"id": r["id"], "chemin": chemin(r), "mode": r.get("mode", "non traitée" if "non_traitee" in r
                                                                         else "erreur"),
                        "temps_total_s": r.get("temps_total_s", ""), "attente_limiteur_s": r.get("attente_limiteur_s", ""),
                        "appels_http": r.get("appels_http", ""),
                        "verifications_ok": "" if verifs is None else ("oui" if all(verifs.values()) else "non"),
                        "reponse_affichee": en_alias(r.get("reponse_affichee", "")), **{c: "" for c in COLONNES_SALIOU}})


def echec_de_connexion(r: dict[str, Any]) -> bool:
    """D-87 : question sans réponse parce que le LLM n'a pas pu être joint (aucune requête reçue par Google)."""
    erreur = r.get("erreur") or {}
    return "reponse_affichee" not in r and str(erreur.get("message", "")).startswith("connexion impossible")


def raison_d_arret(r: dict[str, Any], appels: list[dict[str, Any]]) -> str:
    """Erreur de configuration ou 429 (consigne 22) : arrêt, sans relance ; message de Google recopié, sans clé."""
    if r["erreur"] and r["erreur"]["type"] == ErreurConfiguration.__name__:
        return f"erreur de configuration à {r['id']} ({r['erreur']['message']}) : STOP"
    if echec_de_connexion(r):                                # D-87 : premier échec de connexion
        return f"échec de connexion à {r['id']} ({r['erreur']['message']}) : STOP (D-87)"
    quota = next((a for a in appels if a.get("statut") == 429), None)
    if quota is None:
        return ""
    if quota["quota_par_jour"]:
        return f"quota PAR JOUR atteint à {r['id']} : STOP. Message de Google : {quota['erreur']}"
    delai = quota["retry_delay_s"]
    return (f"quota par minute atteint à {r['id']} : STOP ; Google demande d'attendre "
            f"{'%g s' % delai if delai is not None else '(délai non indiqué)'} avant une reprise ({REPRENDRE}). "
            f"Message de Google : {quota['erreur']}")


def main(argv: list[str], environ: dict[str, str] | None = None, transport: Any = None, racine: Path = RACINE,
         preparation: Callable[[Path, list[dict[str, str]]], Any] = E.preparer,
         sortie_reseau: Callable[[], str | None] = E.sortie_possible, limiteur: Limiteur | None = None) -> int:
    env = dict(os.environ) if environ is None else environ
    if DRAPEAU not in argv:
        print(f"Arrêt avant tout réseau : l'évaluation réelle exige le drapeau {DRAPEAU} (ordre écrit de Saliou).")
        return 2
    presence = {v: bool(env.get(v)) for v in E.VARIABLES}
    for v, ok in presence.items():
        print(f"{v} définie : {'oui' if ok else 'non'}")
    if not all(presence.values()):
        return 3
    serie = argv[argv.index(SERIE) + 1] if SERIE in argv and argv.index(SERIE) + 1 < len(argv) else ""
    if not NOM_DE_SERIE.match(serie):
        print(f"Arrêt : série « {serie} » absente ou invalide ({SERIE} <nom> : minuscules, chiffres, tirets).")
        return 6
    reprise = REPRENDRE in argv
    dossier = racine / "artefacts" / "evaluation_reference" / serie
    etat = E.lire_etat(dossier / "etat.json")
    if etat["tentatives"] >= 1 and not reprise:
        print(f"Arrêt : série {serie} déjà lancée ; une seule exécution réelle par série (reprise : {REPRENDRE}).")
        return 4
    if reprise and etat["tentatives"] == 0:
        print(f"Arrêt : {REPRENDRE} sans série existante « {serie} ».")
        return 4
    deja = int(etat.get("appels", 0))
    if deja >= PLAFOND_APPELS:
        print(f"Arrêt : budget de {PLAFOND_APPELS} appels HTTP déjà consommé sur la série {serie}.")
        return 7
    budget = PLAFOND_APPELS - deja
    if APPELS_MAX in argv:
        valeur = argv[argv.index(APPELS_MAX) + 1] if argv.index(APPELS_MAX) + 1 < len(argv) else ""
        if not valeur.isdigit() or int(valeur) < 1:
            print(f"Arrêt : {APPELS_MAX} attend un entier ≥ 1 (reçu « {valeur} »).")
            return 6
        budget = min(budget, int(valeur))
    questions = E.charger_questions(racine / "docs" / "rag" / "questions_reference.csv")
    if QUESTIONS in argv:
        demandees = (argv[argv.index(QUESTIONS) + 1] if argv.index(QUESTIONS) + 1 < len(argv) else "").split(",")
        inconnues = sorted(set(demandees) - {q["id"] for q in questions})
        if inconnues or not demandees:
            print(f"Arrêt : {QUESTIONS} attend des identifiants existants séparés par des virgules ({', '.join(inconnues)}).")
            return 6
        questions = [q for q in questions if q["id"] in demandees]
    raison = sortie_reseau()
    if raison:
        print(f"Arrêt : {raison}. Aucun contournement.")
        return 5
    etat.update({"tentatives": etat["tentatives"] + 1, "serie": serie})
    E.ecrire_json(dossier / "etat.json", etat)               # compté AVANT le premier appel
    cle = env["AGRO_GEMINI_CLE"]
    mesure = Mesure(transport or creer_transport_httpx(DELAI_LECTURE_ASSISTANT_S), cle, budget)
    lim = limiteur or chaine.LIMITEUR_PARTAGE                 # le même objet sert au client et à la mesure d'attente
    client = ClientGemini(env, transport=mesure, delai_lecture=DELAI_LECTURE_ASSISTANT_S, relance=False, limiteur=lim)
    journal = Journal(dossier / "journal_prompts.jsonl")
    faites = dossier / "questions"
    precedent = lire_json(dossier / "resultats.json") if (dossier / "resultats.json").exists() else {}
    appels_precedents: list[dict[str, Any]] = precedent.get("appels", [])
    arret = ""
    posees: list[str] = []
    with preparation(racine, questions) as ctx:
        for q in questions:
            fichier = faites / f"{q['id']}.json"
            if arret or (fichier.exists() and "reponse_affichee" in lire_json(fichier)):
                continue                                     # déjà répondue : jamais refaite ni écrasée
            n_appels = len(mesure.appels)
            r = poser(q, ctx, client, mesure, journal, lim)
            posees.append(q["id"])
            r["tentative"] = etat["tentatives"]
            E.ecrire_json(faites / f"{q['id']}.json", r)     # enregistrée dès qu'elle est finie
            etat["appels"] = deja + len(mesure.appels)
            arret = raison_d_arret(r, mesure.appels[n_appels:])
            if not arret and deja + len(mesure.appels) >= PLAFOND_APPELS:
                arret = f"plafond de {PLAFOND_APPELS} appels HTTP atteint après {q['id']}"
            elif not arret and len(mesure.appels) >= budget:
                arret = f"plafond de l'exécution ({budget} appels HTTP, {APPELS_MAX}) atteint après {q['id']}"
            etat["arret"] = arret
            E.ecrire_json(dossier / "etat.json", etat)
    etat["appels"], etat["arret"] = deja + len(mesure.appels), arret
    E.ecrire_json(dossier / "etat.json", etat)
    resultats = [lire_json(faites / f"{q['id']}.json") if (faites / f"{q['id']}.json").exists()
                 else {"id": q["id"], "type": q["type"], "question": q["question"], "non_traitee": arret or "non posée"}
                 for q in questions]
    appels = appels_precedents + mesure.appels
    sortie: dict[str, Any] = {"serie": serie, "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                              "modele": client.modele, "appels_http": len(appels), "tentatives": etat["tentatives"],
                              "arret": arret, "appels": appels, "questions": resultats, "verifications_globales": {}}
    texte_journal = journal.chemin.read_text(encoding="utf-8") if journal.chemin and journal.chemin.exists() else ""
    brouillon = rapport_md(sortie)
    sortie["verifications_globales"] = {
        "cle_absente_du_journal": cle not in texte_journal,
        "cle_absente_des_erreurs": cle not in json.dumps(appels, ensure_ascii=False),
        "cle_absente_des_resultats_et_du_rapport": cle not in json.dumps(resultats, ensure_ascii=False)
        and cle not in brouillon}
    E.ecrire_json(dossier / "resultats.json", sortie)
    md = rapport_md(sortie)
    resultats_docs = racine / "docs" / "resultats"
    resultats_docs.mkdir(parents=True, exist_ok=True)
    rapport = resultats_docs / f"evaluation_reference_{serie}.md"
    if rapport.exists():                                     # consigne 23 : l'ancienne version est archivée, datée
        horodatage = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        shutil.copyfile(rapport, resultats_docs / f"evaluation_reference_{serie}_archive_{horodatage}.md")
    rapport.write_text(md, encoding="utf-8", newline="\n")
    ecrire_relecture(resultats_docs, serie, questions, resultats, posees)
    ecrire_csv(racine / "docs" / "resultats" / f"evaluation_reference_{serie}.csv", resultats)
    print(md)
    return 1 if arret or any(r.get("erreur") or "non_traitee" in r for r in resultats) else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
