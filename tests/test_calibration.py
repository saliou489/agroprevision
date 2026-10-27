"""US17 : calibration conforme (CQR) — Q à la main, couverture exacte, 2025, non-fuite, bornage."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.models.calibration import (  # noqa: E402
    calibrer,
    correction_cqr,
    intervalle_calibre,
    scores_cqr,
)
from agroprevision.models.evaluation import evaluer  # noqa: E402

LGBM = ({"num_leaves": 4, "min_child_samples": 20, "learning_rate": 0.1, "n_estimators": 30},)


@pytest.fixture(scope="module")
def donnees():
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")
    return jeu, manifeste, variables(charger_liste_blanche(), "d7", "tout")


def test_scores_et_q_a_la_main():
    assert scores_cqr([1.0, 3.0, 2.0], [1.5, 1.0, 1.0], [2.0, 2.0, 3.0]).tolist() == [0.5, 1.0, -1.0]
    # n = 5 : rang ⌈6 × 0,8⌉ = ⌈4,8⌉ = 5 -> la plus grande
    assert correction_cqr([0.2, -0.3, 0.5, 0.0, -0.1]) == pytest.approx(0.5)
    # n = 9 : rang ⌈10 × 0,8⌉ = 8 -> 8e plus petite
    assert correction_cqr(np.arange(1.0, 10.0)) == pytest.approx(8.0)
    # n = 3 : rang ⌈3,2⌉ = 4 > 3 -> intervalle non borné
    assert correction_cqr([0.1, 0.2, 0.3]) == float("inf")
    with pytest.raises(ValueError):
        correction_cqr([])


def test_couverture_exacte_sur_un_jeu_synthetique():
    """q10 = q90 = 0 ; calibration y = 1..9 donne Q = 8 ; sur y = 1..10, 8 valeurs sur 10 sont couvertes."""
    Q = correction_cqr(scores_cqr(np.arange(1.0, 10.0), np.zeros(9), np.zeros(9)))
    bas, haut = intervalle_calibre(np.zeros(10), np.zeros(10), Q)
    y = np.arange(1.0, 11.0)
    assert np.mean((y >= bas) & (y <= haut)) == pytest.approx(0.8)


def test_bornage_a_zero_et_non_croisement():
    bas, haut = intervalle_calibre(np.array([0.1, 1.0]), np.array([0.5, 1.2]), 0.3)
    assert bas.tolist() == pytest.approx([0.0, 0.7]) and haut.tolist() == pytest.approx([0.8, 1.5])
    bas, haut = intervalle_calibre(np.array([1.0]), np.array([1.2]), -0.5)     # 1,5 > 0,7 : croisement
    assert bas[0] == pytest.approx(1.1) and haut[0] == pytest.approx(1.1)


def test_validations_internes_qui_se_recouvrent_refusees(donnees):
    jeu, _, v = donnees
    a, b = jeu.index[:50], jeu.index[40:80]
    with pytest.raises(ValueError):
        calibrer(jeu, v, "rendement_t_ha", [(a, b), (a, b)], lambda: None)
    with pytest.raises(ValueError):
        calibrer(jeu, v, "rendement_t_ha", [], lambda: None)


def test_calibration_refuse_2025_et_les_modeles_sans_quantiles(donnees):
    jeu, manifeste, v = donnees
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "T", "lightgbm_quantile", v, grille_lgbm=LGBM, calibration=True)
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "D", "ridge", v, calibration=True)


def test_calibration_sans_acces_au_test(donnees):
    """Sous D : Q et l'ensemble de calibration sont inchangés si l'on brouille les rendements de 2023 (le test)."""
    jeu, manifeste, v = donnees
    r = evaluer(jeu, manifeste, "D", "lightgbm_quantile", v, grille_lgbm=LGBM, calibration=True)
    brouille = jeu.copy()
    test = brouille["annee"] == 2023
    brouille.loc[test, "rendement_t_ha"] = np.random.default_rng(0).uniform(0, 5, test.sum())
    r2 = evaluer(brouille, manifeste, "D", "lightgbm_quantile", v, grille_lgbm=LGBM, calibration=True)
    assert r.par_pli.loc[0, "Q"] == r2.par_pli.loc[0, "Q"]
    assert r.par_pli.loc[0, "n_calibration"] == r2.par_pli.loc[0, "n_calibration"] > 0
    p = r.predictions
    assert (p["q10_cal"] >= 0).all() and (p["q10_cal"] <= p["q90_cal"]).all()
    assert 0 <= r.par_pli.loc[0, "couverture_80_cal"] <= 1
