"""US13 : références naïves et Ridge sur les protocoles S, R, ST et D (jamais T / 2025).

Usage (depuis la racine, dans Docker) :
    python scripts/run_reference_ridge.py
Écrit docs/resultats/US13_metriques.csv (une ligne par modèle × configuration × protocole) et
docs/resultats/US13_rmse_par_culture.csv, et journalise un run MLflow par combinaison dans
mlruns/ (base SQLite mlruns/mlflow.db + artefacts mlruns/artefacts, dossier ignoré par Git).
"""

import json
import subprocess
import sys
from pathlib import Path

import mlflow
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.models.evaluation import PROTOCOLES_US13, evaluer, rmse_par_culture  # noqa: E402
from agroprevision.models.ridge import GRILLE_ALPHA  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
CONFIGURATIONS = ("ndvi_seul", "climat_pratiques", "tout")


def commit_git() -> str:
    """Hash du commit, suffixé « +modifie » si des fichiers suivis ont changé depuis."""
    # core.autocrlf=true : comme sur le poste Windows ; sinon Git (dans Docker) prend les fins de
    # ligne CRLF de la copie de travail pour des modifications et marquerait à tort « +modifie »
    git = ["git", "-c", "safe.directory=*", "-c", "core.autocrlf=true", "-C", str(RACINE)]
    sha = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    modifie = subprocess.run(git + ["status", "--porcelain", "--untracked-files=no"],
                             capture_output=True, text=True).stdout.strip()
    return (sha or "inconnu") + ("+modifie" if modifie else "")


def main() -> None:
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    config = charger_liste_blanche()
    sha_manifeste, commit = empreinte(MANIFESTE), commit_git()
    exclues = int((~jeu["rendement_exploitable"]).sum())
    print(f"jeu d7 : {len(jeu)} lignes ; sans rendement exploitable (exclues partout) : {exclues}")
    print(f"commit {commit} ; manifeste SHA-256 {sha_manifeste}")

    # MLflow 3 refuse le stockage par simples fichiers : base SQLite, dans mlruns/ (ignoré par Git)
    dossier = RACINE / "mlruns"
    dossier.mkdir(exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{dossier / 'mlflow.db'}")
    if mlflow.get_experiment_by_name("agroprevision") is None:
        mlflow.create_experiment("agroprevision", artifact_location=(dossier / "artefacts").as_uri())
    mlflow.set_experiment("agroprevision")
    lignes, cultures = [], []
    combinaisons = [("reference_globale", "aucune"), ("reference_culture", "aucune")] + \
        [("ridge", c) for c in CONFIGURATIONS]
    for protocole in PROTOCOLES_US13:
        for modele, configuration in combinaisons:
            variables_modele = ["culture"] if modele != "ridge" else variables(config, "d7", configuration)
            r = evaluer(jeu, manifeste, protocole, modele, variables_modele)
            m = r.par_pli
            ligne = {"protocole": protocole, "modele": modele, "configuration": configuration,
                     "n_plis": len(m), "n_test_total": int(m["n_test"].sum()),
                     "rmse_moy": m["rmse"].mean(), "rmse_et": m["rmse"].std(ddof=0),
                     "mae_moy": m["mae"].mean(), "mae_et": m["mae"].std(ddof=0),
                     "r2_moy": m["r2"].mean(), "r2_et": m["r2"].std(ddof=0),
                     "predictions_negatives": int((r.predictions["prediction"] < 0).sum()),
                     "alphas": json.dumps({str(k): v for k, v in r.alphas.items()})}
            lignes.append(ligne)
            for culture, valeur in rmse_par_culture(r.predictions).items():
                cultures.append({"protocole": protocole, "modele": modele, "configuration": configuration,
                                 "culture": culture, "rmse": valeur})
            with mlflow.start_run(run_name=f"{modele}-{configuration}-{protocole}"):
                mlflow.set_tags({"story": "US13", "commit_git": commit, "sha_manifeste": sha_manifeste,
                                 "date_prevision": "d7"})
                mlflow.log_params({"modele": modele, "configuration": configuration, "protocole": protocole,
                                   "n_variables": len(variables_modele),
                                   "grille_alpha": ",".join(f"{a:g}" for a in GRILLE_ALPHA) if modele == "ridge" else "-"})
                mlflow.log_dict({"variables": variables_modele, "alphas_par_pli": r.alphas}, "variables_et_alphas.json")
                for _, p in m.iterrows():
                    mlflow.log_metrics({"rmse_pli": p["rmse"], "mae_pli": p["mae"], "r2_pli": p["r2"]}, step=int(p["pli"]))
                mlflow.log_metrics({k: ligne[k] for k in ("rmse_moy", "rmse_et", "mae_moy", "r2_moy")})
            print(f"{protocole:>2} {modele:<18} {configuration:<16} RMSE {ligne['rmse_moy']:.3f} ± {ligne['rmse_et']:.3f}"
                  f"  MAE {ligne['mae_moy']:.3f}  R² {ligne['r2_moy']:.3f}  alphas {ligne['alphas']}")

    SORTIES.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(lignes).round(4).to_csv(SORTIES / "US13_metriques.csv", index=False, lineterminator="\n")
    pd.DataFrame(cultures).round(4).to_csv(SORTIES / "US13_rmse_par_culture.csv", index=False, lineterminator="\n")
    print(f"écrit : {SORTIES / 'US13_metriques.csv'} et US13_rmse_par_culture.csv")


if __name__ == "__main__":
    main()
