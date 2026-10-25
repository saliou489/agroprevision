"""Jeux de modélisation (B3) : une ligne par campagne, sans perte, sans imputation."""

import sys
from pathlib import Path

import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, construire_jeu  # noqa: E402


@pytest.fixture(scope="module")
def donnees():
    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    return parcelles, ndvi, charger_liste_blanche()


@pytest.mark.parametrize("date", ["d7", "retro_complet"])
def test_une_ligne_par_campagne_sans_perte(donnees, date):
    parcelles, ndvi, config = donnees
    jeu = construire_jeu(parcelles, ndvi, date, config)
    assert len(jeu) == 1500 and not jeu.duplicated(["parcelle_id", "annee"]).any()
    assert set(jeu["id_obs"]) == set(parcelles["id_obs"])


def test_jointure_one_to_one_refuse_une_campagne_en_double(donnees):
    """Une campagne présente deux fois dupliquerait des lignes : validate="one_to_one" l'interdit."""
    parcelles, ndvi, config = donnees
    double = pd.concat([parcelles, parcelles.iloc[:1]], ignore_index=True)
    with pytest.raises(pd.errors.MergeError):
        construire_jeu(double, ndvi, "d7", config)


def test_aucune_imputation(donnees):
    parcelles, ndvi, config = donnees
    jeu = construire_jeu(parcelles, ndvi, "d7", config).set_index("id_obs")
    p = parcelles.set_index("id_obs")
    for c in ("engrais_kg_ha", "variete", "rendement_t_ha"):
        assert jeu[c].isna().equals(p.loc[jeu.index, c].isna())


def test_exploitables_par_annee(donnees):
    parcelles, ndvi, config = donnees
    jeu = construire_jeu(parcelles, ndvi, "d7", config)
    assert jeu[jeu["rendement_exploitable"]].groupby("annee").size().to_dict() == {
        2022: 362, 2023: 378, 2024: 361, 2025: 367}


def test_jour_semis_est_le_jour_de_l_annee(donnees):
    parcelles, ndvi, config = donnees
    jeu = construire_jeu(parcelles, ndvi, "d7", config).set_index("id_obs")
    attendu = pd.to_datetime(parcelles.set_index("id_obs")["date_semis"]).dt.day_of_year
    assert jeu["jour_semis"].equals(attendu.loc[jeu.index])
