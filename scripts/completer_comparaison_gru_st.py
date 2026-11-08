"""Complète le tableau US16 avec le GRU sur ST (consigne 29), sans ré-entraîner.

Pourquoi : `US16_comparaison.csv` a été produit le 27/10 par `scripts/run_comparaison.py`, quand le GRU n'était
évalué que sur S et D (D-46). Le même jour, D-49 a ajouté ST pour la règle de choix : les prédictions du GRU sur
ST ont été produites par la calibration (US17, `scripts/run_calibration.py`) dans
`US17_predictions_calibrees.csv`, mais le tableau US16 n'a jamais été regénéré. La ligne GRU × ST est donc
restée « non évalué », alors que son RMSE (0,3514) est dans `US17_choix_modele.json`.

Ce script recalcule les lignes GRU × ST (toutes cultures et par culture) avec la MÊME fonction que US16
(`metriques`), sur les prédictions BRUTES (q10, q90 non calibrés, comme les autres lignes US16), et la moyenne
des RMSE par pli depuis `US17_calibration_par_pli.csv`. Il refuse d'écrire si les prédictions US17 du GRU sur S
ne retrouvent pas les lignes US16 du GRU sur S (contrôle que ce sont bien les mêmes modèles). La ligne GRU × R
reste « non évalué » (D-49 : R n'entre pas dans la règle). Aucune ligne de 2025 n'est lue.

Usage (Docker) : python scripts/completer_comparaison_gru_st.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.models.comparaison import metriques  # noqa: E402

RESULTATS = RACINE / "docs" / "resultats"
SOURCE_ST = "US17 (US17_predictions_calibrees.csv, prédictions brutes ; D-49)"
STATUT_R = "non évalué (D-49 : GRU sur S, D et ST ; R n'entre pas dans la règle de choix)"
TOLERANCE = 5e-4                                          # arrondi à 4 décimales du CSV US16


def lignes_gru(predictions: pd.DataFrame, par_pli: pd.DataFrame, protocole: str, source: str) -> pd.DataFrame:
    """Lignes du tableau US16 (« toutes » puis une par culture) pour le GRU sur un protocole."""
    p = predictions[(predictions["modele"] == "gru") & (predictions["protocole"] == protocole)]
    if p.empty:
        raise ValueError(f"aucune prédiction du GRU sur {protocole}")
    rmse_plis = par_pli[(par_pli["modele"] == "gru") & (par_pli["protocole"] == protocole)]["rmse"]
    lignes = []
    for culture, g in [("toutes", p), *p.groupby("culture")]:
        lignes.append({"modele": "gru", "protocole": protocole, "culture": culture, "statut": "évalué"}
                      | metriques(g)
                      | ({"rmse_moy_plis": rmse_plis.mean(), "rmse_et_plis": rmse_plis.std(ddof=0), "source": source}
                         if culture == "toutes" else {}))
    return pd.DataFrame(lignes)


def controle_s(table: pd.DataFrame, predictions: pd.DataFrame, par_pli: pd.DataFrame) -> float:
    """Écart maximal entre les lignes US16 du GRU sur S et leur recalcul depuis les prédictions US17."""
    recalcul = lignes_gru(predictions, par_pli, "S", "contrôle").set_index("culture")
    us16 = table[(table["modele"] == "gru") & (table["protocole"] == "S")].set_index("culture")
    colonnes = ["rmse", "mae", "r2", "couverture_80", "largeur_80"]
    return float(np.nanmax(np.abs(us16.loc[recalcul.index, colonnes].to_numpy(dtype=float)
                                  - recalcul[colonnes].to_numpy(dtype=float))))


def completer(table: pd.DataFrame, predictions: pd.DataFrame, par_pli: pd.DataFrame) -> pd.DataFrame:
    """Remplace la ligne GRU × ST « non évalué » par les lignes calculées ; met à jour le motif de GRU × R."""
    if (predictions.get("annee", pd.Series(dtype=int)) == 2025).any():
        raise ValueError("2025 ne doit pas apparaître avant l'évaluation finale")
    ecart = controle_s(table, predictions, par_pli)
    if ecart > TOLERANCE:
        raise ValueError(f"les prédictions US17 du GRU sur S ne retrouvent pas US16 (écart {ecart:.6f})")
    sans_st = table[~((table["modele"] == "gru") & (table["protocole"] == "ST"))].copy()
    sans_st.loc[(sans_st["modele"] == "gru") & (sans_st["protocole"] == "R"), "statut"] = STATUT_R
    nouvelles = lignes_gru(predictions, par_pli, "ST", SOURCE_ST).reindex(columns=table.columns)
    position = int(table.index[(table["modele"] == "gru") & (table["protocole"] == "ST")][0])
    avant, apres = sans_st.loc[:position - 1], sans_st.loc[position + 1:]
    return pd.concat([avant, nouvelles, apres], ignore_index=True)[table.columns]


def main() -> None:  # pragma: no cover - lit et réécrit les vrais fichiers de résultats
    chemin = RESULTATS / "US16_comparaison.csv"
    table = pd.read_csv(chemin)
    predictions = pd.read_csv(RESULTATS / "US17_predictions_calibrees.csv")
    par_pli = pd.read_csv(RESULTATS / "US17_calibration_par_pli.csv")
    print(f"contrôle GRU sur S (US17 contre US16) : écart maximal {controle_s(table, predictions, par_pli):.6f}")
    nouveau = completer(table, predictions, par_pli)
    nouveau.round(4).to_csv(chemin, index=False, lineterminator="\n")
    print(nouveau[(nouveau["modele"] == "gru")][["modele", "protocole", "culture", "statut", "n_test", "rmse",
                                                 "couverture_80"]].to_string(index=False))


if __name__ == "__main__":  # pragma: no cover
    main()
