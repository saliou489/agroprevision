"""Données servies par l'API : fichiers nettoyés, SANS la campagne 2025 (scellée, protocole T).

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


def verifier_campagne(jour: date, annees: list[int]) -> None:
    if jour.year == ANNEE_TEST_FINAL:
        raise RequeteImpossible(f"campagne {ANNEE_TEST_FINAL} scellée jusqu'à l'évaluation unique (protocole T)")
    if jour.year not in annees:
        raise RequeteImpossible(f"campagne {jour.year} non disponible (campagnes servies : {annees})")


def charger_donnees(dossier: str | Path) -> Donnees:
    dossier = Path(dossier)
    parcelles = pd.read_csv(dossier / FICHIERS[0])
    ndvi = pd.read_csv(dossier / FICHIERS[1], parse_dates=["date"])
    parcelles = parcelles[parcelles["annee"] < ANNEE_TEST_FINAL].reset_index(drop=True)   # 2025 écartée dès la lecture
    ndvi = ndvi[ndvi["annee"] < ANNEE_TEST_FINAL].reset_index(drop=True)
    return Donnees(parcelles, ndvi, {f: empreinte(dossier / f) for f in FICHIERS})
