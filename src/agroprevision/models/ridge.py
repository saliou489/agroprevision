"""Régression Ridge (US13, CdC §7.1 « statistique ») dans un pipeline scikit-learn.

Pourquoi un pipeline : l'imputation des manquants (engrais, variété), l'encodage des
catégories et la standardisation sont APPRIS sur l'apprentissage du pli, puis seulement
appliqués au test. Fait sur le jeu entier, la moyenne ou la médiane contiendrait une
information des lignes de test : ce serait une fuite (D-24).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# 0,01 à 100 en 9 pas logarithmiques : la standardisation met les variables à la même échelle,
# donc l'alpha utile se situe autour de 1 ; quatre ordres de grandeur couvrent largement les cas
# « presque pas de régularisation » à « coefficients très resserrés ».
GRILLE_ALPHA = tuple(float(a) for a in np.logspace(-2, 2, 9))


def colonnes_categorielles(X: pd.DataFrame) -> list[str]:
    """Colonnes texte (culture, variété, type de sol, Oui/Non) ; les booléens restent numériques."""
    return [c for c in X.columns if X[c].dtype == object or pd.api.types.is_string_dtype(X[c])]


def construire_ridge(X: pd.DataFrame, alpha: float) -> Pipeline:
    """Imputation + encodage + standardisation + Ridge, tout appris sur l'apprentissage seul."""
    categorielles = colonnes_categorielles(X)
    numeriques = [c for c in X.columns if c not in categorielles]
    preparation = ColumnTransformer([
        # médiane : robuste aux valeurs extrêmes d'engrais ; l'indicateur *_manquant reste une variable
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")),
                          ("scaler", StandardScaler())]), numeriques),
        # variété manquante -> catégorie « inconnu » (D-24) ; catégorie jamais vue -> ignorée
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="constant", fill_value="inconnu")),
                          ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorielles),
    ])
    return Pipeline([("preparation", preparation), ("ridge", Ridge(alpha=alpha))])


def preparer_X(jeu: pd.DataFrame, variables: list[str]) -> pd.DataFrame:
    """Sous-tableau des variables ; booléens convertis en 0/1 pour l'imputation numérique."""
    X = jeu[variables].copy()
    for c in X.columns:
        if X[c].dtype == bool:
            X[c] = X[c].astype(float)
    return X
