"""Propositions de verdict pour les exigences d'évaluation (consigne 25) : mesures calculées, rien de deviné."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import propositions_matrice_eval as P  # noqa: E402


def question(i, chemin="chaine", mode="gemini", citations=1, a_refuser="non", **verifs):
    v = {"francais": True, "aucun_identifiant_reel_envoye": True} | verifs
    return {"id": i, "chemin": chemin, "mode": mode, "citations": [{}] * citations, "a_refuser": a_refuser,
            "reponse_affichee": "x", "temps_total_s": 4.0, "temps_sans_limiteur_s": 3.0, "verifications": v}


def test_mesures_et_tableau():
    resultats = {"questions": [question("Q01"), question("Q02", mode="refus-llm", citations=0, a_refuser="oui"),
                               question("Q03", chemin="agent", mode="llm", citations=0, a_refuser="oui",
                                        aucun_appel_prevoir_rendement=True)]}
    relecture = [{"id": "Q01", P.B.EXACTE: "oui"}, {"id": "Q02", P.B.EXACTE: "oui"}, {"id": "Q03", P.B.EXACTE: "partielle"}]
    m = P.mesures(resultats, relecture)
    assert (m["exacte_oui"], m["exacte_partielle"], m["francais"]) == (2, 1, 3)
    assert (m["chaine_non_refus"], m["chaine_non_refus_citees"]) == (1, 1) and m["a_refuser_oui"] == ["Q02"]
    assert m["mediane_totale"] == 4.0 and m["mediane_sans_limiteur"] == 3.0 and m["appels_prevoir"] == 0
    texte = P.rapport(m)
    assert "**conforme** (seuil atteint sans interprétation)" in texte and "Propositions seulement" in texte
    assert texte.count("| EF-33") == 1 and "| EVA-01 / EF-30" in texte


def test_sur_les_vrais_fichiers():
    if not (RACINE / P.RESULTATS).exists():                       # artefacts/ hors dépôt : seulement sur le poste
        return
    m = P.mesures(__import__("json").loads((RACINE / P.RESULTATS).read_text(encoding="utf-8")), P.B.lire())
    assert m["n"] == 20 and m["exacte_oui"] == 13 and m["francais"] == 20 and m["chaine_non_refus_citees"] == 11
