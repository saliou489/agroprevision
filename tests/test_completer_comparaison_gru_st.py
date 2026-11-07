"""Consigne 29 : ligne GRU × ST du tableau US16, complétée depuis les prédictions US17 (sans ré-entraîner)."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import completer_comparaison_gru_st as C  # noqa: E402

RESULTATS = RACINE / "docs" / "resultats"
COLONNES = list(pd.read_csv(RESULTATS / "US16_comparaison.csv", nrows=0).columns)


def predictions(protocole, n=40, graine=0, decalage=0.0):
    rng = np.random.default_rng(graine)
    y = rng.uniform(0.5, 2.0, n)
    p = y + rng.normal(0, 0.2, n) + decalage
    return pd.DataFrame({"id_obs": [f"OBS{i:05d}" for i in range(n)], "pli": np.arange(n) % 2 + 1,
                         "culture": np.where(np.arange(n) % 2, "Mil", "Maïs"), "y": y, "prediction": p,
                         "q10": p - 0.3, "q90": p + 0.3, "modele": "gru", "protocole": protocole})


def table_us16(pred_s):
    s = C.lignes_gru(pred_s, pd.DataFrame({"modele": ["gru"], "protocole": ["S"], "rmse": [0.2]}), "S", "US15 (réutilisé)")
    absent = "non évalué (décision de Saliou : GRU sur S et D seulement)"
    t = pd.concat([pd.DataFrame([{"modele": "gru", "protocole": "R", "culture": "toutes", "statut": absent}]),
                   s.round(4),
                   pd.DataFrame([{"modele": "gru", "protocole": "ST", "culture": "toutes", "statut": absent},
                                 {"modele": "gru", "protocole": "T", "culture": "toutes", "statut": "scellé"}])],
                  ignore_index=True)
    return t.reindex(columns=COLONNES)


def par_pli():
    return pd.DataFrame({"modele": "gru", "protocole": ["S", "S", "ST", "ST"], "rmse": [0.2, 0.3, 0.30, 0.40]})


def test_completer_remplace_st_garde_l_ordre_et_motive_r():
    s, st = predictions("S"), predictions("ST", graine=1)
    nouveau = C.completer(table_us16(s), pd.concat([s, st]), par_pli())
    assert list(nouveau.columns) == COLONNES
    assert list(zip(nouveau["protocole"], nouveau["culture"])) == [
        ("R", "toutes"), ("S", "toutes"), ("S", "Maïs"), ("S", "Mil"),
        ("ST", "toutes"), ("ST", "Maïs"), ("ST", "Mil"), ("T", "toutes")]
    ligne = nouveau[(nouveau["protocole"] == "ST") & (nouveau["culture"] == "toutes")].iloc[0]
    assert ligne["statut"] == "évalué" and ligne["source"] == C.SOURCE_ST and ligne["n_test"] == 40
    assert ligne["rmse"] == pytest.approx(float(np.sqrt(np.mean((st["y"] - st["prediction"]) ** 2))))
    assert ligne["rmse_moy_plis"] == pytest.approx(0.35) and ligne["rmse_et_plis"] == pytest.approx(0.05)
    assert nouveau.loc[nouveau["protocole"] == "R", "statut"].iloc[0] == C.STATUT_R


def test_completer_refuse_si_les_predictions_s_ne_retrouvent_pas_us16():
    s = predictions("S")
    autre_s = predictions("S", decalage=0.1)
    with pytest.raises(ValueError, match="ne retrouvent pas US16"):
        C.completer(table_us16(s), pd.concat([autre_s, predictions("ST", graine=1)]), par_pli())


def test_completer_refuse_2025_et_st_absent():
    s = predictions("S")
    with pytest.raises(ValueError, match="2025"):
        C.completer(table_us16(s), pd.concat([s, predictions("ST")]).assign(annee=2025), par_pli())
    with pytest.raises(ValueError, match="aucune prédiction du GRU sur ST"):
        C.completer(table_us16(s), s, par_pli())


def test_fichier_reel_gru_st_egal_a_us17_et_seul_gru_r_reste_non_evalue():
    table = pd.read_csv(RESULTATS / "US16_comparaison.csv")
    choix = json.loads((RESULTATS / "US17_choix_modele.json").read_text(encoding="utf-8"))
    ligne = table.query("modele == 'gru' and protocole == 'ST' and culture == 'toutes'").iloc[0]
    assert ligne["statut"] == "évalué" and ligne["rmse"] == pytest.approx(choix["rmse"]["gru"]["ST"], abs=5e-5)
    assert "US17_predictions_calibrees.csv" in ligne["source"]
    restantes = table[table["statut"].str.startswith("non évalué") & (table["protocole"] != "T")]
    assert list(zip(restantes["modele"], restantes["protocole"])) == [("gru", "R")]
    # consigne 35 (décision de Saliou) : sur T, Ridge et LightGBM sont « non évalué sur T »
    sur_t = table[table["statut"].str.startswith("non évalué") & (table["protocole"] == "T")]
    attendu = {("ridge", "non évalué sur T"), ("lightgbm_quantile", "non évalué sur T")}
    assert set(zip(sur_t["modele"], sur_t["statut"])) == attendu
    # recalcul indépendant depuis le fichier d'origine
    us17 = pd.read_csv(RESULTATS / "US17_predictions_calibrees.csv").query("modele == 'gru' and protocole == 'ST'")
    assert ligne["n_test"] == len(us17) == 361
    assert ligne["rmse"] == pytest.approx(float(np.sqrt(np.mean((us17["y"] - us17["prediction"]) ** 2))), abs=5e-5)
