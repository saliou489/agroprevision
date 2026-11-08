"""Compte les exigences P1 par statut dans une ou plusieurs matrices (consigne 32).

Usage : python scripts/compter_p1.py [fichier ...]   (sans argument : docs/matrice_conformite.csv)
"""

import csv
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]


def compter(chemin: Path) -> Counter:
    with chemin.open(encoding="utf-8-sig") as f:
        return Counter(r["statut"] for r in csv.DictReader(f, delimiter=";") if r["priorite"] == "P1")


def main(argv: list[str]) -> int:
    for nom in argv or [str(RACINE / "docs" / "matrice_conformite.csv")]:
        c = compter(Path(nom))
        print(f"{Path(nom).name} : {c['conforme']} / {sum(c.values())} P1 conformes "
              f"({100 * c['conforme'] / sum(c.values()):.1f} %) ; {dict(sorted(c.items()))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
