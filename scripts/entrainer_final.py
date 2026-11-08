"""US21 : entraînement final du modèle servi (jamais 2025).

Usage (depuis la racine, dans Docker) :
    python scripts/entrainer_final.py [--modele gru|lightgbm_quantile] [--configuration tout|sans_parcelle]
                                      [--jusqu-a-annee 2024]
Sans --jusqu-a-annee : apprentissage 2022-2024 (protocole T). Avec N : années < N seulement (essai à
blanc). N ≥ 2025 est refusé. Écrit artefacts/<version>/ (ignoré par Git) et copie les métadonnées
dans docs/modeles/<version>.json (commité). Journalise un run MLflow, tag story = US21.
"""

import argparse
import shutil
import sys
import time
from pathlib import Path

import mlflow
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from run_gru import commit_git  # noqa: E402

from agroprevision.final import charger_jeu_sans_2025, entrainer_final, nom_version, sauvegarder  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"


def empreintes_entrees() -> dict[str, str]:
    return {str(p.relative_to(RACINE)): empreinte(p) for p in (
        RACINE / "data" / "features" / "jeu_d7.csv", RACINE / "data" / "clean" / "ndvi_clean.csv", MANIFESTE)}


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--modele", default="gru", choices=["gru", "lightgbm_quantile"])
    a.add_argument("--configuration", default="tout", choices=["tout", "sans_parcelle"])
    a.add_argument("--jusqu-a-annee", type=int, default=None)
    args = a.parse_args()

    commit = commit_git()
    debut = time.time()
    paquet = entrainer_final(charger_jeu_sans_2025(), pd.read_csv(MANIFESTE), args.modele, args.configuration,
                             args.jusqu_a_annee)
    duree = time.time() - debut
    version = nom_version(paquet, commit)
    meta = sauvegarder(paquet, RACINE / "artefacts" / version, commit, empreintes_entrees())
    (RACINE / "docs" / "modeles").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(RACINE / "artefacts" / version / "metadonnees.json", RACINE / "docs" / "modeles" / f"{version}.json")

    mlflow.set_tracking_uri(f"sqlite:///{RACINE / 'mlruns' / 'mlflow.db'}")
    mlflow.set_experiment("agroprevision")
    with mlflow.start_run(run_name=f"final-{version}"):
        mlflow.set_tags({"story": "US21", "commit_git": commit, "sha_manifeste": meta["empreintes_entrees"][
            "docs/protocoles/partitions.csv"], "date_prevision": "d7", "version": version})
        mlflow.log_params({"modele": args.modele, "configuration": args.configuration,
                           "jusqu_a_annee": args.jusqu_a_annee, "n_apprentissage": meta["n_apprentissage"]}
                          | {f"hp_{k}": v for k, v in meta["params"].items()})
        mlflow.log_metrics({"Q": meta["Q"], "n_calibration": meta["n_calibration"], "duree_s": duree})
        mlflow.log_dict(meta, "metadonnees.json")
    print(f"{version} : {meta['n_apprentissage']} lignes ({meta['annees_apprentissage']}), hyperparamètres "
          f"{meta['params']}, Q = {meta['Q']:.4f} sur {meta['n_calibration']} lignes, {duree:.0f} s")


if __name__ == "__main__":
    main()
