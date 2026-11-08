"""Références naïves (US13, CdC §7.1) : le minimum qu'un vrai modèle doit battre.

Elles n'apprennent que des moyennes, calculées sur l'apprentissage du pli seulement :
  * ReferenceGlobale : moyenne de tous les rendements d'apprentissage ;
  * ReferenceCulture : moyenne par culture (un maïs rend ~2 t/ha, un niébé ~0,7) ;
    si une culture du test n'existe pas dans l'apprentissage, repli sur la moyenne globale.
  * ReferenceDepartementCulture : la référence du CdC (§7.1, MOD-01), « moyenne historique par
    département × culture » ; repli sur la moyenne de la culture si le couple est absent de
    l'apprentissage, puis sur la moyenne globale si la culture l'est aussi. Le repli est compté.
    En validation spatiale (S, ST), le département testé est absent de l'apprentissage par
    construction (D-04) : le repli y est systématique et la référence vaut alors ReferenceCulture.
Le département n'y sert que de clé de regroupement de la référence : il n'est jamais une
variable des modèles (config/variables_par_date.yaml).
"""

from __future__ import annotations

import numpy as np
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


class ReferenceDepartementCulture:
    """Moyenne d'apprentissage du couple (département, culture), avec repli compté."""

    def fit(self, X: pd.DataFrame, y: pd.Series) -> ReferenceDepartementCulture:
        self.culture_ = ReferenceCulture().fit(X, y)
        self.par_couple_ = y.groupby([X["departement"], X["culture"]]).mean().to_dict()
        return self

    def niveau(self, X: pd.DataFrame) -> pd.Series:
        """Niveau utilisé par ligne : « couple », « culture » (repli) ou « globale » (repli)."""
        couple = pd.Series([(d, c) in self.par_couple_ for d, c in zip(X["departement"], X["culture"])],
                           index=X.index)
        culture = X["culture"].isin(self.culture_.par_culture_.keys())
        return pd.Series(np.select([couple, culture], ["couple", "culture"], "globale"), index=X.index)

    def predict(self, X: pd.DataFrame) -> pd.Series:
        couples = pd.Series([self.par_couple_.get((d, c), np.nan) for d, c in zip(X["departement"], X["culture"])],
                            index=X.index, dtype=float)
        return couples.fillna(self.culture_.predict(X))
