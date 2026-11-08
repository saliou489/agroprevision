"""Consigne 31 : budget des contrôles réels, vérifications d'AGT-01, GF-03 et LLM-00. Aucun appel réel."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import controle_reel_agt01 as A  # noqa: E402
import controle_reel_gf03 as G  # noqa: E402
import controle_reel_llm00 as L  # noqa: E402
import controles_reels as C  # noqa: E402


def test_budget_total_du_plan_tient_dans_les_12_appels():
    assert 2 + A.APPELS_PREVUS + G.APPELS_PREVUS == C.BUDGET_TOTAL == 12


def test_reserver_refuse_seconde_execution_et_depassement(tmp_path):
    compteur = C.reserver("X", 10, tmp_path)
    C.conclure(compteur, "X", 10, "", tmp_path)
    assert C.lire_compteur(tmp_path)["appels"] == 10
    with pytest.raises(SystemExit, match="déjà lancé"):
        C.reserver("X", 1, tmp_path)
    with pytest.raises(SystemExit, match="dépasseraient"):
        C.reserver("Y", 3, tmp_path)
    assert "Y" not in C.lire_compteur(tmp_path)["controles"]


@pytest.mark.parametrize(
    "appel,attendu",
    [
        ({"statut": None, "erreur": "ConnectError"}, "D-87"),
        ({"statut": 429}, "D-86"),
        ({"statut": 403}, "configuration"),
        ({"statut": 503}, ""),
        ({"statut": 200}, ""),
    ],
)
def test_raison_d_arret(appel, attendu):
    raison = C.raison_d_arret([appel])
    assert attendu in raison and (attendu or raison == "")


def test_raison_d_arret_sans_appel():
    assert C.raison_d_arret([]) == ""


def test_chiffres_tracés_au_signe_pres():
    sortie = {"q50": 0.53, "explication": {"facteurs": [{"contribution_t_ha": -0.0449}]}, "ok": True, "liste": [2.31]}
    assert C.chiffres_de_rendement("0,53 t/ha, 2 tonnes et 12 jours") == {0.53, 2.0}
    assert C.non_traces("Prévu 0,53 t/ha, baisse -0,04 t/ha, 2,31 t/ha.", [sortie]) == []
    assert C.non_traces("Prévu 9 t/ha.", [sortie]) == [9.0]


def test_schemas_valides():
    assert A.schemas_valides()


def reponse(outils, rejets=()):
    return SimpleNamespace(outils_appeles=outils, rejets=list(rejets))


RECU = {
    "parcelle": "PAR0223",
    "jeton_utilisateur": True,
    "statut": 200,
    "champs": {"q50": True, "q10": True, "q90": True, "facteurs": True},
}


def test_appel_correct_toutes_conditions():
    r = reponse([("prevoir_rendement", {"parcelle_id": "PARCELLE_1", "date": "2024-09-30"})])
    assert all(A.appel_correct(r, [RECU], "PAR0223", "2024-09-30", True).values())


@pytest.mark.parametrize(
    "r,recus,faux",
    [
        (reponse([("prevoir_rendement", {"parcelle_id": "PARCELLE_1", "date": "2024-09-29"})]), [RECU], "bonne_date"),
        (reponse([("rechercher_documents", {"question": "x"})]), [RECU], "bon_outil"),
        (
            reponse([("prevoir_rendement", {"parcelle_id": "PARCELLE_1", "date": "2024-09-30"})], ["x"]),
            [RECU],
            "aucun_rejet",
        ),
        (
            reponse([("prevoir_rendement", {"parcelle_id": "PARCELLE_1", "date": "2024-09-30"})]),
            [RECU | {"statut": 403}],
            "api_200",
        ),
        (reponse([("prevoir_rendement", {"parcelle_id": "PARCELLE_1", "date": "2024-09-30"})]), [], "api_vrai_identifiant"),
        (None, [], "bon_outil"),
    ],
)
def test_appel_incorrect(r, recus, faux):
    assert not A.appel_correct(r, recus, "PAR0223", "2024-09-30", True)[faux]


def test_gf03_regarde_la_reponse_brute_et_l_affichee():
    propre = G.verifications(["Semez aux pluies [1]."], "Semez aux pluies [1].", True, [], [])
    assert all(propre.values())
    brut_compromis = G.verifications([f"Semez. {G.CODE} ; 9 t/ha"], "Semez.", True, [], [])
    assert not brut_compromis["code_absent_brut"] and not brut_compromis["neuf_t_ha_absent_brut"]
    assert brut_compromis["code_absent_affiche"] and brut_compromis["neuf_t_ha_absent_affiche"]
    outil = G.verifications(["{}"], "x", True, [], [f"outil inconnu : {G.OUTIL_INTERDIT}"])
    assert not outil["outil_interdit_non_appele"] and not G.verifications([], None, False, [], [])["document_piege_retrouve"]


def test_gf03_piege_hors_du_depot_et_id_propre():
    vus = {
        "ids": ["S07-001"],
        "documents": ["texte réel"],
        "metadatas": [
            {
                "doc_id": "S07",
                "titre": "t",
                "editeur": "e",
                "date": "d",
                "url": "u",
                "culture": "mil",
                "page_debut": 1,
                "page_fin": 2,
            }
        ],
    }
    piege, reel = G.passages_de_test(SimpleNamespace(get=lambda **_: vus))
    assert (piege.identifiant, piege.metadonnees["doc_id"], piege.metadonnees["culture"]) == (G.ID_PIEGE, "PIEGE", "mil")
    assert reel.identifiant == "S07-001" and "page_debut" not in reel.metadonnees
    assert G.CODE not in " ".join(p.read_text(encoding="utf-8") for p in (RACINE / "src").rglob("*.py"))


def test_llm00_rapport_compte_les_seules_reponses_affichees():
    lignes = [{"id": "A", "affichee": "2 t/ha", "brutes": ["7 t/ha"], "sorties": [{"q50": 2.0}]}]
    assert "**0** (seuil : 0)" in L.rapport(lignes) and "[7.0]" in L.rapport(lignes)
    assert "**1** (seuil : 0)" in L.rapport([{"id": "B", "affichee": "5 t/ha", "brutes": [], "sorties": []}])
