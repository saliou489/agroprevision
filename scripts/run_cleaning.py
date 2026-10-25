"""Lance le nettoyage complet : CSV bruts -> CSV propres + rapport de qualité.

Usage (depuis la racine du projet) :
    python scripts/run_cleaning.py --brut data/raw --sortie data/clean
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.cleaning import ecrire_rapport, nettoyer_ndvi, nettoyer_parcelles, verifier_jointure  # noqa: E402
from agroprevision.quality_report import rapport_html  # noqa: E402
from agroprevision.schemas import SCHEMA_NDVI_BRUT, SCHEMA_NDVI_PROPRE, SCHEMA_PARCELLES_BRUT, SCHEMA_PARCELLES_PROPRE  # noqa: E402

NOMS_NDVI = ("series_ndvi_agrosahel.csv", "series_ndvi_agrosahel_1.csv")  # nom du CdC, nom reçu (D-08)


def fichier_ndvi(dossier: Path) -> Path:
    """Renvoie le fichier NDVI présent, sous son nom officiel ou sous le nom reçu."""
    presents = [dossier / n for n in NOMS_NDVI if (dossier / n).exists()]
    if len(presents) != 1:
        raise FileNotFoundError(f"Un seul fichier NDVI attendu parmi {NOMS_NDVI} dans {dossier}, trouvés : {presents}")
    return presents[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--brut", default="data/raw", type=Path)
    parser.add_argument("--sortie", default="data/clean", type=Path)
    args = parser.parse_args()
    args.sortie.mkdir(parents=True, exist_ok=True)

    parcelles_brut = pd.read_csv(args.brut / "parcelles_rendements_agrosahel_brut.csv")
    ndvi_brut = pd.read_csv(fichier_ndvi(args.brut))
    SCHEMA_PARCELLES_BRUT.validate(parcelles_brut)   # EF-01 : colonnes et types
    SCHEMA_NDVI_BRUT.validate(ndvi_brut)

    parcelles, j1 = nettoyer_parcelles(parcelles_brut, ndvi_brut)
    ndvi, j2 = nettoyer_ndvi(ndvi_brut)
    SCHEMA_PARCELLES_PROPRE.validate(parcelles)      # les anomalies sont-elles parties ?
    SCHEMA_NDVI_PROPRE.validate(ndvi)

    jointure = verifier_jointure(parcelles, ndvi)
    parcelles.to_csv(args.sortie / "parcelles_clean.csv", index=False, lineterminator="\n")
    # 6 décimales (le NDVI mesuré en a 3) : sans cet arrondi, le lissage diffère au 16e chiffre
    # entre Windows et Linux et le fichier ne serait pas reproductible d'une machine à l'autre.
    ndvi = ndvi.round({"ndvi_interp": 6, "ndvi_lisse": 6})
    ndvi.to_csv(args.sortie / "ndvi_clean.csv", index=False, lineterminator="\n")
    regles = ecrire_rapport([j1, j2], str(args.sortie / "rapport_qualite.csv"),
                            str(args.sortie / "rapport_qualite.md"))
    (args.sortie / "rapport_qualite.html").write_text(  # livrable L2 (EF-05)
        rapport_html(regles, parcelles_brut, parcelles, ndvi_brut, ndvi), encoding="utf-8", newline="\n")
    print(f"parcelles : {len(parcelles_brut)} -> {len(parcelles)} lignes ; "
          f"ndvi : {len(ndvi)} lignes ; jointure : {jointure['communes']} clés communes, "
          f"{len(jointure['parcelles_sans_ndvi'])} sans NDVI, {len(jointure['ndvi_sans_parcelle'])} NDVI orphelins")


if __name__ == "__main__":
    main()
