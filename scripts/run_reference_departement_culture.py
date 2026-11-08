"""US13 (MOD-01) : référence département × culture du CdC sur R, D, S et ST (jamais T / 2025).

Usage (depuis la racine, dans Docker) :
    python scripts/run_reference_departement_culture.py
Écrit docs/resultats/US13_reference_departement_culture.csv : une ligne par protocole et par pli,
avec le RMSE, le MAE, le R² et le repli compté (lignes de test dont le couple (département,
culture) est absent de l'apprentissage). Mêmes lignes de test que les autres modèles (manifeste).
"""

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.models.evaluation import evaluer  # noqa: E402

SORTIES = RACINE / "docs" / "resultats"
PROTOCOLES = ("R", "D", "S", "ST")


def main() -> None:
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")
    plis = []
    for protocole in PROTOCOLES:
        for modele in ("reference_culture", "reference_departement_culture"):
            m = evaluer(jeu, manifeste, protocole, modele, ["culture"]).par_pli.assign(protocole=protocole, modele=modele)
            plis.append(m)
            repli = f"repli {m['n_repli'].sum()}/{m['n_test'].sum()} ({100 * m['n_repli'].sum() / m['n_test'].sum():.1f} %)" \
                if "n_repli" in m else ""
            print(f"{protocole:>2} {modele:<30} RMSE {m['rmse'].mean():.4f}  MAE {m['mae'].mean():.4f}  "
                  f"R² {m['r2'].mean():.4f}  {repli}")
    sortie = pd.concat(plis, ignore_index=True)
    colonnes = ["protocole", "modele", "pli", "n_apprentissage", "n_test", "rmse", "mae", "r2", "n_repli", "pct_repli"]
    sortie[colonnes].round(4).to_csv(SORTIES / "US13_reference_departement_culture.csv", index=False, lineterminator="\n")
    print("écrit : docs/resultats/US13_reference_departement_culture.csv")


if __name__ == "__main__":
    main()
