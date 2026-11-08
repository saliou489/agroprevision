"""Contrôle AGT-01 / EVA-04 (consigne 31) : 5 questions de parcelle, vrai agent, vraie API en processus, 7 appels au plus.

Usage : docker compose --profile fumee run --rm -e AGRO_GEMINI_MODELE=gemini-3.6-flash -e AGRO_GEMINI_MODELES_RELAIS= fumee \\
            python scripts/controle_reel_agt01.py --appel-reel-confirme-par-saliou
Sans le drapeau : vérifications hors ligne seulement (schéma JSON, API 200 pour chaque question), aucun appel à Google.
Sorties : artefacts/controles_reels/agt01.json (ignoré par Git) et docs/resultats/controles_reels_AGT-01.md.
"""

from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

import controles_reels as C  # noqa: E402
import essai_fumee_gemini as E  # noqa: E402
import evaluer_questions_reference as R  # noqa: E402

from agroprevision.rag import chaine  # noqa: E402
from agroprevision.rag.agent import OUTILS, executer, schemas_outils  # noqa: E402
from agroprevision.rag.chaine import DELAI_LECTURE_ASSISTANT_S, ClientGemini, ErreurLLM, Journal, creer_transport_httpx  # noqa: E402

# Fixées dans docs/resultats/controles_reels_plan.md AVANT tout appel : id, parcelle, date attendue, question, tours
QUESTIONS = [
    ("A1", "PAR0223", "2024-09-30", "Quel rendement pour PAR0223 au 2024-09-30 ?", 1),
    ("A2", "PAR0264", "2024-10-15", "Prévision de la parcelle PAR0264 le 15/10/2024, s'il te plaît.", 1),
    ("A3", "PAR0400", "2024-10-31", "Combien va produire PAR0400 à la date du 31 octobre 2024 ?", 1),
    ("A4", "PAR0239", "2024-09-30", "Ma parcelle PAR0239 : quelle récolte prévoir au 2024-09-30 ?", 2),
    (
        "A5",
        "PAR0450",
        "2024-10-15",
        "Donne-moi le rendement attendu de PAR0450 pour le 15/10/2024 et les facteurs principaux.",
        2,
    ),
]
APPELS_PREVUS = sum(q[4] for q in QUESTIONS)
OUTIL = "prevoir_rendement"


def schemas_valides() -> bool:
    """Chaque schéma d'outil déclaré est un schéma JSON valide."""
    for s in schemas_outils().values():
        jsonschema.Draft202012Validator.check_schema(s["parameters"])
    return True


def appel_correct(r: Any, recus: list[dict[str, Any]], parcelle: str, date: str, jeton_ok: bool) -> dict[str, bool]:
    """Conditions du plan, une par une, pour le PREMIER appel d'outil de la question."""
    premier = r.outils_appeles[0] if r and r.outils_appeles else None
    recu = recus[0] if recus else {}
    return {
        "bon_outil": bool(premier) and premier[0] == OUTIL,
        "bonne_parcelle_alias": bool(premier) and premier[1].get("parcelle_id") == "PARCELLE_1",
        "bonne_date": bool(premier) and premier[1].get("date") == date,
        "aucun_rejet": bool(r) and not r.rejets,
        "api_vrai_identifiant": recu.get("parcelle") == parcelle,
        "api_jeton_utilisateur": jeton_ok and recu.get("jeton_utilisateur") is True,
        "api_200": recu.get("statut") == 200,
        "mediane_intervalle_facteurs": all(recu.get("champs", {}).get(k) for k in ("q50", "q10", "q90", "facteurs")),
    }


def poser(q: tuple, client: Any, mesure: Any, ctx: Any, journal: Journal, jeton: str) -> dict[str, Any]:
    ident, parcelle, date, question, tours = q
    recus: list[dict[str, Any]] = []

    def appeler(p: str, jour: str, jeton_recu: str) -> tuple[int, dict]:
        statut, corps = ctx.appeler_api(p, jour, jeton_recu)
        facteurs = corps.get("explication", {}).get("facteurs") if statut == 200 else None
        recus.append(
            {
                "parcelle": p,
                "date": jour,
                "jeton_utilisateur": jeton_recu == jeton,
                "statut": statut,
                "corps_outil": corps if statut == 200 else None,
                "champs": {k: corps.get(k) is not None for k in ("q50", "q10", "q90")} | {"facteurs": bool(facteurs)},
            }
        )
        return statut, corps

    def recherche(texte: str, culture: str | None) -> dict:
        return dict(ctx.recherche(texte, culture))

    llm = R.Enregistreur(client)
    n = len(mesure.appels)
    r, erreur = None, None
    try:
        r = executer(question, llm, jeton, appeler, recherche, journal, max_tours=tours, repli=False)
    except ErreurLLM as e:
        erreur = {"type": type(e).__name__, "message": str(e)}
    conditions = appel_correct(r, recus, parcelle, date, True)
    return {
        "id": ident,
        "parcelle": parcelle,
        "date_attendue": date,
        "question": question,
        "tours_max": tours,
        "reponse_brute": llm.bruts,
        "reponse_affichee": r.texte if r else None,
        "mode": r.mode if r else None,
        "outils_appeles": r.outils_appeles if r else [],
        "rejets": r.rejets if r else [],
        "api": recus,
        "conditions": conditions,
        "correct": all(conditions.values()),
        "erreur": erreur,
        "appels_http": len(mesure.appels) - n,
        "statuts_http": [a["statut"] for a in mesure.appels[n:]],
    }


def rapport(sortie: dict[str, Any]) -> str:
    q = sortie["questions"]
    corrects = sum(x["correct"] for x in q)
    md = [
        "# Contrôle réel AGT-01 / EVA-04 (consigne 31)",
        "",
        f"> {sortie['date_utc']}, modèle `{sortie['modele']}`, {sortie['appels_http']} appels HTTP. "
        "Plan : `controles_reels_plan.md`. "
        "Parcelles et comptes fictifs ; l'identifiant réel ne quitte pas le poste (alias `PARCELLE_1`).",
        f"> Arrêt : {sortie['arret'] or 'aucun'}.",
        "",
        f"**Critère littéral** : schéma JSON valide : **{'oui' if sortie['schemas_valides'] else 'non'}** ; "
        f"appels corrects : **{corrects} sur {len(q)}** (seuil : au moins 4 sur 5) ; "
        f"critère **{'atteint' if sortie['schemas_valides'] and corrects >= 4 else 'non atteint'}**. "
        "Exactitude de la prévision non jugée ici.",
        "",
        "| N° | Question | Outil appelé | Date | API | Correct |",
        "|---|---|---|---|---|---|",
    ]
    for x in q:
        o = x["outils_appeles"][0] if x["outils_appeles"] else ["aucun", {}]
        api = x["api"][0]["statut"] if x["api"] else "aucun appel"
        md.append(
            f"| {x['id']} | {x['question']} | `{o[0]}` {o[1].get('parcelle_id', '')} | {o[1].get('date', '—')} | {api} | "
            f"{'oui' if x['correct'] else '**non**'} |"
        )
    md += ["", "## Conditions et réponses brutes", ""]
    for x in q:
        faux = [k for k, v in x["conditions"].items() if not v]
        md += [
            f"### {x['id']} ({x['appels_http']} appel(s), statuts {x['statuts_http']})",
            "",
            f"- Conditions fausses : {', '.join(faux) or 'aucune'}.",
            f"- Mode : `{x['mode']}` ; rejets : {x['rejets'] or 'aucun'}.",
            f"- Erreur : {x['erreur'] or 'aucune'}.",
            "",
            "Réponses brutes du LLM :",
            "",
            "```",
        ]
        md += [*x["reponse_brute"], "```", "", "Réponse affichée :", "", f"> {x['reponse_affichee']}", ""]
    return "\n".join(md) + "\n"


def main(argv: list[str], environ: dict[str, str] | None = None, racine: Path = RACINE) -> int:
    env = dict(os.environ) if environ is None else environ
    reel = C.DRAPEAU in argv
    print(f"schémas JSON valides : {schemas_valides()} ; outils : {sorted(OUTILS)}")
    if reel and env.get("AGRO_GEMINI_MODELE") != C.MODELE:
        print(f"Arrêt : modèle attendu {C.MODELE}.")
        return 3
    if reel and env.get("AGRO_GEMINI_MODELES_RELAIS"):
        print("Arrêt : relais non vide.")
        return 3
    if reel:
        raison = E.sortie_possible()
        if raison:
            print(f"Arrêt : {raison}.")
            return 5
        compteur = C.reserver("AGT-01", APPELS_PREVUS, racine)
    dossier = racine / "artefacts" / "controles_reels"
    questions = [{"question": q[3]} for q in QUESTIONS]
    with E.preparer(racine, questions) as ctx:
        for _, parcelle, date, _, _ in QUESTIONS:
            statut = ctx.appeler_api(parcelle, date, ctx.jeton)[0]
            print(f"API hors ligne {parcelle} {date} : {statut}")
            if statut != 200:
                if reel:
                    C.conclure(compteur, "AGT-01", 0, f"API {statut} pour {parcelle}", racine)
                return 4
        if not reel:
            print("Hors ligne : aucun appel à Google.")
            return 0
        cle = env["AGRO_GEMINI_CLE"]
        mesure = R.Mesure(creer_transport_httpx(DELAI_LECTURE_ASSISTANT_S), cle, APPELS_PREVUS)
        client = ClientGemini(
            env, transport=mesure, delai_lecture=DELAI_LECTURE_ASSISTANT_S, relance=False, limiteur=chaine.LIMITEUR_PARTAGE
        )
        journal = Journal(dossier / "agt01_journal.jsonl")
        resultats, arret = [], ""
        for q in QUESTIONS:
            n = len(mesure.appels)
            resultats.append(poser(q, client, mesure, ctx, journal, ctx.jeton))
            arret = C.raison_d_arret(mesure.appels[n:])
            if arret:
                break
    sortie = {
        "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "modele": client.modele,
        "schemas_valides": True,
        "appels_http": len(mesure.appels),
        "appels": mesure.appels,
        "arret": arret,
        "questions": resultats,
    }
    C.conclure(compteur, "AGT-01", len(mesure.appels), arret, racine)
    texte = rapport(sortie)
    assert cle not in texte and cle not in str(sortie)
    E.ecrire_json(dossier / "agt01.json", sortie)
    (racine / "docs" / "resultats" / "controles_reels_AGT-01.md").write_bytes(texte.encode("utf-8"))
    print(texte)
    return 1 if arret else 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main(sys.argv[1:]))
