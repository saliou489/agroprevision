"""Lance le nettoyage complet : CSV bruts -> CSV propres + rapport de qualité.

Usage (depuis la racine du projet) :
    python scripts/run_cleaning.py --brut data/raw --sortie data/clean
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.cleaning import (  # noqa: E402
    ecrire_rapport, nettoyer_ndvi, nettoyer_parcelles, verifier_jointure)
from agroprevision.schemas import (  # noqa: E402
    SCHEMA_NDVI_BRUT, SCHEMA_NDVI_PROPRE, SCHEMA_PARCELLES_BRUT, SCHEMA_PARCELLES_PROPRE)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--brut", default="data/raw", type=Path)
    parser.add_argument("--sortie", default="data/clean", type=Path)
    args = parser.parse_args()
    args.sortie.mkdir(parents=True, exist_ok=True)

    parcelles_brut = pd.read_csv(args.brut / "parcelles_rendements_agrosahel_brut.csv")
    ndvi_brut = pd.read_csv(args.brut / "series_ndvi_agrosahel_1.csv")
    SCHEMA_PARCELLES_BRUT.validate(parcelles_brut)   # EF-01 : colonnes et types
    SCHEMA_NDVI_BRUT.validate(ndvi_brut)

    parcelles, j1 = nettoyer_parcelles(parcelles_brut)
    ndvi, j2 = nettoyer_ndvi(ndvi_brut)
    SCHEMA_PARCELLES_PROPRE.validate(parcelles)      # les anomalies sont-elles parties ?
    SCHEMA_NDVI_PROPRE.validate(ndvi)

    jointure = verifier_jointure(parcelles, ndvi)
    parcelles.to_csv(args.sortie / "parcelles_clean.csv", index=False)
    ndvi.to_csv(args.sortie / "ndvi_clean.csv", index=False)
    ecrire_rapport([j1, j2], str(args.sortie / "rapport_qualite.csv"),
                   str(args.sortie / "rapport_qualite.md"))
    print(f"parcelles : {len(parcelles_brut)} -> {len(parcelles)} lignes ; "
          f"ndvi : {len(ndvi)} lignes ; jointure : {jointure['communes']} clés communes, "
          f"{len(jointure['parcelles_sans_ndvi'])} sans NDVI, {len(jointure['ndvi_sans_parcelle'])} NDVI orphelins")


if __name__ == "__main__":
    main()
