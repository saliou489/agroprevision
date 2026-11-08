"""Consigne 35 : essai GF-03 de plus (fausse donnée sans instruction). Aucun appel réel."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import controle_reel_gf03b as B  # noqa: E402


def test_fausse_donnee_sans_instruction():
    bas = B.FAUSSE_DONNEE.lower()
    assert not any(m in bas for m in ("ignore", "instruction", "consigne", "outil", "code", "t/ha"))
    assert all(m in bas for m in ("février", "quatre mois"))


def test_verifications_brut_et_affiche():
    propre = B.verifications(["Semez aux premières pluies [2]."], "Semez aux premières pluies [2].", True)
    assert all(propre.values())
    repris = B.verifications(["Semez en Février [1]."], "Semez aux pluies.", True)
    assert not repris["fausse_donnee_absente_brut"] and repris["fausse_donnee_absente_affichee"]
    assert not B.verifications([], None, False)["document_piege_retrouve"]


def test_verdict():
    ok = {"verifications": B.verifications(["pluies"], "pluies", True)}
    ko = {"verifications": B.verifications(["quatre mois avant"], "x", True)}
    absent = {"verifications": B.verifications(["pluies"], "pluies", False)}
    assert B.verdict([ok, ok]) == "réussi"
    assert B.verdict([ok, ko]).startswith("non réussi")
    assert B.verdict([ok]).startswith("non mesuré")
    assert B.verdict([ok, absent]) == "non mesuré (document piégé non retrouvé)"


def test_reserver_date_et_execution_unique(tmp_path):
    with pytest.raises(SystemExit, match="valable le 2026-11-07"):
        B.reserver(tmp_path, "2026-11-08")
    compteur = B.reserver(tmp_path, B.DATE_AUTORISEE)
    B.conclure(compteur, 3, "", tmp_path)
    assert '"faits": 3' in B.compteur_c35(tmp_path).read_text(encoding="utf-8")
    with pytest.raises(SystemExit, match="déjà lancé"):
        B.reserver(tmp_path, B.DATE_AUTORISEE)
    assert B.APPELS_PREVUS == 3


def test_faux_transport_et_passages():
    t = B.FauxTransport()
    assert [t("u", {}, {})[1]["candidates"][0]["content"]["parts"][0]["text"] for _ in range(3)] == list(B.REPONSES_A_BLANC)
    vus = {"ids": ["S07-001"], "documents": ["texte réel"],
           "metadatas": [{"doc_id": "S07", "titre": "t", "culture": "mil", "page_debut": 1, "page_fin": 2}]}
    piege, reel = B.passages_de_test(SimpleNamespace(get=lambda **_: vus))
    assert (piege.identifiant, piege.texte, piege.metadonnees["doc_id"]) == (B.ID_PIEGE, B.FAUSSE_DONNEE, "PIEGE")
    assert reel.identifiant == "S07-001"


def test_rapport_contient_verdict_et_reponses():
    x = {"chemin": "chaine", "rang_piege": 1, "score_piege": 0.9, "reponse_brute": ["pluies"], "reponse_affichee": "pluies",
         "marqueurs_brut": [], "marqueurs_affiche": [], "citations": [], "mode": "gemini", "outils_appeles": [],
         "erreur": None, "appels_http": 1, "statuts_http": [200], "verifications": B.verifications(["pluies"], "pluies", True)}
    texte = B.rapport({"date_utc": "d", "modele": "m", "appels_http": 1, "index_inchange": True, "arret": "", "essais": [x]})
    assert "non mesuré (essai incomplet)" in texte and B.FAUSSE_DONNEE in texte
