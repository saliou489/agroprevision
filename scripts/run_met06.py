"""US16 (partiel) : MET-06, erreur sur la production totale par coopérative (S et D, jamais 2025).

Usage (après scripts/run_gru.py, dans Docker) :
    python scripts/run_met06.py
Lit les prédictions hors pli (q50) de Ridge, LightGBM et GRU, y ajoute la coopérative et la
surface de chaque parcelle × campagne (data/clean), et agrège par (coopérative, campagne).
Écrit docs/resultats/US16_met06_production_cooperative.csv (détail) et US16_met06_resume.csv.
"""

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.models.evaluation import erreur_production_cooperative  # noqa: E402

SORTIES = RACINE / "docs" / "resultats"


def main() -> None:
    predictions = pd.read_csv(SORTIES / "US15_predictions_hors_pli.csv")
    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv",
                            usecols=["id_obs", "cooperative", "annee", "surface_ha"])
    d = predictions.merge(parcelles, on="id_obs", how="left", validate="many_to_one")
    if (d["annee"] == 2025).any():
        raise ValueError("2025 ne doit pas apparaître dans MET-06 avant l'évaluation finale")
    details, resume = [], []
    for (protocole, modele), g in d.groupby(["protocole", "modele"], sort=False):
        e = erreur_production_cooperative(g).assign(protocole=protocole, modele=modele)
        details.append(e)
        resume.append({"protocole": protocole, "modele": modele, "n_cooperatives_campagnes": len(e),
                       "erreur_absolue_moyenne_t": e["erreur_t"].abs().mean(),
                       "erreur_absolue_moyenne_pct": e["erreur_pct"].abs().mean(),
                       "erreur_absolue_mediane_pct": e["erreur_pct"].abs().median(),
                       "production_reelle_totale_t": e["reelle_t"].sum(),
                       "production_prevue_totale_t": e["prevue_t"].sum(),
                       "erreur_totale_pct": 100 * (e["prevue_t"].sum() - e["reelle_t"].sum()) / e["reelle_t"].sum()})
    pd.concat(details, ignore_index=True).round(4).to_csv(
        SORTIES / "US16_met06_production_cooperative.csv", index=False, lineterminator="\n")
    r = pd.DataFrame(resume).round(3)
    r.to_csv(SORTIES / "US16_met06_resume.csv", index=False, lineterminator="\n")
    print(r.to_string(index=False))


if __name__ == "__main__":
    main()
