"""US16 : tableau comparatif, erreur relative (MET-02), gain sur la référence, agrégats de production.

Toutes les fonctions sont pures : elles ne lisent que des prédictions HORS PLI déjà produites
(une ligne par observation de test, colonnes y, prediction et éventuellement q10, q90). Aucune
ne ré-entraîne de modèle : le rééchantillonnage ne porte que sur les lignes de test, il ne peut
donc pas faire fuir d'information du test vers l'apprentissage.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from agroprevision.models.evaluation import mae, metriques_quantiles, r2, rmse


def erreur_relative(y: np.ndarray, p: np.ndarray) -> dict:
    """MET-02 : RMSE relatif (RMSE / rendement moyen observé) et MAPE, en %.

    Le RMSE relatif sert à comparer des cultures d'échelles différentes ; le MAPE est donné en
    plus, mais il gonfle quand le rendement observé est faible (division par y). Il est calculé
    sur les seuls rendements observés > 0 (un rendement nul existe, D-22) ; les lignes exclues
    sont comptées dans mape_n_exclues.
    """
    y, p = np.asarray(y, dtype=float), np.asarray(p, dtype=float)
    positif = y > 0
    if not positif.any():
        raise ValueError("MAPE indéfini : aucun rendement observé positif")
    return {"rmse_relatif_pct": 100 * rmse(y, p) / float(y.mean()),
            "mape_pct": 100 * float(np.mean(np.abs(y[positif] - p[positif]) / y[positif])),
            "mape_n_exclues": int((~positif).sum())}


def metriques(predictions: pd.DataFrame) -> dict:
    """Métriques d'un ensemble de prédictions hors pli regroupées (quantiles si q10/q90 présents)."""
    y, p = predictions["y"].to_numpy(), predictions["prediction"].to_numpy()
    m = {"n_test": len(predictions), "rmse": rmse(y, p), "mae": mae(y, p), "r2": r2(y, p)} | erreur_relative(y, p)
    if {"q10", "q90"} <= set(predictions.columns) and predictions["q10"].notna().all():
        m |= metriques_quantiles(y, predictions[["q10", "prediction", "q90"]].to_numpy())
    return m


def gain_relatif_bootstrap(modele: pd.DataFrame, reference: pd.DataFrame, grappes: pd.Series,
                           n_tirages: int = 2000, graine: int = 42) -> dict:
    """Gain relatif en RMSE sur la référence, 1 − RMSE_modèle / RMSE_référence, et intervalle à 95 %.

    Les deux tables (index id_obs, colonnes y et prediction) portent sur les MÊMES lignes de test.
    Le rééchantillonnage est apparié et par grappes (parcelle ou département, `grappes` indexé par
    id_obs) : on tire des grappes avec remise, et une grappe emporte toutes ses lignes, ce qui
    respecte la dépendance entre les campagnes d'une même parcelle ou d'une même zone.
    Limite : il ne mesure que la variabilité due aux lignes de test, pas celle du ré-entraînement.
    """
    if not modele.index.sort_values().equals(reference.index.sort_values()):
        raise ValueError("le modèle et la référence doivent porter sur les mêmes lignes de test")
    d = pd.DataFrame({"g": grappes.loc[modele.index].to_numpy(),
                      "em": (modele["y"] - modele["prediction"]).to_numpy() ** 2,
                      "er": (reference.loc[modele.index, "y"] - reference.loc[modele.index, "prediction"]).to_numpy() ** 2})
    par_grappe = d.groupby("g").agg(em=("em", "sum"), er=("er", "sum"), n=("em", "size"))
    em, er, n = (par_grappe[c].to_numpy() for c in ("em", "er", "n"))
    gain = 1 - np.sqrt(em.sum() / n.sum()) / np.sqrt(er.sum() / n.sum())
    tirages = np.random.default_rng(graine).integers(0, len(n), size=(n_tirages, len(n)))
    gains = 1 - np.sqrt(em[tirages].sum(1) / n[tirages].sum(1)) / np.sqrt(er[tirages].sum(1) / n[tirages].sum(1))
    bas, haut = np.percentile(gains, [2.5, 97.5])
    return {"gain_pct": 100 * float(gain), "ic95_bas_pct": 100 * float(bas), "ic95_haut_pct": 100 * float(haut),
            "n_grappes": len(n), "n_tirages": n_tirages}


def moyenne_des_quantiles(predictions: pd.DataFrame) -> pd.Series:
    """Approximation grossière de la moyenne conditionnelle : (q10 + q50 + q90) / 3.

    Elle tient compte de l'asymétrie de la distribution prévue (q90 − q50 différent de q50 − q10),
    ce que la médiane ignore. Ce n'est qu'une approximation à trois points, sans garantie.
    """
    return (predictions["q10"] + predictions["prediction"] + predictions["q90"]) / 3
