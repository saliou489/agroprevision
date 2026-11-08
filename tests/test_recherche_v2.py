"""Recherche v2 (consigne 25, D-91) : découpage court, options désactivées (nettoyage, titre en tête), script de
mesure. Encodeur factice, aucun modèle, aucun réseau."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

import mesurer_recherche_v2 as M  # noqa: E402

from agroprevision.rag.corpus import (  # noqa: E402
    DECOUPAGES,
    MOTS_MAX,
    MOTS_MIN,
    Document,
    decouper,
    mot_illisible,
    sans_mots_illisibles,
    version_recherche,
)
from agroprevision.rag.index import EncodeurFaux, construire_index, rechercher, texte_encode  # noqa: E402


def document(pages, titre="Catalogue des variétés de maïs"):
    return Document("S05", titre, "FAO", "2008", "https://exemple.invalid", "maïs", Path("x.pdf"), pages, [])


def test_v1_par_defaut_et_v2_choisissable():
    """Consigne 27 : D-91 rejetée, v1 par défaut ; la v2 reste un essai qui se construit."""
    assert (MOTS_MIN, MOTS_MAX) == DECOUPAGES["v1"] == (300, 500) and DECOUPAGES["v2"] == (150, 250)
    assert version_recherche({}) == version_recherche({"AGRO_RECHERCHE_VERSION": ""}) == "v1"
    assert version_recherche({"AGRO_RECHERCHE_VERSION": "v2"}) == "v2"
    texte = [" ".join(f"mot{i}" for i in range(600))]
    v1 = decouper(document(texte), *DECOUPAGES["v1"])
    v2 = decouper(document(texte), *DECOUPAGES["v2"])
    assert all(p.mots <= 500 for p in v1) and len(v1) == 2 and all(p.mots <= 250 for p in v2) and len(v2) == 3
    assert [p.texte for p in decouper(document(texte))] == [p.texte for p in v1]


def test_version_inconnue_refusee():
    import pytest
    with pytest.raises(ValueError, match="AGRO_RECHERCHE_VERSION"):
        version_recherche({"AGRO_RECHERCHE_VERSION": "v3"})


def test_nettoyage_retire_les_mots_illisibles_et_les_controles():
    mot = "GHHKECEKVÅVIQP"
    assert mot_illisible(mot)
    sortie = sans_mots_illisibles(f"Le projet Desira {mot} a testé\x02 des variétés\nligne deux")
    assert mot not in sortie and "\x02" not in sortie and sortie.split("\n")[1] == "ligne deux"
    assert "Desira" in sortie and "variétés" in sortie


def test_titre_en_tete_pour_le_seul_vecteur(tmp_path):
    p = decouper(document(["EARLY THAI Population sélectionnée 85-90 jours 4 t/ha " * 20]))[0]
    assert texte_encode(p, True).startswith("Catalogue des variétés de maïs. ") and texte_encode(p, False) == p.texte
    col = construire_index([p], EncodeurFaux(), tmp_path / "i", titre_en_tete=True)
    assert col.metadata["titre_en_tete"] is True and col.get(include=["documents"])["documents"] == [p.texte]
    r = rechercher("catalogue des variétés de maïs", col, EncodeurFaux(), seuil=0.0)
    assert r["passages"][0]["texte"] == p.texte                                     # le texte cité ne change pas


def test_script_de_mesure_sur_un_index_factice(tmp_path):
    docs = [document(["Le cycle de la variété EARLY THAI est de 85 à 90 jours. " * 30]),
            Document("S06", "Sorgho", "IRAT", "1967", "u", "sorgho", Path("y.pdf"), ["Semis du sorgho fin juin. " * 40], [])]
    passages, exclus = M.passages_de(docs, M.VARIANTES["b_passages_courts"])
    assert exclus == 0 and {p.doc_id for p in passages} == {"S05", "S06"}
    nettoyes, _ = M.passages_de(docs, M.VARIANTES["a_nettoyage"])
    assert len(nettoyes) < len(passages)                                             # 300 à 500 mots : moins de passages
    col = construire_index(passages, EncodeurFaux(), tmp_path / "i")
    questions = [{"id": "Q17", "question": "cycle de la variété EARLY THAI", "culture": "maïs", "document_attendu": "S05"},
                 {"id": "Q13", "question": "semis du sorgho", "culture": "sorgho", "document_attendu": "S06 p. 4"}]
    res = M.mesurer(questions, lambda q, c: rechercher(q, col, EncodeurFaux(), seuil=0.0, culture=c))
    assert res["Q17"]["trouve"] and res["Q13"]["trouve"] and res["Q13"]["pages_du_document_attendu"]
    mesures = {n: {"n_passages": 1, "exclus": 0, "reference": res, "controle": res} for n in M.VARIANTES}
    mesures["b_passages_courts"]["reference"] = {**res, "Q13": {**res["Q13"], "trouve": False}}
    texte = M.rapport(mesures)
    assert "Mesure optimiste" in texte and "- b_passages_courts : Q13" in texte
    assert M.charger(RACINE / "docs" / "rag" / "questions_controle_v2.csv")[0]["id"] == "C01"
