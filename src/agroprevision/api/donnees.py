"""Données servies par l'API : fichiers nettoyés, SANS la campagne 2025 (évaluée une seule fois hors API, protocole T).

Sens du paramètre « date » (D-19, option a) : la date fixe la campagne (son année) et les décades
observées (celles dont la date est antérieure ou égale). Il faut les 7 premières décades : avant, la
réponse est « trop tôt ». Le modèle servi est celui de la décade 7 (la série est coupée à d7 par la chaîne).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import pandas as pd

from agroprevision.features import DECADE_PREVISION
from agroprevision.partitions import ANNEE_TEST_FINAL, empreinte

FICHIERS = ("parcelles_clean.csv", "ndvi_clean.csv")
NDVI_MOYENNE_MIN_PARCELLES = 5     # D-88 : en dessous, pas de moyenne (aucune parcelle d'autrui lisible)


class RequeteImpossible(ValueError):
    """Requête bien formée mais impossible à servir (réponse 422 avec ce message)."""


@dataclass
class Donnees:
    parcelles: pd.DataFrame
    ndvi: pd.DataFrame
    versions: dict[str, str]
    _lignes: dict = field(init=False, repr=False)
    _series: dict = field(init=False, repr=False)

    def __post_init__(self) -> None:          # index construits une fois : pas de filtrage des tables par requête
        self._lignes = {cle: g for cle, g in self.parcelles.groupby(["parcelle_id", "annee"])}
        self._series = {cle: g.sort_values("decade") for cle, g in self.ndvi.groupby(["parcelle_id", "annee"])}

    @property
    def annees(self) -> list[int]:
        return sorted(int(a) for a in self.parcelles["annee"].unique())

    def cooperatives(self) -> set[str]:
        return set(self.parcelles["cooperative"])

    def parcelles_de(self, cooperative: str) -> pd.DataFrame:
        p = self.parcelles[self.parcelles["cooperative"] == cooperative]
        return p[["parcelle_id", "annee", "culture", "surface_ha"]].sort_values(["parcelle_id", "annee"])

    def ligne(self, parcelle_id: str, annee: int) -> pd.DataFrame:
        return self._lignes.get((parcelle_id, annee), self.parcelles.iloc[:0])

    def ndvi_a_la_date(self, parcelle_id: str, jour: date) -> tuple[pd.DataFrame, int]:
        """Décades observées à la date (date ≤ jour) ; refus « trop tôt » s'il en manque avant d7."""
        s = self._series.get((parcelle_id, jour.year), self.ndvi.iloc[:0])
        observees = s[s["date"] <= pd.Timestamp(jour)]
        if len(observees) < DECADE_PREVISION:
            d7 = s.loc[s["decade"] == DECADE_PREVISION, "date"]
            quand = f" (décade 7 disponible le {d7.iloc[0]:%d/%m/%Y})" if len(d7) else ""
            raise RequeteImpossible(f"trop tôt : {len(observees)} décade(s) NDVI observée(s) à cette date, "
                                    f"{DECADE_PREVISION} nécessaires{quand}")
        return observees, len(observees)

    def ndvi_jusqua(self, parcelle_id: str, jour: date) -> pd.DataFrame:
        """NDVI BRUT observé à la date et jamais au-delà de la décade 7 (pas de fuite) ; nuages : valeur absente."""
        s = self._series.get((parcelle_id, jour.year), self.ndvi.iloc[:0])
        s = s[(s["date"] <= pd.Timestamp(jour)) & (s["decade"] <= DECADE_PREVISION)]
        return s.assign(ndvi=s["ndvi"].where(~s["ndvi_masque"].astype(bool)))

    def ndvi_moyen(self, culture: str, annee: int, jour: date) -> tuple[list[dict], int]:
        """Moyenne par décade des parcelles de la même culture et campagne, chacune tronquée comme la parcelle ;
        moyenne absente si moins de NDVI_MOYENNE_MIN_PARCELLES valeurs (D-88)."""
        ids = self.parcelles.loc[(self.parcelles["culture"] == culture) & (self.parcelles["annee"] == annee),
                                 "parcelle_id"].unique()
        series = [self.ndvi_jusqua(p, jour) for p in ids]
        toutes = pd.concat(series, ignore_index=True) if series else self.ndvi.iloc[:0]
        points = []
        for decade, g in toutes.groupby("decade"):
            valeurs = g["ndvi"].dropna()
            assez = len(valeurs) >= NDVI_MOYENNE_MIN_PARCELLES
            points.append({"decade": int(decade), "ndvi_moyen": round(float(valeurs.mean()), 4) if assez else None,
                           "n_parcelles": int(len(valeurs))})
        return points, len(ids)


def verifier_campagne(jour: date, annees: list[int]) -> None:
    if jour.year == ANNEE_TEST_FINAL:
        raise RequeteImpossible(f"la campagne {ANNEE_TEST_FINAL} n'est pas proposée par l'API ; évaluée une seule fois hors API, "
                                "voir le rapport")
    if jour.year not in annees:
        raise RequeteImpossible(f"campagne {jour.year} non disponible (campagnes servies : {annees})")


def charger_donnees(dossier: str | Path) -> Donnees:
    dossier = Path(dossier)
    parcelles = pd.read_csv(dossier / FICHIERS[0])
    ndvi = pd.read_csv(dossier / FICHIERS[1], parse_dates=["date"])
    parcelles = parcelles[parcelles["annee"] < ANNEE_TEST_FINAL].reset_index(drop=True)   # 2025 écartée dès la lecture
    ndvi = ndvi[ndvi["annee"] < ANNEE_TEST_FINAL].reset_index(drop=True)
    return Donnees(parcelles, ndvi, {f: empreinte(dossier / f) for f in FICHIERS})
