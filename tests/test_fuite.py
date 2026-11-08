"""Tests de fuite d'information (décision D-01) sur les vraies données nettoyées.

Une prévision à la décade 7 ne doit dépendre d'AUCUNE information postérieure à d7 :
ni des décades NDVI 8 à 12, ni des totaux climatiques de toute la saison.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from run_dataset import SORTIES  # noqa: E402

from agroprevision.dataset import (  # noqa: E402
    CIBLE,
    CLES,
    CLIMAT_SAISON,
    DOCUMENTAIRE,
    charger_liste_blanche,
    construire_jeu,
    variables,
)

SAISON = ["pluie_cumul_mm", "nb_jours_pluie", "pause_pluvio_max_j", "temp_max_moy_c"]
JAMAIS = ["departement", "region", "cooperative", "id_obs", "parcelle_id", "annee"]


@pytest.fixture(scope="module")
def donnees():
    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    config = charger_liste_blanche()
    return parcelles, ndvi, config, construire_jeu(parcelles, ndvi, "d7", config)


def test_aucune_variable_de_saison_a_d7(donnees):
    _, _, config, jeu = donnees
    assert CLIMAT_SAISON not in config["dates"]["d7"]
    assert not set(SAISON) & set(jeu.columns)
    assert not [c for c in jeu.columns if c.endswith("_retro")]


def test_invariance_au_futur(donnees):
    """Changer les décades 8-12 ET les 4 variables de saison ne change pas le jeu d7."""
    parcelles, ndvi, config, jeu = donnees
    rng = np.random.default_rng(42)
    futur = ndvi["decade"] > 7
    ndvi2 = ndvi.copy()
    ndvi2.loc[futur, "ndvi"] = rng.uniform(-0.2, 1.0, futur.sum())
    ndvi2.loc[futur, "couverture_nuageuse_pct"] = rng.integers(0, 100, futur.sum())
    parcelles2 = parcelles.copy()
    for c in SAISON:
        parcelles2[c] = rng.permutation(parcelles2[c].to_numpy())
    pd.testing.assert_frame_equal(construire_jeu(parcelles2, ndvi2, "d7", config), jeu)


@pytest.mark.parametrize("date", ["d7", "retro_complet"])
@pytest.mark.parametrize("configuration", ["ndvi_seul", "climat_pratiques", "tout"])
def test_departement_region_cooperative_jamais_variables(donnees, date, configuration):
    config = donnees[2]
    v = variables(config, date, configuration)
    assert not set(JAMAIS) & set(v)
    assert not [c for c in v if c.startswith("rendement_")]


def test_climat_seulement_en_retrospectif(donnees):
    config = donnees[2]
    assert not set(SAISON) & set(variables(config, "d7", "climat_pratiques"))
    assert set(SAISON) <= set(variables(config, "retro_complet", "climat_pratiques"))


def test_retrospectif_est_etiquete(donnees):
    parcelles, ndvi, config, _ = donnees
    retro = construire_jeu(parcelles, ndvi, "retro_complet", config)
    ndvi_retro = config["dates"]["retro_complet"]["ndvi"]
    assert ndvi_retro and all(c.endswith("_retro") for c in ndvi_retro)
    assert set(ndvi_retro) <= set(retro.columns)
    assert SORTIES["retro_complet"] == "jeu_retrospectif.csv"
    assert (RACINE / "data" / "features" / "jeu_retrospectif.csv").exists()


@pytest.mark.parametrize("probleme", ["interdite", "climat_d7"])
def test_liste_blanche_invalide_refusee(tmp_path, probleme):
    config = charger_liste_blanche()
    if probleme == "interdite":
        config["dates"]["d7"]["parcelle"].append("departement")
    else:
        config["dates"]["d7"][CLIMAT_SAISON] = SAISON
    chemin = tmp_path / "liste.yaml"
    chemin.write_text(yaml.safe_dump(config, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError):
        charger_liste_blanche(chemin)


def test_fichier_d7_identique_a_la_construction(donnees):
    """Le fichier versionné data/features/jeu_d7.csv correspond au code actuel."""
    jeu = donnees[3]
    lu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv")
    assert list(lu.columns) == list(jeu.columns)
    assert len(lu) == len(jeu) and lu[CLES + CIBLE[:1]].equals(jeu[CLES + CIBLE[:1]])


@pytest.mark.parametrize("configuration", ["ndvi_seul", "climat_pratiques", "tout"])
def test_ndvi_max_d7_hors_des_modeles(donnees, configuration):
    """Consigne 04 (a) : quasi-doublon de ndvi_d7, il n'entre dans aucune configuration à d7."""
    assert "ndvi_max_d7" not in variables(donnees[2], "d7", configuration)


def test_ndvi_max_d7_reste_dans_le_fichier(donnees):
    """Consigne 04 (b) : la colonne reste écrite dans jeu_d7.csv (traçabilité D-01)."""
    assert "ndvi_max_d7" in donnees[3].columns
    assert "ndvi_max_d7" in pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv", nrows=1).columns


def test_ndvi_d7_dans_tout_et_decade_max_d7_retiree_par_d45(donnees):
    """Consigne 04 (c), mise à jour par D-45 (US14) : ndvi_d7 reste dans « tout » ; decade_max_d7,
    retirée par le critère préenregistré, n'entre plus dans aucun modèle mais reste dans le fichier."""
    config = donnees[2]
    assert "ndvi_d7" in variables(config, "d7", "tout")
    for c in ("ndvi_seul", "climat_pratiques", "tout"):
        assert "decade_max_d7" not in variables(config, "d7", c)
    assert "decade_max_d7" in donnees[3].columns


def test_groupe_documentaire_interdit_dans_l_ablation(tmp_path):
    config = charger_liste_blanche()
    config["ablation"]["tout"].append(DOCUMENTAIRE)
    chemin = tmp_path / "liste.yaml"
    chemin.write_text(yaml.safe_dump(config, allow_unicode=True), encoding="utf-8")
    with pytest.raises(ValueError):
        charger_liste_blanche(chemin)
