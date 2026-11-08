"""Préparations communes à tous les modèles (décisions de Saliou du 27/10/2026, US14).

* ImputeurParCulture : un engrais manquant est remplacé par la médiane de SA culture, apprise
  sur l'apprentissage du pli seul (repli sur la médiane globale d'apprentissage si la culture
  n'y figure pas). Pas de culture × année : l'année de test n'existe jamais dans l'apprentissage.
* borner_et_ordonner : un rendement ne peut pas être négatif, et un intervalle doit respecter
  q10 <= q50 <= q90. On borne à 0 puis on trie chaque ligne : cela n'utilise aucune donnée
  de test, seulement les sorties du modèle.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin


class ImputeurParCulture(BaseEstimator, TransformerMixin):
    """Remplace les manquants de `colonne` par la médiane d'apprentissage de la culture.

    Sans effet si la colonne ou la culture ne font pas partie des variables (ex. « ndvi_seul »).
    """

    def __init__(self, colonne: str = "engrais_kg_ha", groupe: str = "culture") -> None:
        self.colonne = colonne
        self.groupe = groupe

    def fit(self, X: pd.DataFrame, y: object = None) -> ImputeurParCulture:
        self.actif_ = self.colonne in X.columns and self.groupe in X.columns
        if self.actif_:
            self.mediane_globale_ = float(X[self.colonne].median())
            self.medianes_ = X.groupby(self.groupe)[self.colonne].median().dropna().to_dict()
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        if not self.actif_:
            return X
        X = X.copy()
        manquant = X[self.colonne].isna()
        remplacement = X.loc[manquant, self.groupe].map(self.medianes_).fillna(self.mediane_globale_)
        X.loc[manquant, self.colonne] = remplacement.astype(float)
        return X


def borner_et_ordonner(quantiles: np.ndarray) -> np.ndarray:
    """Borne à 0 et trie chaque ligne (colonnes dans l'ordre q10, q50, q90 ; 1 colonne admise)."""
    q = np.clip(np.asarray(quantiles, dtype=float), 0.0, None)
    return np.sort(q, axis=1) if q.ndim == 2 else q
