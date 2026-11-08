"""Application mécanique de docs/protocoles/preenregistrement_choix_modele.md (SHA fdefa309…fa77).

1. Éligibilité : évalué sur S, D et ST, intervalle calibré disponible, couverture calibrée sur S >= 0,75.
2. Rang moyen du RMSE hors pli regroupé (4 décimales, ex aequo au rang moyen) sur S, D, ST, entre éligibles.
3. Égalité de rang moyen : le plus simple (Ridge < LightGBM < GRU).
4. Aucun éligible : meilleur rang moyen parmi ceux qui ont un intervalle calibré, non-conformité déclarée.
Aucune valeur de T (2025) n'entre ici : la fonction refuse le protocole T.
"""

from __future__ import annotations

import math

import pandas as pd

PROTOCOLES_CHOIX = ("S", "D", "ST")
SEUIL_COUVERTURE_S = 0.75
SIMPLICITE = ("ridge", "lightgbm_quantile", "gru")


def rangs_moyens(rmse: dict[str, dict[str, float]], modeles: list[str]) -> pd.Series:
    """Rang moyen (1 = meilleur) des modèles sur S, D et ST ; RMSE arrondis à 4 décimales."""
    table = pd.DataFrame({m: {p: round(rmse[m][p], 4) for p in PROTOCOLES_CHOIX} for m in modeles})
    return table.rank(axis=1, method="average").mean(axis=0)


def choisir_modele(rmse: dict[str, dict[str, float]], couverture_s: dict[str, float]) -> dict:
    """rmse[modèle][protocole] ; couverture_s[modèle] = couverture calibrée sur S (absent si aucun intervalle)."""
    if any("T" in v for v in rmse.values()):
        raise ValueError("le protocole T (2025) ne participe pas au choix")
    evalues = [m for m in SIMPLICITE if m in rmse and all(
        p in rmse[m] and not math.isnan(rmse[m][p]) for p in PROTOCOLES_CHOIX)]
    avec_intervalle = [m for m in evalues if m in couverture_s]
    eligibles = [m for m in avec_intervalle if couverture_s[m] >= SEUIL_COUVERTURE_S]
    pool, conforme = (eligibles, True) if eligibles else (avec_intervalle, False)
    if not pool:
        raise ValueError("aucun candidat avec un intervalle calibré évalué sur S, D et ST")
    rangs = rangs_moyens(rmse, pool)
    meilleur = rangs.min()
    retenu = next(m for m in SIMPLICITE if m in pool and math.isclose(rangs[m], meilleur))
    return {"retenu": retenu, "eligibles": eligibles, "couverture_conforme": conforme,
            "rangs_moyens": rangs.to_dict(), "rangs_information_tous": rangs_moyens(rmse, evalues).to_dict()}
