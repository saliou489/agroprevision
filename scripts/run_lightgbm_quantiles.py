"""US14 : LightGBM quantiles, Ridge relancé (engrais par culture, bornage à 0) et références.

Usage (depuis la racine, dans Docker) :
    python scripts/run_lightgbm_quantiles.py --critere   # D-45 : calculé UNE fois, écrit le JSON
    python scripts/run_lightgbm_quantiles.py             # évaluation S, R, ST, D (jamais T / 2025)
Sorties : docs/resultats/US14_critere_decade_max.json, US14_metriques.csv, US14_rmse_par_culture.csv ;
un run MLflow par (modèle, configuration, protocole) dans l'expérience « agroprevision ».
"""

import argparse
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
from agroprevision.models.critere import calculer_critere  # noqa: E402
from agroprevision.models.evaluation import PROTOCOLES_US13, evaluer, rmse_par_culture  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
CRITERE = SORTIES / "US14_critere_decade_max.json"
CONFIGURATIONS = ("ndvi_seul", "climat_pratiques", "tout")
METRIQUES = ("rmse", "mae", "r2", "pinball_q10", "pinball_q50", "pinball_q90", "couverture_80", "largeur_80")


def commit_git() -> str:
    """Hash du commit, suffixé « +modifie » si des fichiers suivis ont changé (fins de ligne LF)."""
    git = ["git", "-c", "safe.directory=*", "-C", str(RACINE)]
    sha = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    modifie = subprocess.run(git + ["status", "--porcelain", "--untracked-files=no"],
                             capture_output=True, text=True).stdout.strip()
    return (sha or "inconnu") + ("+modifie" if modifie else "")


def preparer_mlflow() -> None:
    """Base SQLite dans mlruns/ (ignoré par Git), comme en US13."""
    dossier = RACINE / "mlruns"
    dossier.mkdir(exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{dossier / 'mlflow.db'}")
    if mlflow.get_experiment_by_name("agroprevision") is None:
        mlflow.create_experiment("agroprevision", artifact_location=(dossier / "artefacts").as_uri())
    mlflow.set_experiment("agroprevision")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--critere", action="store_true", help="calcule le critère D-45 (une seule fois)")
    args = parser.parse_args()
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    config = charger_liste_blanche()
    sha_manifeste, commit = empreinte(MANIFESTE), commit_git()
    print(f"commit {commit} ; manifeste SHA-256 {sha_manifeste}")
    SORTIES.mkdir(parents=True, exist_ok=True)

    if args.critere:
        if CRITERE.exists():
            sys.exit(f"{CRITERE.name} existe déjà : le critère D-45 ne se calcule qu'une fois.")
        debut = time.time()
        r = calculer_critere(jeu, manifeste, variables(config, "d7", "tout"))
        r |= {"commit_git": commit, "sha_manifeste": sha_manifeste, "duree_s": round(time.time() - debut)}
        CRITERE.write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(json.dumps({k: v for k, v in r.items() if k != "par_pli"}, indent=2, ensure_ascii=False))
        return

    preparer_mlflow()
    lignes, cultures = [], []
    combinaisons = [("reference_globale", "aucune"), ("reference_culture", "aucune")] + \
        [(m, c) for m in ("ridge", "lightgbm_quantile") for c in CONFIGURATIONS]
    for protocole in PROTOCOLES_US13:
        for modele, configuration in combinaisons:
            debut = time.time()
            vars_ = ["culture"] if configuration == "aucune" else variables(config, "d7", configuration)
            r = evaluer(jeu, manifeste, protocole, modele, vars_)
            m = r.par_pli
            ligne: dict = {"protocole": protocole, "modele": modele, "configuration": configuration,
                           "n_plis": len(m), "n_test_total": int(m["n_test"].sum())}
            for c in METRIQUES:
                if c in m.columns:
                    ligne[f"{c}_moy"], ligne[f"{c}_et"] = m[c].mean(), m[c].std(ddof=0)
            ligne["parametres"] = json.dumps({str(k): v for k, v in r.alphas.items()}, ensure_ascii=False)
            lignes.append(ligne)
            for culture, valeur in rmse_par_culture(r.predictions).items():
                cultures.append({"protocole": protocole, "modele": modele, "configuration": configuration,
                                 "culture": culture, "rmse": valeur})
            with mlflow.start_run(run_name=f"{modele}-{configuration}-{protocole}"):
                mlflow.set_tags({"story": "US14", "commit_git": commit, "sha_manifeste": sha_manifeste,
                                 "date_prevision": "d7", "engrais": "mediane_par_culture", "sorties": "bornees_a_0"})
                mlflow.log_params({"modele": modele, "configuration": configuration, "protocole": protocole,
                                   "n_variables": len(vars_)})
                mlflow.log_dict({"variables": vars_, "parametres_par_pli": {str(k): v for k, v in r.alphas.items()}},
                                "variables_et_parametres.json")
                for _, p in m.iterrows():
                    mlflow.log_metrics({f"{c}_pli": p[c] for c in METRIQUES if c in m.columns}, step=int(p["pli"]))
                mlflow.log_metrics({k: v for k, v in ligne.items() if k.endswith(("_moy", "_et"))})
            couv = f"  couv80 {ligne['couverture_80_moy']:.3f}" if "couverture_80_moy" in ligne else ""
            print(f"{protocole:>2} {modele:<18} {configuration:<16} RMSE {ligne['rmse_moy']:.3f} ± {ligne['rmse_et']:.3f}"
                  f"  MAE {ligne['mae_moy']:.3f}  R² {ligne['r2_moy']:.3f}{couv}  ({time.time() - debut:.0f} s)", flush=True)

    pd.DataFrame(lignes).round(4).to_csv(SORTIES / "US14_metriques.csv", index=False, lineterminator="\n")
    pd.DataFrame(cultures).round(4).to_csv(SORTIES / "US14_rmse_par_culture.csv", index=False, lineterminator="\n")
    print("écrit : docs/resultats/US14_metriques.csv et US14_rmse_par_culture.csv")


if __name__ == "__main__":
    main()
