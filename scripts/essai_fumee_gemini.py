"""US25 : essai de fumée Gemini (consigne 17) : premier appel réel, 5 questions de TEST, une seule fois.

Usage (service Docker « fumee », le seul qui reçoit AGRO_GEMINI_CLE et AGRO_GEMINI_MODELE depuis .env) :
    docker compose --profile fumee run --rm fumee python scripts/essai_fumee_gemini.py --appel-reel-confirme-par-saliou
Garde-fous :
* sans le drapeau, arrêt avant tout réseau ; présence des deux variables vérifiée SANS afficher leur valeur ;
* au plus PLAFOND_APPELS appels HTTP pour TOUT l'essai (tentatives comprises, compteur dans
  artefacts/essai_fumee/etat.json) ; aucune relance : à la première réponse non-200, arrêt, code et message de
  Google enregistrés (sans la clé ni les en-têtes) ;
* une seule seconde tentative (--correction-format), permise seulement après une erreur de FORMAT dont le
  message nomme le champ fautif.
Même chemin que l'assistant : chaîne RAG (questions de corpus et hors corpus), agent (questions de parcelle,
jeton d'un compte producteur TEMPORAIRE et fictif, paquet désigné), pseudonymisation, liste fermée, gabarit,
refus. Ce ne sont PAS les 20 questions de référence : rien n'est réglé à partir de cet essai.
Sorties : artefacts/essai_fumee/ (journal des prompts et résultats complets, ignorés par Git) et
docs/resultats/essai_fumee_gemini.md (identifiants de parcelle remplacés par leur alias).
"""

import contextlib
import csv
import json
import os
import re
import sys
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.rag.agent import executer, fr  # noqa: E402
from agroprevision.rag.chaine import (  # noqa: E402
    MAX_CITATIONS,
    ClientGemini,
    ErreurLLM,
    Journal,
    citation,
    est_francais,
    pseudonymiser,
    repondre,
    transport_httpx,
)

DRAPEAU = "--appel-reel-confirme-par-saliou"
CORRECTION = "--correction-format"
PLAFOND_APPELS = 12
RELANCE_ET_REPLI = False             # D-75 désactivé ici : l'essai mesure l'erreur brute, sans la masquer
VARIABLES = ("AGRO_GEMINI_CLE", "AGRO_GEMINI_MODELE")
HOTE = "generativelanguage.googleapis.com"
PAQUET = "gru-tout-2022-2024-8334c7d"                       # paquet désigné (.env.example, US21)
CHAMPS_INTERDITS = ("cooperative", "departement", "region", "latitude", "longitude", "surface_ha", "variete")
MOTS_SENSIBLES = ("cooperative", "coopérative", "departement", "département")
NON_MESURE = [
    "délai du premier jeton : il faut l'envoi progressif (streaming), non implémenté ;",
    "temps « à froid » et « à chaud » : un seul passage ici ;",
    "qualité des réponses : jugement réservé à Saliou et aux 20 questions de référence (non écrites) ;",
    "seuil de refus : NON réglé sur cet essai (SEUIL_PROVISOIRE inchangé).",
]


class PlafondAtteint(RuntimeError):
    """Le budget d'appels HTTP de l'essai est épuisé : aucun appel de plus."""


def nettoyer(texte: str, cle: str) -> str:
    """Retire la clé d'un texte (message d'erreur, réponse) ; ne l'affiche jamais."""
    return texte.replace(cle, "***") if cle else texte


@dataclass
class Compteur:
    """Transport compté : plafond global, arrêt à la première réponse non-200, jetons de usageMetadata."""

    transport: Callable[[str, dict[str, str], dict[str, Any]], tuple[int, dict[str, Any]]]
    deja: int
    cle: str
    plafond: int = PLAFOND_APPELS
    appels: int = 0
    erreur: dict[str, Any] | None = None
    jetons: list[dict[str, int]] = field(default_factory=list)
    statuts: list[int] = field(default_factory=list)          # code HTTP de chaque réponse reçue

    def __call__(self, url: str, entetes: dict[str, str], corps: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        if self.erreur is not None or self.deja + self.appels >= self.plafond:
            self.erreur = self.erreur or {"statut": None, "message": f"plafond de {self.plafond} appels HTTP atteint"}
            raise PlafondAtteint(self.erreur["message"])
        self.appels += 1
        try:
            statut, donnees = self.transport(url, entetes, corps)
        except Exception as e:
            self.erreur = {"statut": None, "message": nettoyer(f"échec du transport ({type(e).__name__}) : {e}", self.cle)}
            raise
        self.statuts.append(statut)
        if statut != 200:
            brut = donnees.get("error", {}).get("message", "") if isinstance(donnees, dict) else ""
            self.erreur = {"statut": statut, "message": nettoyer(str(brut) or "(aucun message)", self.cle)}
        else:
            usage = donnees.get("usageMetadata", {}) if isinstance(donnees, dict) else {}
            self.jetons.append({k: v for k, v in usage.items() if isinstance(v, int)})
        return statut, donnees


def erreur_de_format(erreur: dict[str, Any] | None) -> bool:
    """Erreur de FORMAT de requête (400) dont le message nomme explicitement un champ entre guillemets."""
    return bool(erreur and erreur.get("statut") == 400 and re.search(r"\"[A-Za-z_][\w.\[\]]*\"", erreur["message"]))


def lire_etat(chemin: Path) -> dict[str, Any]:
    if chemin.exists():
        return json.loads(chemin.read_text(encoding="utf-8"))
    return {"tentatives": 0, "appels": 0, "derniere_erreur": None}


def ecrire_json(chemin: Path, donnees: Any) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(donnees, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def refus_tentative(etat: dict[str, Any], correction: bool) -> str | None:
    """Une tentative, plus UNE seconde après une erreur de format nommant le champ ; rien au-delà."""
    if etat["tentatives"] == 0:
        return "aucun échec antérieur : --correction-format est sans objet" if correction else None
    if etat["tentatives"] == 1 and correction:
        if erreur_de_format(etat["derniere_erreur"]):
            return None
        return "seconde tentative refusée : le premier échec n'est pas une erreur de format nommant le champ"
    return "essai déjà lancé : une seule exécution réelle est autorisée"


def charger_questions(chemin: Path) -> list[dict[str, str]]:
    with chemin.open(encoding="utf-8", newline="") as f:
        questions = list(csv.DictReader(f))
    if any("2025" in q["question"] for q in questions):
        raise ValueError("2025 est scellée (protocole T) : aucune question ne doit la viser")
    return questions


def mots_sensibles(texte: str) -> list[str]:
    bas = texte.lower()
    return sorted({m for m in MOTS_SENSIBLES if m in bas})


def verifier(q: dict[str, str], r: Any, prompt: str, retrouves: list[dict], prevision: dict | None,
             sensibles: list[str]) -> dict[str, bool]:
    """Vérifications automatiques d'une question (oui/non)."""
    v = {"francais": est_francais(r.texte),
         "citations_au_plus_3": len(r.citations) <= MAX_CITATIONS,
         "citations_retrouvees": all(c in retrouves for c in r.citations),
         "aucun_identifiant_reel_envoye": not re.search(r"\bPAR\d{4}\b|\bOBS\d{5}\b|\bCOOP-[A-Z]{3}-\d{2}\b", prompt)
         and not any(s in prompt for s in sensibles)
         and not any(f"\"{c}\"" in prompt for c in CHAMPS_INTERDITS)}
    if q["type"] == "hors_corpus":
        v["refus"] = bool(r.refus)
    if q["type"] == "parcelle":
        vrai = pseudonymiser(q["question"])[1].get("PARCELLE_1", "")
        v["chiffre_du_gabarit"] = (prevision is not None and r.mode in ("gabarit", "gabarit+llm")
                                   and f"{fr(round(float(prevision['q50']), 2))} t/ha" in r.texte)
        v["aucun_mot_cooperative_departement_envoye"] = not mots_sensibles(prompt)
        v["alias_restaure"] = bool(vrai) and vrai in r.texte and "PARCELLE_" not in r.texte
    return v


@dataclass
class Contexte:
    recherche: Callable[[str, str | None], dict]
    appeler_api: Callable[[str, str, str], tuple[int, dict]]
    jeton: str
    sensibles: list[str]


@contextlib.contextmanager
def preparer(racine: Path, questions: list[dict[str, str]]) -> Iterator[Contexte]:  # pragma: no cover - vrais modèles
    """Index local, e5-small hors ligne, API en processus avec un compte producteur TEMPORAIRE (détruit après)."""
    import secrets
    import tempfile

    import pandas as pd
    from fastapi.testclient import TestClient

    from agroprevision.api.app import creer_app
    from agroprevision.api.securite import hacher
    from agroprevision.rag.index import EncodeurE5, ouvrir_index, rechercher

    parcelles = sorted({p for q in questions for p in re.findall(r"\bPAR\d{4}\b", q["question"])})
    infos = pd.read_csv(racine / "data" / "clean" / "parcelles_clean.csv",
                        usecols=["parcelle_id", "annee", "cooperative", "region", "departement"])
    infos = infos[infos["parcelle_id"].isin(parcelles) & infos["annee"].isin([2022, 2023, 2024])]
    sensibles = sorted({str(x) for c in ("cooperative", "region", "departement") for x in infos[c]})
    collection, encodeur = ouvrir_index(racine / "artefacts" / "index_rag"), EncodeurE5()
    with tempfile.TemporaryDirectory() as dossier:
        mot = secrets.token_urlsafe(12)
        comptes = Path(dossier) / "comptes.json"
        comptes.write_text(json.dumps({"comptes": [{"identifiant": "essai-fumee", "role": "producteur",
                                                    "hash": hacher(mot, tours=4), "parcelles": parcelles}]}),
                           encoding="utf-8")
        client = TestClient(creer_app({"AGRO_JWT_CLE": secrets.token_urlsafe(48), "AGRO_COMPTES": str(comptes),
                                       "AGRO_PAQUET": str(racine / "artefacts" / PAQUET)}))
        jeton = client.post("/auth/jeton", data={"username": "essai-fumee", "password": mot}).json()["access_token"]

        def appeler(parcelle_id: str, jour: str, jeton_: str) -> tuple[int, dict]:
            r = client.get("/previsions", params={"parcelle_id": parcelle_id, "date": jour},
                           headers={"Authorization": f"Bearer {jeton_}"})
            return r.status_code, r.json()

        yield Contexte(lambda q, c: rechercher(q, collection, encodeur, culture=c), appeler, jeton, sensibles)


def sortie_possible() -> str | None:  # pragma: no cover - connexion TCP seule, aucune requête HTTP
    import socket
    try:
        socket.create_connection((HOTE, 443), timeout=10).close()
    except OSError as e:
        return f"le conteneur ne peut pas joindre {HOTE}:443 ({type(e).__name__})"
    return None


def poser(q: dict[str, str], ctx: Contexte, client: ClientGemini, compteur: Compteur, journal: Journal) -> dict:
    """Une question, par le chemin réel de l'assistant ; temps total mesuré avec une horloge monotone."""
    retrouves: list[dict] = []
    previsions: list[dict] = []

    def recherche(question: str, culture: str | None) -> dict:
        r = ctx.recherche(question, culture)
        retrouves.extend(citation(p) for p in r["passages"])
        return r

    def appeler_api(parcelle_id: str, jour: str, jeton: str) -> tuple[int, dict]:
        statut, corps = ctx.appeler_api(parcelle_id, jour, jeton)
        if statut == 200:
            previsions.append(corps)
        return statut, corps

    n_journal, n_appels, n_jetons = len(journal.entrees), compteur.appels, len(compteur.jetons)
    debut = time.monotonic()
    try:
        if q["type"] == "parcelle":
            r: Any = executer(q["question"], client, ctx.jeton, appeler_api, recherche, journal,
                              repli=RELANCE_ET_REPLI)
        else:
            r = repondre(q["question"], recherche, client, journal, repli=RELANCE_ET_REPLI)
    except ErreurLLM as erreur:
        r = None
        if compteur.erreur is None:                          # réponse 200 illisible : arrêt aussi, sans relance
            compteur.erreur = {"statut": 200, "message": str(erreur)}
    duree = time.monotonic() - debut
    prompt = "\n".join(e["systeme"] + "\n" + "\n".join(m["contenu"] for m in e["messages"])
                       for e in journal.entrees[n_journal:])           # texte réellement envoyé, relu tel quel
    jetons: dict[str, int] = {}
    for j in compteur.jetons[n_jetons:]:
        for k, v in j.items():
            jetons[k] = jetons.get(k, 0) + v
    resultat = {"id": q["id"], "type": q["type"], "question": q["question"], "attendu_court": q["attendu_court"],
                "temps_total_s": round(duree, 3), "appels_http": compteur.appels - n_appels, "jetons": jetons,
                "envois_journalises": len(journal.entrees) - n_journal}
    if r is None:
        return {**resultat, "erreur": compteur.erreur}
    return {**resultat, "reponse_affichee": r.texte, "mode": r.mode, "citations": r.citations,
            "verifications": verifier(q, r, prompt, retrouves, previsions[-1] if previsions else None, ctx.sensibles)}


def en_alias(texte: str, question: str) -> str:
    for alias, vrai in pseudonymiser(question)[1].items():
        texte = texte.replace(vrai, alias)
    return texte


def rapport_md(sortie: dict[str, Any]) -> str:
    oui = {True: "oui", False: "non"}
    lignes = ["# Essai de fumée Gemini (consigne 17) : sorties réelles", "",
              f"> Généré par `scripts/essai_fumee_gemini.py` le {sortie['date_utc']}. Modèle : `{sortie['modele']}`. "
              f"Tentative {sortie['tentative']}. Appels HTTP : {sortie['appels_http']} (cumul de l'essai : "
              f"{sortie['appels_cumules']} sur {PLAFOND_APPELS}). Ces 5 questions sont des questions de TEST, pas les "
              "20 questions de référence. Les identifiants de parcelle sont remplacés par leur alias.", ""]
    if sortie["erreur"]:
        e = sortie["erreur"]
        if e["statut"] is None:                              # aucune réponse HTTP : erreur locale, pas un message de Google
            lignes += ["## Arrêt sur erreur", "", "- Code HTTP : aucun (aucune réponse HTTP reçue de Google)",
                       f"- Erreur locale du transport : {e['message']}", ""]
        else:
            lignes += ["## Arrêt sur erreur", "", f"- Code HTTP : {e['statut']}", f"- Message de Google : {e['message']}", ""]
    for r in sortie["questions"]:
        q = r["question"]
        lignes += [f"## {r['id']} ({r['type']})", "", f"**Question** : {en_alias(q, q)}", "",
                   f"**Attendu (court)** : {r['attendu_court']}", ""]
        if "reponse_affichee" not in r:
            lignes += [f"**Non traitée** : {r['erreur']['message'] if r.get('erreur') else 'essai arrêté avant'}", ""]
            continue
        lignes += ["**Réponse affichée** :", ""] + [f"> {ligne}" for ligne in en_alias(r["reponse_affichee"], q).split("\n")]
        lignes += ["", f"- Mode : `{r['mode']}`",
                   "- Citations : " + ("; ".join(f"{c['doc_id']} p. {c['pages']}" for c in r["citations"]) or "aucune"),
                   f"- Temps total : {r['temps_total_s']} s ; appels HTTP : {r['appels_http']} ; "
                   f"jetons : {json.dumps(r['jetons'], ensure_ascii=False) if r['jetons'] else 'non renvoyés'}", "",
                   "| Vérification | Résultat |", "|---|---|"]
        lignes += [f"| {k} | {oui[v]} |" for k, v in r["verifications"].items()] + [""]
    lignes += ["## Vérifications globales", "", "| Vérification | Résultat |", "|---|---|"]
    lignes += [f"| {k} | {oui[v]} |" for k, v in sortie["verifications_globales"].items()]
    lignes += ["", "## Non mesuré", ""] + [f"- {n}" for n in NON_MESURE] + [""]
    return "\n".join(lignes)


def main(argv: list[str], environ: dict[str, str] | None = None, transport: Any = None, racine: Path = RACINE,
         preparation: Callable[[Path, list[dict[str, str]]], Any] = preparer,
         sortie_reseau: Callable[[], str | None] = sortie_possible) -> int:
    env = dict(os.environ) if environ is None else environ
    if DRAPEAU not in argv:
        print(f"Arrêt avant tout réseau : l'appel réel exige le drapeau {DRAPEAU} (ordre écrit de Saliou).")
        return 2
    presence = {v: bool(env.get(v)) for v in VARIABLES}
    for v, ok in presence.items():
        print(f"{v} définie : {'oui' if ok else 'non'}")
    if not all(presence.values()):
        return 3
    dossier = racine / "artefacts" / "essai_fumee"
    etat = lire_etat(dossier / "etat.json")
    refus = refus_tentative(etat, CORRECTION in argv)
    if refus:
        print(f"Arrêt : {refus}.")
        return 4
    questions = charger_questions(racine / "docs" / "rag" / "questions_fumee.csv")
    raison = sortie_reseau()
    if raison:
        print(f"Arrêt : {raison}. Aucun contournement.")
        return 5
    etat["tentatives"] += 1
    ecrire_json(dossier / "etat.json", etat)                 # compté AVANT le premier appel
    cle = env["AGRO_GEMINI_CLE"]
    compteur = Compteur(transport or transport_httpx, etat["appels"], cle)
    client = ClientGemini(env, transport=compteur, relance=RELANCE_ET_REPLI)
    journal = Journal(dossier / f"journal_prompts_tentative{etat['tentatives']}.jsonl")
    resultats = []
    with preparation(racine, questions) as ctx:
        for q in questions:
            if compteur.erreur is not None:
                resultats.append({"id": q["id"], "type": q["type"], "question": q["question"],
                                  "attendu_court": q["attendu_court"], "erreur": None})
                continue
            resultats.append(poser(q, ctx, client, compteur, journal))
    etat["appels"] += compteur.appels
    etat["derniere_erreur"] = compteur.erreur
    ecrire_json(dossier / "etat.json", etat)
    sortie = {"date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "modele": client.modele,
              "tentative": etat["tentatives"], "appels_http": compteur.appels, "appels_cumules": etat["appels"],
              "erreur": compteur.erreur, "questions": resultats}
    texte_journal = journal.chemin.read_text(encoding="utf-8") if journal.chemin and journal.chemin.exists() else ""
    md = rapport_md({**sortie, "verifications_globales": {}})
    sortie["verifications_globales"] = {
        "cle_absente_du_journal": cle not in texte_journal,
        "cle_absente_des_erreurs": cle not in json.dumps(compteur.erreur, ensure_ascii=False),
        "cle_absente_des_resultats_et_du_rapport": cle not in json.dumps(resultats, ensure_ascii=False) and cle not in md}
    ecrire_json(dossier / f"resultats_tentative{etat['tentatives']}.json", sortie)
    md = rapport_md(sortie)
    (racine / "docs" / "resultats" / "essai_fumee_gemini.md").write_text(md, encoding="utf-8", newline="\n")
    print(md)
    return 1 if compteur.erreur else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
