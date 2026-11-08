"""Règle de choix préenregistrée : éligibilité, rang moyen, égalité, aucun éligible, refus de T."""

import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.models.choix import choisir_modele, rangs_moyens  # noqa: E402

RMSE = {"ridge": {"S": 0.26, "D": 0.27, "ST": 0.33},
        "lightgbm_quantile": {"S": 0.25, "D": 0.19, "ST": 0.37},
        "gru": {"S": 0.24, "D": 0.22, "ST": 0.36}}


def test_rang_moyen_entre_eligibles_seulement():
    r = choisir_modele(RMSE, {"lightgbm_quantile": 0.78, "gru": 0.80})
    # Ridge sans intervalle : exclu ; LightGBM 2,1,2 -> 1,67 ; GRU 1,2,1 -> 1,33
    assert r["retenu"] == "gru" and r["eligibles"] == ["lightgbm_quantile", "gru"] and r["couverture_conforme"]
    assert r["rangs_moyens"]["gru"] == pytest.approx(4 / 3)
    assert set(r["rangs_information_tous"]) == {"ridge", "lightgbm_quantile", "gru"}


def test_couverture_insuffisante_exclut():
    r = choisir_modele(RMSE, {"lightgbm_quantile": 0.78, "gru": 0.74})
    assert r["retenu"] == "lightgbm_quantile" and r["eligibles"] == ["lightgbm_quantile"]


def test_egalite_le_plus_simple_et_ex_aequo():
    egal = {"lightgbm_quantile": {"S": 0.25, "D": 0.20, "ST": 0.30},
            "gru": {"S": 0.24, "D": 0.21, "ST": 0.30}}
    assert choisir_modele(egal, {"lightgbm_quantile": 0.8, "gru": 0.8})["retenu"] == "lightgbm_quantile"
    assert rangs_moyens(egal, ["lightgbm_quantile", "gru"])["gru"] == pytest.approx(1.5)


def test_aucun_eligible_et_non_conformite_declaree():
    r = choisir_modele(RMSE, {"lightgbm_quantile": 0.70, "gru": 0.72})
    assert r["eligibles"] == [] and not r["couverture_conforme"] and r["retenu"] == "gru"


def test_gru_non_evalue_sur_st_non_candidat_et_refus_de_t():
    sans_st = {k: dict(v) for k, v in RMSE.items()}
    del sans_st["gru"]["ST"]
    assert choisir_modele(sans_st, {"lightgbm_quantile": 0.8, "gru": 0.9})["retenu"] == "lightgbm_quantile"
    with pytest.raises(ValueError):
        choisir_modele({"ridge": {"S": 1.0, "D": 1.0, "ST": 1.0, "T": 1.0}}, {})
    with pytest.raises(ValueError):
        choisir_modele(RMSE, {})
