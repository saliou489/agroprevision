"""US15 : GRU compact en quantiles sur S et D (jamais T / 2025), comparé à Ridge et LightGBM.

Usage (depuis la racine, dans Docker) :
    python scripts/run_gru.py
Écrit docs/resultats/US15_metriques.csv, US15_rmse_par_culture.csv et
US15_predictions_hors_pli.csv (prédictions hors pli des 3 modèles « tout », pour MET-06).
Journalise un run MLflow par (gru, tout, protocole), tag story = US15. Ridge et LightGBM sont
recalculés à l'identique d'US14 (graine fixe), sans nouveau run MLflow.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

import mlflow
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.features import COLONNES_SEQUENCE, sequences_ndvi_d7  # noqa: E402
from agroprevision.models.evaluation import evaluer, rmse_par_culture  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
PROTOCOLES = ("S", "D")                    # décision de Saliou : S et D seulement pour le GRU
METRIQUES = ("rmse", "mae", "r2", "pinball_q10", "pinball_q50", "pinball_q90", "couverture_80", "largeur_80")


def commit_git() -> str:
    git = ["git", "-c", "safe.directory=*", "-C", str(RACINE)]
    sha = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    modifie = subprocess.run(git + ["status", "--porcelain", "--untracked-files=no"],
                             capture_output=True, text=True).stdout.strip()
    return (sha or "inconnu") + ("+modifie" if modifie else "")


def main() -> None:
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").merge(
        sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], how="left", validate="one_to_one").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    tout = variables(charger_liste_blanche(), "d7", "tout")
    sha_manifeste, commit = empreinte(MANIFESTE), commit_git()
    print(f"commit {commit} ; manifeste SHA-256 {sha_manifeste}")

    dossier = RACINE / "mlruns"
    dossier.mkdir(exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{dossier / 'mlflow.db'}")
    if mlflow.get_experiment_by_name("agroprevision") is None:
        mlflow.create_experiment("agroprevision", artifact_location=(dossier / "artefacts").as_uri())
    mlflow.set_experiment("agroprevision")

    lignes, cultures, predictions = [], [], []
    for protocole in PROTOCOLES:
        for modele, vars_ in (("ridge", tout), ("lightgbm_quantile", tout), ("gru", tout + COLONNES_SEQUENCE)):
            debut = time.time()
            r = evaluer(jeu, manifeste, protocole, modele, vars_)
            m = r.par_pli
            ligne: dict = {"protocole": protocole, "modele": modele, "configuration": "tout",
                           "n_plis": len(m), "n_test_total": int(m["n_test"].sum())}
            for c in METRIQUES:
                if c in m.columns:
                    ligne[f"{c}_moy"], ligne[f"{c}_et"] = m[c].mean(), m[c].std(ddof=0)
            ligne["parametres"] = json.dumps({str(k): v for k, v in r.alphas.items()}, ensure_ascii=False)
            lignes.append(ligne)
            for culture, valeur in rmse_par_culture(r.predictions).items():
                cultures.append({"protocole": protocole, "modele": modele, "culture": culture, "rmse": valeur})
            predictions.append(r.predictions.assign(protocole=protocole, modele=modele))
            if modele == "gru":
                with mlflow.start_run(run_name=f"gru-tout-{protocole}"):
                    mlflow.set_tags({"story": "US15", "commit_git": commit, "sha_manifeste": sha_manifeste,
                                     "date_prevision": "d7", "engrais": "mediane_par_culture", "sorties": "bornees_a_0"})
                    mlflow.log_params({"modele": "gru", "configuration": "tout", "protocole": protocole,
                                       "n_variables": len(vars_), "n_variables_sequence": len(COLONNES_SEQUENCE)})
                    mlflow.log_dict({"variables": vars_, "parametres_par_pli": {str(k): v for k, v in r.alphas.items()}},
                                    "variables_et_parametres.json")
                    for _, p in m.iterrows():
                        mlflow.log_metrics({f"{c}_pli": p[c] for c in METRIQUES if c in m.columns}, step=int(p["pli"]))
                    mlflow.log_metrics({k: v for k, v in ligne.items() if k.endswith(("_moy", "_et"))})
            couv = f"  couv80 {ligne['couverture_80_moy']:.3f}" if "couverture_80_moy" in ligne else ""
            print(f"{protocole:>2} {modele:<18} tout  RMSE {ligne['rmse_moy']:.3f} ± {ligne['rmse_et']:.3f}  "
                  f"MAE {ligne['mae_moy']:.3f}  R² {ligne['r2_moy']:.3f}{couv}  {ligne['parametres']}  "
                  f"({time.time() - debut:.0f} s)", flush=True)

    SORTIES.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(lignes).round(4).to_csv(SORTIES / "US15_metriques.csv", index=False, lineterminator="\n")
    pd.DataFrame(cultures).round(4).to_csv(SORTIES / "US15_rmse_par_culture.csv", index=False, lineterminator="\n")
    pd.concat(predictions, ignore_index=True).round(4).to_csv(
        SORTIES / "US15_predictions_hors_pli.csv", index=False, lineterminator="\n")
    print("écrit : docs/resultats/US15_metriques.csv, US15_rmse_par_culture.csv, US15_predictions_hors_pli.csv")


if __name__ == "__main__":
    main()
