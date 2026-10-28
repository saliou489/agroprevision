"""US19 : étude d'ablation selon docs/protocoles/preenregistrement_ablation.md (jamais T / 2025).

Usage (depuis la racine, dans Docker) :
    python scripts/run_ablation.py
Configurations : celles du CdC (tout, ndvi_seul, climat_pratiques) et « tout » privée d'un groupe
(sans_ndvi, sans_parcelle, sans_pratiques). LightGBM : les 6 ; GRU : celles qui gardent la séquence
NDVI. Protocoles S et D, puis ST si S et D ont pris moins de 35 minutes. Même code qu'US17
(réglage interne, graine, CQR) : seules les colonnes changent. « tout » est repris d'US17.
Écrit dans docs/resultats/ : US19_predictions_hors_pli.csv (avant le résumé), US19_ablation.csv
(Δ relatif au modèle complet, IC 95 % par bootstrap apparié par parcelle), US19_ablation_par_culture.csv.
Un run MLflow par exécution, tag story = US19.
"""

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

from agroprevision.dataset import charger_liste_blanche, configurations_ablation  # noqa: E402
from agroprevision.features import COLONNES_SEQUENCE, sequences_ndvi_d7  # noqa: E402
from agroprevision.models.comparaison import gain_relatif_bootstrap  # noqa: E402
from agroprevision.models.evaluation import evaluer, rmse  # noqa: E402
from agroprevision.models.lightgbm_quantile import couverture  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
MODELES = ("lightgbm_quantile", "gru")
GRU_APPLICABLE = ("tout", "ndvi_seul", "sans_parcelle", "sans_pratiques")   # gardent la séquence NDVI
LIMITE_ST_S = 35 * 60


def lecture(delta: float, bas: float, haut: float) -> str:
    """Règle de lecture préenregistrée (§7.3)."""
    if bas > 0:
        return "apport net du ou des groupes retirés"
    if haut < 0:
        return "le retrait améliore"
    return "effet non distinguable"


def main() -> None:
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").merge(
        sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], how="left", validate="one_to_one").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    parcelle = manifeste.set_index("id_obs")["parcelle_id"]
    configurations = configurations_ablation(charger_liste_blanche())
    commit, sha = commit_git(), empreinte(MANIFESTE)
    print(f"commit {commit} ; manifeste SHA-256 {sha}", flush=True)
    mlflow.set_tracking_uri(f"sqlite:///{RACINE / 'mlruns' / 'mlflow.db'}")
    mlflow.set_experiment("agroprevision")

    us17 = pd.read_csv(SORTIES / "US17_predictions_calibrees.csv")
    predictions = {(m, "tout", p): g.set_index("id_obs") for (m, p), g in us17.groupby(["modele", "protocole"])}
    durees: dict[tuple, float] = {}

    def executer(protocoles: tuple[str, ...]) -> None:
        for protocole in protocoles:
            for modele in MODELES:
                for nom, vars_ in configurations.items():
                    if nom == "tout" or (modele == "gru" and nom not in GRU_APPLICABLE):
                        continue
                    debut = time.time()
                    v = vars_ + COLONNES_SEQUENCE if modele == "gru" else vars_
                    r = evaluer(jeu, manifeste, protocole, modele, v, calibration=True)
                    durees[(modele, nom, protocole)] = time.time() - debut
                    p = r.predictions.set_index("id_obs").round(4)          # même arrondi que US17
                    predictions[(modele, nom, protocole)] = p
                    with mlflow.start_run(run_name=f"{modele}-{nom}-{protocole}-ablation"):
                        mlflow.set_tags({"story": "US19", "commit_git": commit, "sha_manifeste": sha,
                                         "date_prevision": "d7", "regle": "preenregistrement_ablation.md"})
                        mlflow.log_params({"modele": modele, "configuration": nom, "protocole": protocole,
                                           "n_variables": len(vars_)})
                        mlflow.log_dict({"variables": vars_, "parametres_par_pli": {str(k): x for k, x in r.alphas.items()}},
                                        "configuration.json")
                        mlflow.log_metrics({"rmse_regroupe": rmse(p["y"], p["prediction"]),
                                            "couverture_calibree": couverture(p["y"], p["q10_cal"], p["q90_cal"])})
                    print(f"{protocole:>2} {modele:<18} {nom:<17} RMSE {rmse(p['y'], p['prediction']):.4f}"
                          f"  couv. cal. {couverture(p['y'], p['q10_cal'], p['q90_cal']):.3f}"
                          f"  ({durees[(modele, nom, protocole)]:.0f} s)", flush=True)

    executer(("S", "D"))
    duree_sd = sum(durees.values())
    faire_st = duree_sd < LIMITE_ST_S
    print(f"S et D : {duree_sd / 60:.1f} min -> ST {'fait' if faire_st else 'NON fait (règle §5)'}", flush=True)
    if faire_st:
        executer(("ST",))

    # prédictions écrites AVANT le résumé : un échec du résumé ne fait pas perdre le calcul
    pd.concat([p.reset_index().assign(modele=m, configuration=n, protocole=pr)
               for (m, n, pr), p in predictions.items() if n != "tout"], ignore_index=True).to_csv(
        SORTIES / "US19_predictions_hors_pli.csv", index=False, lineterminator="\n")
    lignes, cultures = [], []
    for (modele, nom, protocole), p in sorted(predictions.items()):
        if protocole not in ("S", "D", "ST") or (nom != "tout" and (modele, "tout", protocole) not in predictions):
            continue
        ref = predictions[(modele, "tout", protocole)]
        if nom != "tout" and not p.index.sort_values().equals(ref.index.sort_values()):
            raise ValueError("configuration et modèle complet sur des lignes de test différentes")
        ligne = {"modele": modele, "configuration": nom, "protocole": protocole, "n_test": len(p),
                 "n_variables": len(configurations[nom]), "rmse": rmse(p["y"], p["prediction"]),
                 "couverture_80_cal": couverture(p["y"], p["q10_cal"], p["q90_cal"]),
                 "largeur_80_cal": float(np.mean(p["q90_cal"] - p["q10_cal"])),
                 "duree_s": round(durees[(modele, nom, protocole)]) if (modele, nom, protocole) in durees else None}
        if nom != "tout":
            g = gain_relatif_bootstrap(p, ref, parcelle)          # gain = 1 − RMSE_config / RMSE_tout
            delta, bas, haut = -g["gain_pct"], -g["ic95_haut_pct"], -g["ic95_bas_pct"]
            ligne |= {"delta_pct": delta, "ic95_bas_pct": bas, "ic95_haut_pct": haut,
                      "lecture": lecture(delta, bas, haut), "n_grappes": g["n_grappes"]}
        lignes.append(ligne)
        for culture, c in p.groupby("culture"):
            cultures.append({"modele": modele, "configuration": nom, "protocole": protocole, "culture": culture,
                             "n_test": len(c), "rmse": rmse(c["y"], c["prediction"])})
    t = pd.DataFrame(lignes)
    t.round(4).to_csv(SORTIES / "US19_ablation.csv", index=False, lineterminator="\n")
    pd.DataFrame(cultures).round(4).to_csv(SORTIES / "US19_ablation_par_culture.csv", index=False, lineterminator="\n")
    print(t.round(4).to_string(index=False))
    print(f"durée totale : {sum(durees.values()) / 60:.1f} min")


if __name__ == "__main__":
    main()
