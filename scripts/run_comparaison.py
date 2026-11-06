"""US16 : tableau comparatif complet sur R, D, S et ST (protocole T scellé, jamais exécuté ici).

Usage (depuis la racine, dans Docker, après scripts/run_gru.py) :
    python scripts/run_comparaison.py
Réutilise les prédictions hors pli d'US15 (Ridge, LightGBM et GRU « tout » sur S et D) ; ne
ré-entraîne que ce qui manque : les deux références (rapides), Ridge et LightGBM « tout » sur R et
ST (graine fixe : leurs RMSE doivent retrouver ceux d'US14), et, pour VAL-05, Ridge et LightGBM sur
la série complète (jeu rétrospectif). Écrit dans docs/resultats/ :
  US16_comparaison.csv              modèle × protocole × culture × métriques (T : « scellé »)
  US16_predictions_hors_pli.csv     toutes les prédictions hors pli à d7
  US16_gain_reference.csv           gain relatif en RMSE sur la référence, IC 95 % par grappes
  US16_agregats_production.csv      MET-06 : médiane sommée contre estimateurs de moyenne (S, D)
  US16_val05_d7_contre_complet.csv  VAL-05 : d1-7 contre série complète
"""

import json
import sys
import time
from pathlib import Path

import mlflow
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from etiqueter_retrospectif import etiqueter  # noqa: E402
from run_gru import commit_git  # noqa: E402

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.models.comparaison import gain_relatif_bootstrap, metriques, moyenne_des_quantiles  # noqa: E402
from agroprevision.models.evaluation import erreur_production_cooperative, evaluer  # noqa: E402
from agroprevision.partitions import empreinte  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
PROTOCOLES = ("R", "D", "S", "ST")
MODELES = ("reference_culture", "reference_departement_culture", "ridge", "lightgbm_quantile", "gru")
REFERENCES = ("reference_departement_culture", "reference_culture")
SCELLE = "scellé jusqu'à l'évaluation finale"
GRU_ABSENT = "non évalué (décision de Saliou : GRU sur S et D seulement)"


def predictions_d7(jeu: pd.DataFrame, manifeste: pd.DataFrame, tout: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Prédictions hors pli de tous les modèles, et métriques moyennes par pli (comme US13 à US15)."""
    us15 = pd.read_csv(SORTIES / "US15_predictions_hors_pli.csv")
    plis_us15 = pd.read_csv(SORTIES / "US15_metriques.csv")
    us14 = pd.read_csv(SORTIES / "US14_metriques.csv")
    predictions, par_pli = [us15], []
    for _, ligne in plis_us15.iterrows():
        par_pli.append({"protocole": ligne["protocole"], "modele": ligne["modele"], "rmse_moy_plis": ligne["rmse_moy"],
                        "rmse_et_plis": ligne["rmse_et"], "source": "US15 (réutilisé)"})
    for protocole in PROTOCOLES:
        for modele in MODELES:
            if modele == "gru" or (modele in ("ridge", "lightgbm_quantile") and protocole in ("S", "D")):
                continue                                       # déjà dans US15, ou GRU absent de R et ST
            debut = time.time()
            r = evaluer(jeu, manifeste, protocole, modele, ["culture"] if modele in REFERENCES else tout)
            predictions.append(r.predictions.assign(protocole=protocole, modele=modele))
            par_pli.append({"protocole": protocole, "modele": modele, "rmse_moy_plis": r.par_pli["rmse"].mean(),
                            "rmse_et_plis": r.par_pli["rmse"].std(ddof=0), "source": "recalculé (US16)"})
            ref14 = us14[(us14["protocole"] == protocole) & (us14["modele"] == modele) & (us14["configuration"] == "tout")]
            controle = f"  (US14 : {ref14['rmse_moy'].iloc[0]:.4f})" if len(ref14) else ""
            print(f"{protocole:>2} {modele:<30} RMSE moyen des plis {r.par_pli['rmse'].mean():.4f}{controle}"
                  f"  ({time.time() - debut:.0f} s)", flush=True)
    return pd.concat(predictions, ignore_index=True), pd.DataFrame(par_pli)


def tableau(predictions: pd.DataFrame, par_pli: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par modèle × protocole × culture (« toutes » = toutes cultures), T et GRU absents signalés."""
    lignes = []
    for modele in MODELES:
        for protocole in PROTOCOLES + ("T",):
            if protocole == "T" or (modele == "gru" and protocole in ("R", "ST")):
                lignes.append({"modele": modele, "protocole": protocole, "culture": "toutes",
                               "statut": SCELLE if protocole == "T" else GRU_ABSENT})
                continue
            p = predictions[(predictions["modele"] == modele) & (predictions["protocole"] == protocole)]
            pp = par_pli[(par_pli["modele"] == modele) & (par_pli["protocole"] == protocole)].iloc[0]
            for culture, g in [("toutes", p), *p.groupby("culture")]:
                lignes.append({"modele": modele, "protocole": protocole, "culture": culture, "statut": "évalué"}
                              | metriques(g)
                              | ({"rmse_moy_plis": pp["rmse_moy_plis"], "rmse_et_plis": pp["rmse_et_plis"],
                                  "source": pp["source"]} if culture == "toutes" else {}))
    return pd.DataFrame(lignes)


def gains(predictions: pd.DataFrame, grappes: dict[str, pd.Series]) -> pd.DataFrame:
    lignes = []
    for (protocole, modele), p in predictions.groupby(["protocole", "modele"], sort=False):
        if modele in REFERENCES:
            continue
        for reference in REFERENCES:
            ref = predictions[(predictions["protocole"] == protocole) & (predictions["modele"] == reference)]
            for nom, g in grappes.items():
                lignes.append({"protocole": protocole, "modele": modele, "reference": reference, "grappes": nom}
                              | gain_relatif_bootstrap(p.set_index("id_obs"), ref.set_index("id_obs"), g))
    return pd.DataFrame(lignes)


def agregats(predictions: pd.DataFrame, parcelles: pd.DataFrame) -> pd.DataFrame:
    """MET-06 sur S et D : production totale par (coopérative, campagne) selon l'estimateur sommé."""
    d = predictions[predictions["protocole"].isin(["S", "D"]) & predictions["modele"].isin(
        ["ridge", "lightgbm_quantile", "gru"])].merge(parcelles, on="id_obs", validate="many_to_one")
    if (d["annee"] == 2025).any():
        raise ValueError("2025 ne doit pas apparaître avant l'évaluation finale")
    lignes = []
    for (protocole, modele), g in d.groupby(["protocole", "modele"], sort=False):
        estimateurs = {"ridge": {"moyenne (Ridge, perte quadratique)": g["prediction"]}}.get(modele) or {
            "mediane sommee (q50)": g["prediction"], "moyenne des quantiles (q10+q50+q90)/3": moyenne_des_quantiles(g)}
        for nom, prevision in estimateurs.items():
            e = erreur_production_cooperative(g.assign(prediction=prevision))
            lignes.append({"protocole": protocole, "modele": modele, "estimateur": nom,
                           "n_cooperatives_campagnes": len(e),
                           "erreur_totale_pct": 100 * (e["prevue_t"].sum() - e["reelle_t"].sum()) / e["reelle_t"].sum(),
                           "erreur_absolue_moyenne_pct": e["erreur_pct"].abs().mean(),
                           "erreur_absolue_mediane_pct": e["erreur_pct"].abs().median(),
                           "part_sous_estimees_pct": 100 * (e["erreur_t"] < 0).mean()})
    return pd.DataFrame(lignes)


def val05(manifeste: pd.DataFrame, config: dict, d7: pd.DataFrame) -> pd.DataFrame:
    """VAL-05 : Ridge et LightGBM « tout » sur la série complète (rétrospectif), comparés à d1-7."""
    retro = pd.read_csv(RACINE / "data" / "features" / "jeu_retrospectif.csv").set_index("id_obs")
    vars_retro = variables(config, "retro_complet", "tout")
    commit, sha = commit_git(), empreinte(MANIFESTE)
    lignes = []
    for protocole in PROTOCOLES:
        for modele in ("ridge", "lightgbm_quantile"):
            debut = time.time()
            r = evaluer(retro, manifeste, protocole, modele, vars_retro)
            m7 = metriques(d7[(d7["modele"] == modele) & (d7["protocole"] == protocole)])
            mc = metriques(r.predictions)
            lignes.append({"protocole": protocole, "modele": modele, "rmse_d7": m7["rmse"], "rmse_complet": mc["rmse"],
                           "mae_d7": m7["mae"], "mae_complet": mc["mae"], "r2_d7": m7["r2"], "r2_complet": mc["r2"],
                           "rmse_moy_plis_complet": r.par_pli["rmse"].mean(),
                           "ecart_rmse_pct": 100 * (mc["rmse"] - m7["rmse"]) / m7["rmse"]})
            with mlflow.start_run(run_name=f"{modele}-tout-{protocole}-retro_complet"):
                mlflow.set_tags({"story": "US16", "exigence": "VAL-05", "commit_git": commit, "sha_manifeste": sha,
                                 "date_prevision": "retro_complet (analyse rétrospective, pas une prévision)"})
                mlflow.log_params({"modele": modele, "configuration": "tout", "protocole": protocole,
                                   "n_variables": len(vars_retro)})
                mlflow.log_dict({"variables": vars_retro, "parametres_par_pli": {str(k): v for k, v in r.alphas.items()}},
                                "variables_et_parametres.json")
                mlflow.log_metrics({"rmse_complet": mc["rmse"], "mae_complet": mc["mae"], "r2_complet": mc["r2"]})
            print(f"VAL-05 {protocole:>2} {modele:<18} RMSE d7 {m7['rmse']:.4f}  complet {mc['rmse']:.4f}"
                  f"  ({time.time() - debut:.0f} s)", flush=True)
    return pd.DataFrame(lignes)


def main() -> None:
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    config = charger_liste_blanche()
    tout = variables(config, "d7", "tout")
    print(f"commit {commit_git()} ; manifeste SHA-256 {empreinte(MANIFESTE)}")
    dossier = RACINE / "mlruns"
    dossier.mkdir(exist_ok=True)
    mlflow.set_tracking_uri(f"sqlite:///{dossier / 'mlflow.db'}")
    mlflow.set_experiment("agroprevision")

    predictions, par_pli = predictions_d7(jeu, manifeste, tout)
    if not predictions.groupby(["protocole", "modele"])["id_obs"].apply(lambda s: s.is_unique).all():
        raise ValueError("une observation apparaît deux fois dans le test d'un protocole")
    predictions.round(4).to_csv(SORTIES / "US16_predictions_hors_pli.csv", index=False, lineterminator="\n")
    t = tableau(predictions, par_pli)
    t.round(4).to_csv(SORTIES / "US16_comparaison.csv", index=False, lineterminator="\n")
    print(t[t["culture"] == "toutes"][["modele", "protocole", "statut", "rmse", "rmse_moy_plis", "mae", "r2",
                                       "rmse_relatif_pct", "couverture_80"]].round(4).to_string(index=False))

    grappes = {"parcelle": jeu["parcelle_id"], "departement": manifeste.set_index("id_obs")["departement"]}
    g = gains(predictions, grappes)
    g.round(2).to_csv(SORTIES / "US16_gain_reference.csv", index=False, lineterminator="\n")
    print(g.round(2).to_string(index=False))

    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv",
                            usecols=["id_obs", "cooperative", "annee", "surface_ha"])
    a = agregats(predictions, parcelles)
    a.round(3).to_csv(SORTIES / "US16_agregats_production.csv", index=False, lineterminator="\n")
    print(a.round(3).to_string(index=False))

    v = val05(manifeste, config, predictions)
    etiqueter(v.round(4)).to_csv(SORTIES / "US16_val05_d7_contre_complet.csv", index=False, lineterminator="\n")
    print(v.round(4).to_string(index=False))
    print("écrit : docs/resultats/US16_*.csv ; paramètres :",
          json.dumps({"protocoles": PROTOCOLES, "T": SCELLE}, ensure_ascii=False))


if __name__ == "__main__":
    main()
