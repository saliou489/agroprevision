"""LightGBM en régression quantile (US14, CdC §7.1 « ensemble d'arbres », EF-13).

Trois modèles, un par quantile : q10, q50 (la médiane, prévision centrale) et q90. [q10 ; q90]
forme l'intervalle à 80 % ; sa calibration (prédiction conforme) viendra en US17. La couverture
rapportée ici est donc BRUTE.

Préparation identique à Ridge (engrais par culture, catégories en one-hot), sans standardisation :
un arbre coupe sur des seuils, l'échelle des variables ne change rien.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from lightgbm import LGBMRegressor
from sklearn.pipeline import Pipeline

from agroprevision.models.preparation import ImputeurParCulture, borner_et_ordonner
from agroprevision.models.ridge import construire_preparation, preparer_X

QUANTILES = (0.1, 0.5, 0.9)
GRAINE = 42
# Environ 700 à 900 lignes d'apprentissage par pli : arbres peu profonds (4 à 16 feuilles) et
# au moins 10 à 40 observations par feuille, pour ne pas apprendre le bruit. Deux couples
# (taux, nombre d'arbres) d'effort comparable : rapide (0,1 ; 150) ou lent (0,03 ; 400).
# Soit 3 × 3 × 2 = 18 combinaisons, ce qui reste raisonnable sur CPU.
GRILLE_LGBM = tuple(
    {"num_leaves": nl, "min_child_samples": mcs, "learning_rate": lr, "n_estimators": ne}
    for nl in (4, 8, 16) for mcs in (10, 20, 40) for lr, ne in ((0.1, 150), (0.03, 400))
)


def pinball(y: np.ndarray, q: np.ndarray, alpha: float) -> float:
    """Perte pinball (quantile) moyenne : pénalise plus un dépassement du côté rare du quantile."""
    e = np.asarray(y, dtype=float) - np.asarray(q, dtype=float)
    return float(np.mean(np.maximum(alpha * e, (alpha - 1) * e)))


def couverture(y: np.ndarray, bas: np.ndarray, haut: np.ndarray) -> float:
    """Part des observations dans [bas ; haut] (cible 80 % pour [q10 ; q90])."""
    y = np.asarray(y, dtype=float)
    return float(np.mean((y >= np.asarray(bas)) & (y <= np.asarray(haut))))


def construire_lgbm(X: pd.DataFrame, alpha: float, params: dict) -> Pipeline:
    """Un modèle LightGBM pour un quantile ; graine fixe et calcul déterministe."""
    return Pipeline([
        ("engrais_par_culture", ImputeurParCulture()),
        ("preparation", construire_preparation(X, standardiser=False)),
        ("lgbm", LGBMRegressor(objective="quantile", alpha=alpha, random_state=GRAINE, deterministic=True,
                               force_row_wise=True, n_jobs=1, reg_lambda=1.0, verbose=-1, **params)),
    ])


class QuantilesLGBM:
    """Les trois modèles quantiles ; predict renvoie un tableau (n, 3) borné à 0 et trié."""

    def __init__(self, params: dict, quantiles: Sequence[float] = QUANTILES) -> None:
        self.params = params
        self.quantiles = tuple(quantiles)

    def fit(self, X: pd.DataFrame, y: pd.Series) -> QuantilesLGBM:
        self.modeles_ = [construire_lgbm(X, a, self.params).fit(X, y) for a in self.quantiles]
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        brut = np.column_stack([m.predict(X) for m in self.modeles_])
        return borner_et_ordonner(brut)


def _pinball_interne(jeu: pd.DataFrame, variables: list[str], cible: str,
                     plis: list[tuple[pd.Index, pd.Index]], params: dict) -> float:
    """Pinball moyenne (3 quantiles, plis internes) d'une combinaison d'hyperparamètres."""
    pertes = []
    for app, val in plis:
        Q = QuantilesLGBM(params).fit(preparer_X(jeu.loc[app], variables), jeu.loc[app, cible]) \
            .predict(preparer_X(jeu.loc[val], variables))
        y = jeu.loc[val, cible].to_numpy()
        pertes.append(np.mean([pinball(y, Q[:, i], a) for i, a in enumerate(QUANTILES)]))
    return float(np.mean(pertes))


def choisir_params(jeu: pd.DataFrame, variables: list[str], cible: str,
                   plis: list[tuple[pd.Index, pd.Index]], grille: Sequence[dict] = GRILLE_LGBM,
                   n_jobs: int = -1) -> dict:
    """Combinaison qui minimise la pinball moyenne (3 quantiles) sur les plis internes.

    Les combinaisons sont évaluées en parallèle (joblib) ; chaque modèle reste mono-thread et
    déterministe, et l'ordre des scores est conservé : le choix est identique au calcul séquentiel.
    """
    if not plis:
        raise ValueError("aucun pli de réglage disponible")
    scores = Parallel(n_jobs=n_jobs)(delayed(_pinball_interne)(jeu, variables, cible, plis, p) for p in grille)
    return dict(grille[int(np.argmin(scores))])
