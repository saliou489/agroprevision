"""Critère préenregistré pour decade_max_d7 (D-45, texte de docs/plan_calendrier_09-11.md).

« Retirée des modèles si, sur les plis S, son importance SHAP moyenne est inférieure à 2 % du
total ET que sa suppression ne dégrade pas le RMSE sur S de plus de 1 % ; sinon conservée.
La décision n'utilise jamais 2025. »

Mise en œuvre (une seule décision, appliquée ensuite à tous les protocoles) :
  * plis S SANS les lignes de 2023 (ensembles_de_reglage(..., protocole_evalue="D")), pour que
    l'année sèche reste un vrai hold-out du protocole D ;
  * modèle LightGBM q50 de la configuration « tout », hyperparamètres réglés dans chaque pli sur
    des plis internes, eux aussi sans 2023 ni lignes du pli testé ;
  * part SHAP = moyenne des |SHAP| de decade_max_d7 / somme des moyennes |SHAP| de toutes les
    colonnes, sur les lignes test du pli ; puis moyenne sur les 6 plis ;
  * dégradation = (RMSE moyen sans la variable − RMSE moyen avec) / RMSE moyen avec.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
import shap

from agroprevision.models.evaluation import plis_de_reglage, rmse, verifier_sans_2025
from agroprevision.models.lightgbm_quantile import GRILLE_LGBM, choisir_params, construire_lgbm
from agroprevision.models.preparation import borner_et_ordonner
from agroprevision.models.ridge import preparer_X
from agroprevision.partitions import N_PLIS, ensembles_de_reglage

VARIABLE = "decade_max_d7"
SEUIL_PART_SHAP = 0.02
SEUIL_DEGRADATION = 0.01


def decision(part_shap: float, degradation: float) -> bool:
    """True = retirer : part SHAP < 2 % ET dégradation du RMSE ≤ 1 % (les deux à la fois)."""
    return part_shap < SEUIL_PART_SHAP and degradation <= SEUIL_DEGRADATION


def part_shap(modele, X: pd.DataFrame, variable: str = VARIABLE) -> float:
    """Part de la variable dans l'importance SHAP totale (|SHAP| moyen) sur X."""
    preparation = modele[:-1]
    Z = preparation.transform(X)
    Z = Z.toarray() if hasattr(Z, "toarray") else np.asarray(Z)
    noms = list(preparation.named_steps["preparation"].get_feature_names_out())
    valeurs = np.abs(shap.TreeExplainer(modele.named_steps["lgbm"]).shap_values(Z)).mean(axis=0)
    return float(valeurs[noms.index(f"num__{variable}")] / valeurs.sum())


def calculer_critere(jeu: pd.DataFrame, manifeste: pd.DataFrame, variables: list[str],
                     cible: str = "rendement_t_ha", grille: Sequence[dict] = GRILLE_LGBM) -> dict:
    """Calcule les deux nombres du critère et la décision (une seule fois, sans 2023 ni 2025)."""
    sans = [v for v in variables if v != VARIABLE]
    plis = []
    for k in range(1, N_PLIS + 1):
        app, test = ensembles_de_reglage(manifeste, "S", k, protocole_evalue="D")   # S sans 2023
        verifier_sans_2025(jeu, app.union(test))
        reglage = plis_de_reglage(manifeste, "D", app)                              # internes, sans 2023
        ligne: dict = {"pli": k, "n_apprentissage": len(app), "n_test": len(test)}
        for nom, vars_ in (("avec", variables), ("sans", sans)):
            params = choisir_params(jeu, vars_, cible, reglage, grille)
            X_app, X_test = preparer_X(jeu.loc[app], vars_), preparer_X(jeu.loc[test], vars_)
            m = construire_lgbm(X_app, 0.5, params).fit(X_app, jeu.loc[app, cible])
            ligne[f"rmse_{nom}"] = rmse(jeu.loc[test, cible], borner_et_ordonner(m.predict(X_test)))
            ligne[f"params_{nom}"] = params
            if nom == "avec":
                ligne["part_shap"] = part_shap(m, X_test)
        plis.append(ligne)
    t = pd.DataFrame(plis)
    rmse_avec, rmse_sans = float(t["rmse_avec"].mean()), float(t["rmse_sans"].mean())
    part, degradation = float(t["part_shap"].mean()), (rmse_sans - rmse_avec) / rmse_avec
    return {"part_shap_moyenne": part, "rmse_avec": rmse_avec, "rmse_sans": rmse_sans,
            "degradation_relative": degradation, "retirer": decision(part, degradation), "par_pli": plis}
