"""US18 : SHAP sur LightGBM (exact) et sur le GRU (permutations), par pli de S (jamais T / 2025).

Usage (depuis la racine, dans Docker) :
    python scripts/run_shap.py [--lignes-par-pli 1000] [--permutations 100] [--fond 100]
Pour chaque pli de S : hyperparamètres réglés sur les plis internes (comme US14 et US15), modèles
ré-entraînés sur l'apprentissage du pli, puis explication de la sortie brute q50 sur les lignes de test.
  * LightGBM : TreeExplainer sur TOUTES les lignes de test ;
  * GRU : Shapley par permutations sur `--lignes-par-pli` lignes de test tirées (graine fixe), fond de
    `--fond` lignes tirées dans l'APPRENTISSAGE du pli ; temps par explication mesuré ;
  * contrôle de la méthode : la même estimation par permutations sur LightGBM, comparée à TreeSHAP.
Écrit dans docs/resultats/ : US18_importance_globale.csv, US18_contributions.csv, US18_exemple_top3.csv,
US18_faisabilite.json. Journalise un run MLflow par modèle, tag story = US18.
"""

import argparse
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
from agroprevision.explain import (  # noqa: E402
    importance_globale,
    joueurs_gru,
    shap_lgbm,
    shapley_permutations,
    top_k,
    verifier_explicables,
)
from agroprevision.features import COLONNES_SEQUENCE, sequences_ndvi_d7  # noqa: E402
from agroprevision.models.evaluation import plis_de_reglage, verifier_sans_2025  # noqa: E402
from agroprevision.models.gru import QuantilesGRU, choisir_params_gru  # noqa: E402
from agroprevision.models.lightgbm_quantile import QuantilesLGBM, choisir_params  # noqa: E402
from agroprevision.models.ridge import preparer_X  # noqa: E402
from agroprevision.partitions import N_PLIS, empreinte, ensembles  # noqa: E402

MANIFESTE = RACINE / "docs" / "protocoles" / "partitions.csv"
SORTIES = RACINE / "docs" / "resultats"
CIBLE = "rendement_t_ha"
GRAINE = 42


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--lignes-par-pli", type=int, default=1000)   # 1000 = toutes les lignes de test
    args.add_argument("--permutations", type=int, default=100)
    args.add_argument("--fond", type=int, default=100)
    args.add_argument("--plis", type=int, default=N_PLIS)
    a = args.parse_args()

    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").merge(
        sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], how="left", validate="one_to_one").set_index("id_obs")
    manifeste = pd.read_csv(MANIFESTE)
    tout = variables(charger_liste_blanche(), "d7", "tout")
    vars_gru = tout + COLONNES_SEQUENCE
    commit, sha = commit_git(), empreinte(MANIFESTE)
    print(f"commit {commit} ; manifeste SHA-256 {sha} ; {vars(a)}", flush=True)
    rng = np.random.default_rng(GRAINE)

    contrib_lgbm, contrib_gru, contrib_ctrl, contrib_stab, temps, controles = [], [], [], [], [], []
    for k in range(1, a.plis + 1):
        app, test = ensembles(manifeste, "S", k)
        verifier_sans_2025(jeu, app.union(test))
        verifier_explicables(jeu, app.union(test))
        reglage = plis_de_reglage(manifeste, "S", app)
        y_app = jeu.loc[app, CIBLE]

        # LightGBM : SHAP exact sur toutes les lignes de test
        X_app, X_test = preparer_X(jeu.loc[app], tout), preparer_X(jeu.loc[test], tout)
        debut = time.time()
        q50 = QuantilesLGBM(choisir_params(jeu, tout, CIBLE, reglage)).fit(X_app, y_app).modeles_[1]
        duree_fit_lgbm = time.time() - debut
        debut = time.time()
        c, base = shap_lgbm(q50, X_test)
        duree_shap_lgbm = time.time() - debut
        ecart_lgbm = float(np.max(np.abs(c.sum(axis=1).to_numpy() + base - q50.predict(X_test))))
        contrib_lgbm.append(c.assign(pli=k))

        # GRU : Shapley par permutations sur des lignes tirées, fond tiré dans l'apprentissage
        G_app, G_test = preparer_X(jeu.loc[app], vars_gru), preparer_X(jeu.loc[test], vars_gru)
        debut = time.time()
        gru = QuantilesGRU(choisir_params_gru(jeu, vars_gru, CIBLE, reglage)).fit(G_app, y_app)
        duree_fit_gru = time.time() - debut
        lignes = pd.Index(rng.choice(test.to_numpy(), size=min(a.lignes_par_pli, len(test)), replace=False))
        fond_ids = pd.Index(rng.choice(app.to_numpy(), size=min(a.fond, len(app)), replace=False))
        verifier_explicables(jeu, lignes.union(fond_ids))
        if fond_ids.intersection(test).size:
            raise ValueError("le fond doit venir de l'apprentissage seul")
        debut = time.time()
        g, base_g = shapley_permutations(lambda D: gru.sortie_brute(D)[:, 1], G_test.loc[lignes],
                                         G_app.loc[fond_ids], joueurs_gru(vars_gru), a.permutations, GRAINE + k)
        duree_shap_gru = time.time() - debut
        ecart_gru = float(np.max(np.abs(g.sum(axis=1).to_numpy() + base_g
                                        - gru.sortie_brute(G_test.loc[lignes])[:, 1])))
        contrib_gru.append(g.assign(pli=k))
        # stabilité de l'estimation : les 20 premières lignes expliquées une seconde fois, autre graine
        stab, _ = shapley_permutations(lambda D: gru.sortie_brute(D)[:, 1], G_test.loc[lignes[:20]],
                                       G_app.loc[fond_ids], joueurs_gru(vars_gru), a.permutations, GRAINE + 1000 + k)
        contrib_stab.append(pd.concat([g.loc[lignes[:20]].stack().rename("graine_1"),
                                       stab.stack().rename("graine_2")], axis=1))

        # contrôle de la méthode : permutations sur LightGBM, mêmes lignes et même fond
        debut = time.time()
        ctrl, _ = shapley_permutations(q50.predict, X_test.loc[lignes], X_app.loc[fond_ids],
                                       {v: [v] for v in tout}, a.permutations, GRAINE + k)
        duree_ctrl = time.time() - debut
        contrib_ctrl.append(ctrl.assign(pli=k))
        controles.append({"pli": k, "ecart_additivite_lgbm": ecart_lgbm, "ecart_additivite_gru": ecart_gru})
        temps.append({"pli": k, "n_test": len(test), "n_expliquees_gru": len(lignes),
                      "fit_lgbm_s": duree_fit_lgbm, "shap_lgbm_s": duree_shap_lgbm,
                      "shap_lgbm_par_ligne_ms": 1000 * duree_shap_lgbm / len(test),
                      "fit_gru_s": duree_fit_gru, "shap_gru_s": duree_shap_gru,
                      "shap_gru_par_ligne_s": duree_shap_gru / len(lignes),
                      "permutations_lgbm_par_ligne_s": duree_ctrl / len(lignes)})
        print(f"pli {k} : LightGBM {len(test)} lignes en {duree_shap_lgbm:.2f} s (ajustement {duree_fit_lgbm:.0f} s) ;"
              f" GRU {len(lignes)} lignes en {duree_shap_gru:.1f} s, soit {duree_shap_gru / len(lignes):.2f} s"
              f" par explication (ajustement {duree_fit_gru:.0f} s) ; additivité {ecart_lgbm:.1e} / {ecart_gru:.1e}",
              flush=True)

    lgbm, gru_c, ctrl = (pd.concat(x) for x in (contrib_lgbm, contrib_gru, contrib_ctrl))
    imp = {"lightgbm_treeshap": importance_globale(lgbm.drop(columns="pli")),
           "gru_permutations": importance_globale(gru_c.drop(columns="pli")),
           "lightgbm_permutations_controle": importance_globale(ctrl.drop(columns="pli"))}
    communes = [v for v in tout if v in imp["gru_permutations"].index]
    s = pd.concat(contrib_stab)
    rang = {
        "stabilite_gru_correlation_contributions_deux_graines": float(s.corr().iloc[0, 1]),
        "stabilite_gru_ecart_absolu_moyen": float((s["graine_1"] - s["graine_2"]).abs().mean()),
        "spearman_gru_lgbm_variables_communes": float(pd.concat(
            [imp["lightgbm_treeshap"][communes], imp["gru_permutations"][communes]], axis=1).corr("spearman").iloc[0, 1]),
        "n_variables_communes": len(communes),
        "spearman_controle_permutations_treeshap": float(pd.concat(
            [imp["lightgbm_treeshap"], imp["lightgbm_permutations_controle"]], axis=1).corr("spearman").iloc[0, 1]),
    }
    globale = pd.concat([s.rename("part").rename_axis("variable").reset_index().assign(methode=m, rang=range(1, len(s) + 1))
                         for m, s in imp.items()], ignore_index=True)[["methode", "rang", "variable", "part"]]

    # une prévision donnée : la première ligne GRU expliquée du pli 1, avec les deux modèles
    exemple = gru_c.index[0]
    tops = pd.concat([top_k(gru_c.drop(columns="pli").loc[exemple]).assign(modele="gru"),
                      top_k(lgbm.drop(columns="pli").loc[exemple]).assign(modele="lightgbm_quantile")])
    valeur = {v: jeu.loc[exemple, v] for v in tout}
    tops["valeur"] = [valeur.get(v, "séquence NDVI") for v in tops["variable"]]
    tops = tops.assign(id_obs=exemple, culture=jeu.loc[exemple, "culture"], y=jeu.loc[exemple, CIBLE])

    t = pd.DataFrame(temps)
    faisabilite = {"commit": commit, "sha_manifeste": sha, "parametres": vars(a), "rangs": rang,
                   "controles_additivite": controles, "temps_par_pli": t.round(4).to_dict("records"),
                   "shap_gru_par_ligne_s_moyen": float(t["shap_gru_s"].sum() / t["n_expliquees_gru"].sum()),
                   "shap_lgbm_par_ligne_ms_moyen": float(1000 * t["shap_lgbm_s"].sum() / t["n_test"].sum()),
                   "duree_totale_s": float(t[["fit_lgbm_s", "shap_lgbm_s", "fit_gru_s", "shap_gru_s"]].sum().sum())}

    SORTIES.mkdir(parents=True, exist_ok=True)
    globale.round(5).to_csv(SORTIES / "US18_importance_globale.csv", index=False, lineterminator="\n")
    pd.concat([lgbm.assign(modele="lightgbm_quantile"), gru_c.assign(modele="gru")]).round(5).to_csv(
        SORTIES / "US18_contributions.csv", index_label="id_obs", lineterminator="\n")
    tops.round(4).to_csv(SORTIES / "US18_exemple_top3.csv", index=False, lineterminator="\n")
    (SORTIES / "US18_faisabilite.json").write_text(json.dumps(faisabilite, indent=2, ensure_ascii=False) + "\n",
                                                   encoding="utf-8", newline="\n")

    mlflow.set_tracking_uri(f"sqlite:///{RACINE / 'mlruns' / 'mlflow.db'}")
    mlflow.set_experiment("agroprevision")
    for modele, methode in (("lightgbm_quantile", "lightgbm_treeshap"), ("gru", "gru_permutations")):
        with mlflow.start_run(run_name=f"{modele}-tout-S-shap"):
            mlflow.set_tags({"story": "US18", "commit_git": commit, "sha_manifeste": sha, "date_prevision": "d7",
                             "sortie_expliquee": "q50 brute (avant bornage), pas l'intervalle calibré"})
            mlflow.log_params({"modele": modele, "protocole": "S", "methode": methode} | vars(a))
            mlflow.log_dict(imp[methode].to_dict(), "importance_globale.json")
            mlflow.log_metrics({k: v for k, v in rang.items() if isinstance(v, float)}
                               | {"duree_totale_s": faisabilite["duree_totale_s"]})

    print(globale.pivot(index="variable", columns="methode", values="part").round(4)
          .sort_values("lightgbm_treeshap", ascending=False).to_string())
    print(json.dumps({"rangs": rang, "controles": controles}, indent=2))
    print(tops.to_string(index=False))
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
