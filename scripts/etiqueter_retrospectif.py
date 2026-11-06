"""DEC-D01 (consigne 32) : étiquette « RÉTROSPECTIF » dans le fichier de l'analyse saison complète, sans ré-entraîner.

Usage (Docker) : python scripts/etiqueter_retrospectif.py
Ajoute la colonne `etiquette` à docs/resultats/US16_val05_d7_contre_complet.csv ; aucune autre colonne ne change.
Le script se relance sans effet. scripts/run_comparaison.py écrit la même colonne.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
FICHIER = RACINE / "docs" / "resultats" / "US16_val05_d7_contre_complet.csv"
ETIQUETTE = "RÉTROSPECTIF : saison complète (pas une prévision à d7)"


def etiqueter(table: pd.DataFrame) -> pd.DataFrame:
    return table.assign(etiquette=ETIQUETTE)


def main(fichier: Path = FICHIER) -> int:
    texte = fichier.read_text(encoding="utf-8").splitlines()
    if texte[0].endswith(",etiquette"):
        print("déjà étiqueté")
        return 0
    lignes = [texte[0] + ",etiquette", *[f"{x},{ETIQUETTE}" for x in texte[1:]]]
    fichier.write_bytes(("\n".join(lignes) + "\n").encode("utf-8"))
    print(f"{len(texte) - 1} lignes étiquetées")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
