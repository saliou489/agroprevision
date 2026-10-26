"""Références naïves (US13, CdC §7.1) : le minimum qu'un vrai modèle doit battre.

Elles n'apprennent que des moyennes, calculées sur l'apprentissage du pli seulement :
  * ReferenceGlobale : moyenne de tous les rendements d'apprentissage ;
  * ReferenceCulture : moyenne par culture (un maïs rend ~2 t/ha, un niébé ~0,7) ;
    si une culture du test n'existe pas dans l'apprentissage, repli sur la moyenne globale.
Le CdC parle de « moyenne historique par département × culture » : en validation spatiale,
le département testé est absent de l'apprentissage (D-04), d'où la référence par culture.
"""

from __future__ import annotations

import pandas as pd


class ReferenceGlobale:
    """Prévoit toujours la moyenne des rendements d'apprentissage."""

    def fit(self, X: pd.DataFrame, y: pd.Series) -> ReferenceGlobale:
        self.moyenne_ = float(y.mean())
        return self

    def predict(self, X: pd.DataFrame) -> pd.Series:
        return pd.Series(self.moyenne_, index=X.index)


class ReferenceCulture:
    """Prévoit la moyenne d'apprentissage de la culture ; moyenne globale si culture inconnue."""

    def fit(self, X: pd.DataFrame, y: pd.Series) -> ReferenceCulture:
        self.moyenne_ = float(y.mean())
        self.par_culture_ = y.groupby(X["culture"]).mean().to_dict()
        return self

    def predict(self, X: pd.DataFrame) -> pd.Series:
        return X["culture"].map(self.par_culture_).fillna(self.moyenne_).astype(float)
