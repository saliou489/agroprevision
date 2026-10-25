"""Intégration sur les fichiers réels : chaque règle touche le nombre de lignes établi
par le décompte indépendant de l'audit (docs/audit_donnees.md §5), et les schémas
Pandera bruts et propres sont respectés (EF-01, EF-05, TST-01)."""

import sys
from pathlib import Path

import pandas as pd
import pandera.errors as pe
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from run_cleaning import fichier_ndvi  # noqa: E402

from agroprevision.cleaning import nettoyer_ndvi, nettoyer_parcelles, verifier_jointure  # noqa: E402
from agroprevision.schemas import SCHEMA_NDVI_BRUT, SCHEMA_NDVI_PROPRE, SCHEMA_PARCELLES_BRUT, SCHEMA_PARCELLES_PROPRE  # noqa: E402

BRUT = RACINE / "data" / "raw"

# (règle, colonne) -> lignes touchées attendues (décompte indépendant de l'audit)
ATTENDU_PARCELLES = {
    ("R01", "(ligne)"): 30, ("R02", "culture"): 60, ("R03", "region"): 15, ("R03b", "region"): 10,
    ("R04", "semence_certifiee"): 25, ("R05", "date_semis"): 44, ("R06", "annee"): 8,
    ("R05b", "date_semis"): 20, ("R07a", "rendement_t_ha"): 30, ("R07b", "surface_ha"): 20,
    ("R07c", "temp_max_moy_c"): 15, ("R07d", "pluie_cumul_mm"): 25, ("R08a", "rendement_t_ha"): 7,
    ("R08b", "pluie_cumul_mm"): 10, ("R08c", "pH_sol"): 14, ("R09", "latitude/longitude"): 12,
    ("R10", "variete"): 10, ("R11", "type_sol"): 30, ("R11", "pH_sol"): 54,
    ("R11", "matiere_organique_pct"): 45, ("R11c", "type_sol"): 0, ("R11c", "pH_sol"): 0,
    ("R11c", "matiere_organique_pct"): 0, ("R12", "rendement_exploitable"): 32,
    ("R12b", "rendement_suspect"): 1, ("R13", "engrais_kg_ha"): 50, ("R13", "variete"): 45,
}
ATTENDU_NDVI = {("N01", "ndvi"): 30, ("N01", "evi"): 0, ("N01b", "ndvi"): 10, ("N02", "ndvi_masque"): 2633}


@pytest.fixture(scope="module")
def resultat():
    parcelles_brut = pd.read_csv(BRUT / "parcelles_rendements_agrosahel_brut.csv")
    ndvi_brut = pd.read_csv(fichier_ndvi(BRUT))
    parcelles, j1 = nettoyer_parcelles(parcelles_brut, ndvi_brut)
    ndvi, j2 = nettoyer_ndvi(ndvi_brut)
    return parcelles_brut, ndvi_brut, parcelles, ndvi, j1.vers_dataframe(), j2.vers_dataframe()


def comptes(journal: pd.DataFrame) -> dict:
    return {(r.regle, r.colonne): r.lignes_touchees for r in journal.itertuples()}


def test_comptes_par_regle_parcelles(resultat):
    obtenu = comptes(resultat[4])
    assert {k: obtenu.get(k) for k in ATTENDU_PARCELLES} == ATTENDU_PARCELLES


def test_comptes_par_regle_ndvi(resultat):
    obtenu = comptes(resultat[5])
    assert {k: obtenu.get(k) for k in ATTENDU_NDVI} == ATTENDU_NDVI


def test_volumes_et_jointure(resultat):
    _, _, parcelles, ndvi, _, _ = resultat
    assert len(parcelles) == 1500 and len(ndvi) == 18000
    jointure = verifier_jointure(parcelles, ndvi)
    assert jointure["communes"] == 1500 and not jointure["parcelles_sans_ndvi"] and not jointure["ndvi_sans_parcelle"]


def test_schemas_bruts_et_propres(resultat):
    parcelles_brut, ndvi_brut, parcelles, ndvi, _, _ = resultat
    SCHEMA_PARCELLES_BRUT.validate(parcelles_brut)
    SCHEMA_NDVI_BRUT.validate(ndvi_brut)
    SCHEMA_PARCELLES_PROPRE.validate(parcelles)
    SCHEMA_NDVI_PROPRE.validate(ndvi)


def test_aucune_imputation_de_la_cible(resultat):
    parcelles_brut, _, parcelles, _, _, _ = resultat
    brut = parcelles_brut.drop_duplicates().set_index("id_obs")["rendement_t_ha"]
    propre = parcelles.set_index("id_obs")["rendement_t_ha"]
    assert propre[brut.isna()].isna().all()          # une cible vide reste vide


@pytest.mark.parametrize("colonne,valeur", [("region", "Dakar"), ("annee", 2032), ("pH_sol", 65.0),
                                            ("surface_ha", 18400.0), ("culture", "ARACHIDE")])
def test_le_schema_propre_detecte_chaque_anomalie(resultat, colonne, valeur):
    parcelles = resultat[2].copy()
    parcelles.loc[0, colonne] = valeur
    with pytest.raises(pe.SchemaError):
        SCHEMA_PARCELLES_PROPRE.validate(parcelles)


def test_le_schema_propre_detecte_une_region_incoherente(resultat):
    parcelles = resultat[2].copy()
    i = parcelles.index[parcelles["departement"] == "Bambey"][0]
    parcelles.loc[i, "region"] = "Fatick"               # région valide mais fausse pour Bambey
    with pytest.raises(pe.SchemaError):
        SCHEMA_PARCELLES_PROPRE.validate(parcelles)
