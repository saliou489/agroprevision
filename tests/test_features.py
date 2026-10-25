"""Variables NDVI (B1, D-01) : valeurs sur des séries construites à la main, et causalité à d7."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.cleaning import ajouter_series_reconstruites  # noqa: E402
from agroprevision.features import (  # noqa: E402
    VARIABLES_NDVI_D7,
    VARIABLES_NDVI_RETRO,
    correlations_avec_rendement,
    maximum_lisse,
    pente,
    variables_ndvi_d7,
    variables_ndvi_retro,
)


def serie(ndvi, nuages=None, parcelle="PAR1", annee=2023) -> pd.DataFrame:
    """Petite série NDVI synthétique (données de test, pas des observations)."""
    n = len(ndvi)
    return pd.DataFrame({"parcelle_id": parcelle, "annee": annee, "decade": range(1, n + 1),
                         "ndvi": ndvi, "couverture_nuageuse_pct": nuages if nuages is not None else [10] * n})


def test_valeurs_sur_une_droite():
    # NDVI linéaire 0,1 ... 0,7 : le lissage Savitzky-Golay (ordre 2) la reproduit exactement
    v = variables_ndvi_d7(serie([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7] + [0.6] * 5,
                                nuages=[0, 60, 10, 80, 0, 0, 20] + [99] * 5)).iloc[0]
    assert v["ndvi_max_d7"] == pytest.approx(0.7) and v["decade_max_d7"] == 7
    assert v["ndvi_aire_d7"] == pytest.approx((0.1 + 0.7) / 2 * 6)      # trapèzes : 2,4
    assert v["ndvi_pente_d1_d7"] == pytest.approx(0.1)
    assert v["ndvi_pente_d5_d7"] == pytest.approx(0.1)
    assert v["ndvi_d7"] == pytest.approx(0.7)
    assert v["nb_decades_nuageuses_d1_7"] == 2                          # 60 et 80 (>= 55 %)
    assert v["couverture_nuageuse_moy_d1_7"] == pytest.approx(170 / 7)  # les décades 8-12 (99 %) ignorées


def test_maximum_lisse_et_sa_decade_la_plus_precoce():
    """En cas d'égalité sur la courbe lissée, la décade la plus précoce est retenue."""
    assert maximum_lisse(np.array([1.0, 2.0, 3.0, 4.0]), np.array([0.1, 0.5, 0.5, 0.3])) == (0.5, 2.0)
    assert all(np.isnan(maximum_lisse(np.array([1.0, 2.0]), np.array([np.nan, np.nan]))))


def test_maximum_lisse_trou_en_d7_pas_ramene_a_une_decade_anterieure():
    """Consigne 03 : végétation qui croît jusqu'à un trou nuageux en d7.

    Le maximum des seules valeurs observées serait en d6 (0,6) ; la courbe lissée de la série
    tronquée à d7 garde la tendance croissante : son maximum reste en d7 (≈ 0,611).
    """
    v = variables_ndvi_d7(serie([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, np.nan] + [0.9] * 5)).iloc[0]
    assert v["decade_max_d7"] == 7
    assert v["ndvi_max_d7"] == pytest.approx(v["ndvi_d7"]) and v["ndvi_max_d7"] > 0.6


def test_pente():
    assert pente(np.array([5.0, 6.0, 7.0]), np.array([0.2, 0.4, 0.6])) == pytest.approx(0.2)
    assert np.isnan(pente(np.array([1.0]), np.array([0.3])))


def test_cumuls_d7_causaux():
    """Un NDVI manquant en d6 est comblé avec d5 et d7 seulement, jamais avec d8."""
    base = [0.1, 0.2, 0.3, 0.4, 0.5, np.nan, 0.7]
    a = serie(base + [0.9, 0.8, 0.6, 0.4, 0.2])
    b = serie(base + [0.1, 0.1, 0.1, 0.1, 0.1])                       # futur très différent
    interp = ajouter_series_reconstruites(a, jusqu_a_decade=7)
    assert interp.loc[interp["decade"] == 6, "ndvi_interp"].iloc[0] == pytest.approx(0.6)
    pd.testing.assert_frame_equal(variables_ndvi_d7(a), variables_ndvi_d7(b))


def test_retrospectif_voit_le_futur_et_porte_le_suffixe():
    a = serie([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.9, 0.8, 0.6, 0.4, 0.2])
    r = variables_ndvi_retro(a)
    assert all(c.endswith("_retro") for c in r.columns if c not in ("parcelle_id", "annee"))
    assert list(r.columns[2:]) == VARIABLES_NDVI_RETRO
    # maximum de la courbe LISSÉE sur 12 décades : en d8, un peu sous la valeur observée 0,9
    assert r["decade_max_retro"].iloc[0] == 8 and 0.8 < r["ndvi_max_retro"].iloc[0] <= 0.9
    assert list(variables_ndvi_d7(a).columns[2:]) == VARIABLES_NDVI_D7


def test_correlations_par_culture_et_centrees():
    """Relation monotone dans chaque culture : Spearman = 1 par culture et une fois centré."""
    jeu = pd.DataFrame({
        "culture": ["Maïs"] * 4 + ["Niébé"] * 4,
        "x": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
        "rendement_t_ha": [1.0, 2.0, 3.0, 4.0, 0.1, 0.2, 0.3, 0.4],   # niveaux très différents par culture
        "rendement_exploitable": [True] * 7 + [False],                # la dernière ligne est exclue
    })
    c = correlations_avec_rendement(jeu, ["x"]).set_index("culture")
    assert c.loc["Maïs", "spearman"] == pytest.approx(1.0) and c.loc["Niébé", "n"] == 3
    assert c.loc["toutes (centrées par culture)", "spearman"] > 0.8
