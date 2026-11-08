"""US17 : calibration conforme (CQR) selon docs/protocoles/preenregistrement_calibration.md (jamais T / 2025).

Usage (depuis la racine, dans Docker) :
    python scripts/run_calibration.py
LightGBM quantile sur R, S, ST et D ; GRU sur S et D (préenregistrement), et sur ST pour savoir s'il
est candidat à la règle de choix (docs/protocoles/preenregistrement_choix_modele.md). Les modèles
sont ré-entraînés à l'identique d'US14 et US15 (graine fixe), puis calibrés sur les plis internes.
Écrit dans docs/resultats/ :
  US17_calibration_par_pli.csv      Q, lignes de calibration, couverture et largeur avant / après
  US17_calibration_par_culture.csv  idem par protocole et par culture (prédictions regroupées)
  US17_predictions_calibrees.csv    prédictions hors pli avec [q10 ; q90] brut et calibré
  US17_choix_modele.json            application mécanique de la règle préenregistrée
Journalise un run MLflow par (modèle, protocole), tag story = US17.
"""

import json
import sys
import time
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from run_gru import commit_git  # noqa: E402

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.features import COLONNES_SEQUENCE, sequences_ndvi_d7  # noqa: E402
from agroprevision.models.choix import choisir_modele  # noqa: E402
from agroprevision.models.evaluation import evaluer, rmse  # noqa: E402
from agroprevision.models.lightgbm_quantile import couverture  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
EXECUTIONS = [("lightgbm_quantile", p) for p in ("R", "S", "ST", "D")] + [("gru", p) for p in ("S", "D", "ST")]
LIMITE_GRU_S = 40 * 60


def par_culture(p: pd.DataFrame) -> list[dict]:
    lignes = []
    for culture, g in [("toutes", p), *p.groupby("culture")]:
        y = g["y"].to_numpy()
        lignes.append({"culture": culture, "n_test": len(g),
                       "couverture_brute": couverture(y, g["q10"], g["q90"]),
                       "couverture_calibree": couverture(y, g["q10_cal"], g["q90_cal"]),
                       "largeur_brute": float(np.mean(g["q90"] - g["q10"])),
                       "largeur_calibree": float(np.mean(g["q90_cal"] - g["q10_cal"]))})
    return lignes


def main() -> None:
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").merge(
        sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], how="left", validate="one_to_one").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    tout = variables(charger_liste_blanche(), "d7", "tout")
    commit, sha = commit_git(), empreinte(MANIFESTE)
    print(f"commit {commit} ; manifeste SHA-256 {sha}", flush=True)
    dossier = RACINE / "mlruns"
    mlflow.set_tracking_uri(f"sqlite:///{dossier / 'mlflow.db'}")
    mlflow.set_experiment("agroprevision")

    plis, cultures, predictions = [], [], []
    for modele, protocole in EXECUTIONS:
        debut = time.time()
        vars_ = tout + COLONNES_SEQUENCE if modele == "gru" else tout
        r = evaluer(jeu, manifeste, protocole, modele, vars_, calibration=True)
        duree = time.time() - debut
        m = r.par_pli.assign(modele=modele, protocole=protocole, duree_s=round(duree))
        plis.append(m)
        p = r.predictions.assign(modele=modele, protocole=protocole)
        predictions.append(p)
        cultures += [{"protocole": protocole, "modele": modele} | c for c in par_culture(p)]
        with mlflow.start_run(run_name=f"{modele}-tout-{protocole}-cqr"):
            mlflow.set_tags({"story": "US17", "commit_git": commit, "sha_manifeste": sha, "date_prevision": "d7",
                             "calibration": "CQR marginale, preenregistrement_calibration.md"})
            mlflow.log_params({"modele": modele, "configuration": "tout", "protocole": protocole, "niveau": 0.8})
            mlflow.log_dict({"Q_par_pli": {str(k): float(q) for k, q in zip(m["pli"], m["Q"])},
                             "n_calibration_par_pli": {str(k): int(n) for k, n in zip(m["pli"], m["n_calibration"])},
                             "parametres_par_pli": {str(k): v for k, v in r.alphas.items()}}, "calibration.json")
            mlflow.log_metrics({"couverture_brute": couverture(p["y"], p["q10"], p["q90"]),
                                "couverture_calibree": couverture(p["y"], p["q10_cal"], p["q90_cal"]),
                                "rmse_regroupe": rmse(p["y"], p["prediction"])})
        print(f"{protocole:>2} {modele:<18} RMSE {rmse(p['y'], p['prediction']):.4f}  couv. brute "
              f"{couverture(p['y'], p['q10'], p['q90']):.3f} -> calibrée {couverture(p['y'], p['q10_cal'], p['q90_cal']):.3f}"
              f"  Q {m['Q'].round(3).tolist()}  n_cal {m['n_calibration'].tolist()}  ({duree:.0f} s)", flush=True)
        if modele == "gru" and protocole == "ST" and duree > LIMITE_GRU_S:
            print("ATTENTION : GRU sur ST au-delà de 40 minutes (consigne 10)", flush=True)

    SORTIES.mkdir(parents=True, exist_ok=True)
    colonnes = ["protocole", "modele", "pli", "n_apprentissage", "n_test", "n_calibration", "Q",
                "couverture_80", "couverture_80_cal", "largeur_80", "largeur_80_cal", "rmse", "duree_s"]
    pd.concat(plis, ignore_index=True)[colonnes].round(4).to_csv(
        SORTIES / "US17_calibration_par_pli.csv", index=False, lineterminator="\n")
    pd.DataFrame(cultures).round(4).to_csv(SORTIES / "US17_calibration_par_culture.csv", index=False, lineterminator="\n")
    toutes = pd.concat(predictions, ignore_index=True)
    toutes.round(4).to_csv(SORTIES / "US17_predictions_calibrees.csv", index=False, lineterminator="\n")

    # règle de choix préenregistrée : RMSE regroupés (Ridge depuis US16, recalcul inutile), couverture calibrée sur S
    us16 = pd.read_csv(SORTIES / "US16_comparaison.csv")
    us16 = us16[(us16["culture"] == "toutes") & us16["protocole"].isin(["S", "D", "ST"])]
    rmse_choix = {"ridge": {r["protocole"]: r["rmse"] for _, r in us16[us16["modele"] == "ridge"].iterrows()}}
    couverture_s = {}
    for modele in ("lightgbm_quantile", "gru"):
        g = toutes[toutes["modele"] == modele]
        rmse_choix[modele] = {p: rmse(h["y"], h["prediction"]) for p, h in g.groupby("protocole") if p in ("S", "D", "ST")}
        s = g[g["protocole"] == "S"]
        couverture_s[modele] = couverture(s["y"], s["q10_cal"], s["q90_cal"])
    regle = RACINE / "docs" / "protocoles" / "preenregistrement_choix_modele.md"
    choix = choisir_modele(rmse_choix, couverture_s) | {"rmse": rmse_choix, "couverture_calibree_S": couverture_s,
                                                       "regle": "docs/protocoles/preenregistrement_choix_modele.md",
                                                       "sha_regle": empreinte(regle)}
    (SORTIES / "US17_choix_modele.json").write_text(json.dumps(choix, indent=2, ensure_ascii=False) + "\n",
                                                     encoding="utf-8", newline="\n")
    print(json.dumps(choix, indent=2, ensure_ascii=False))
    print(pd.DataFrame(cultures).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
