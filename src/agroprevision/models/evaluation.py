"""Évaluation des modèles sur les protocoles préenregistrés S, R, ST et D (US13, D-03).

Règles appliquées ici, et pourquoi :
  * Le protocole T (test final 2025) est REFUSÉ : 2025 ne sert ni à régler, ni à choisir, ni à
    regarder des scores avant l'évaluation finale. Toute ligne de 2025 lève une erreur.
  * alpha est choisi par une validation croisée INTERNE (décision D-44) : les plis de réglage
    viennent de ensembles_de_reglage (sans 2023 si le protocole évalué est D), puis sont
    restreints aux lignes d'apprentissage du pli évalué. Le test évalué ne sert donc jamais
    à choisir alpha : sinon le score serait optimiste.
  * Seules les lignes à rendement exploitable sont utilisées (le manifeste exclut déjà les autres).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from agroprevision.models.calibration import calibrer, intervalle_calibre
from agroprevision.models.lightgbm_quantile import (
    GRILLE_LGBM,
    QUANTILES,
    QuantilesLGBM,
    choisir_params,
    couverture,
    pinball,
)
from agroprevision.models.preparation import borner_et_ordonner
from agroprevision.models.references import ReferenceCulture, ReferenceDepartementCulture, ReferenceGlobale
from agroprevision.models.ridge import GRILLE_ALPHA, construire_ridge, preparer_X
from agroprevision.partitions import ANNEE_TEST_FINAL, N_PLIS, ensembles, ensembles_de_reglage

PROTOCOLES_US13 = ("S", "R", "ST", "D")
# Plis utilisés pour régler alpha selon le protocole évalué : la validation aléatoire R se règle
# sur des plis aléatoires (c'est la démarche « naïve » qu'on veut mesurer), les autres sur S.
PROTOCOLE_REGLAGE = {"S": "S", "R": "R", "ST": "S", "D": "S"}
MODELES = ("reference_globale", "reference_culture", "reference_departement_culture", "ridge",
           "lightgbm_quantile", "gru")


def plis_du_protocole(protocole: str) -> list[int | None]:
    """D a un seul découpage (2022 + 2024 -> 2023) ; S, R et ST ont 6 plis."""
    if protocole not in PROTOCOLES_US13:
        raise ValueError(f"protocole {protocole} interdit en US13 (2025 réservé au test final)")
    return [None] if protocole == "D" else list(range(1, N_PLIS + 1))


def verifier_sans_2025(jeu: pd.DataFrame, ids: pd.Index) -> None:
    """Garde-fou : aucune ligne de 2025 ne doit entrer dans l'apprentissage, le réglage ou le score."""
    if (jeu.loc[ids, "annee"] == ANNEE_TEST_FINAL).any():
        raise ValueError("ligne de 2025 détectée : le test final ne doit pas être utilisé en US13")


def plis_de_reglage(manifeste: pd.DataFrame, protocole: str,
                    apprentissage: pd.Index) -> list[tuple[pd.Index, pd.Index]]:
    """Plis internes pour choisir alpha, entièrement contenus dans l'apprentissage du pli évalué."""
    plis = []
    for j in range(1, N_PLIS + 1):
        app, val = ensembles_de_reglage(manifeste, PROTOCOLE_REGLAGE[protocole], j, protocole_evalue=protocole)
        app, val = app.intersection(apprentissage), val.intersection(apprentissage)
        if len(app) and len(val):
            plis.append((app, val))
    return plis


def rmse(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(p)) ** 2)))


def mae(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(p))))


def r2(y: np.ndarray, p: np.ndarray) -> float:
    y, p = np.asarray(y), np.asarray(p)
    return float(1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2))


def choisir_alpha(jeu: pd.DataFrame, variables: list[str], cible: str,
                  plis: list[tuple[pd.Index, pd.Index]], grille: Sequence[float] = GRILLE_ALPHA) -> float:
    """alpha qui minimise le RMSE moyen sur les plis internes (le plus petit en cas d'égalité)."""
    if not plis:
        raise ValueError("aucun pli de réglage disponible")
    scores = []
    for alpha in grille:
        erreurs = []
        for app, val in plis:
            modele = construire_ridge(preparer_X(jeu.loc[app], variables), alpha)
            modele.fit(preparer_X(jeu.loc[app], variables), jeu.loc[app, cible])
            erreurs.append(rmse(jeu.loc[val, cible], modele.predict(preparer_X(jeu.loc[val], variables))))
        scores.append(float(np.mean(erreurs)))
    return float(grille[int(np.argmin(scores))])


@dataclass
class Resultat:
    """Métriques par pli et prédictions hors pli d'un (modèle, configuration, protocole)."""

    par_pli: pd.DataFrame
    predictions: pd.DataFrame
    alphas: dict = field(default_factory=dict)


def evaluer(jeu: pd.DataFrame, manifeste: pd.DataFrame, protocole: str, modele: str,
            variables: list[str], cible: str = "rendement_t_ha",
            grille: Sequence[float] = GRILLE_ALPHA, grille_lgbm: Sequence[dict] = GRILLE_LGBM,
            grille_gru: Sequence[dict] | None = None, calibration: bool = False) -> Resultat:
    """Entraîne et score un modèle sur chaque pli du protocole (jeu indexé par id_obs).

    Toutes les sorties sont bornées à 0 (décision du 27/10) ; pour LightGBM, les quantiles sont
    en plus triés (q10 <= q50 <= q90) et la prévision centrale est q50.
    calibration=True (US17, modèles quantiles seulement) : CQR selon le préenregistrement, Q calculé
    sur les plis de réglage internes à l'apprentissage du pli (models/calibration.py).
    """
    if calibration and modele not in ("lightgbm_quantile", "gru"):
        raise ValueError("la calibration conforme ne s'applique qu'aux modèles quantiles")
    fabriques: dict[str, Callable] = {"reference_globale": ReferenceGlobale, "reference_culture": ReferenceCulture,
                                      "reference_departement_culture": ReferenceDepartementCulture}
    # le département ne vient que du manifeste, et ne sert qu'à la référence département × culture
    departement = manifeste.set_index("id_obs")["departement"]
    lignes: list[dict] = []
    predictions: list[pd.DataFrame] = []
    alphas: dict[int | None, float | dict] = {}   # alpha (Ridge) ou hyperparamètres (LightGBM) par pli
    for pli in plis_du_protocole(protocole):
        app, test = ensembles(manifeste, protocole, pli)
        verifier_sans_2025(jeu, app.union(test))
        Q, niveau, cqr = None, None, None
        if modele in ("ridge", "lightgbm_quantile", "gru"):
            reglage = plis_de_reglage(manifeste, protocole, app)
            for a, v in reglage:
                verifier_sans_2025(jeu, a.union(v))
            X_app, X_test = preparer_X(jeu.loc[app], variables), preparer_X(jeu.loc[test], variables)
            if modele == "ridge":
                alpha = choisir_alpha(jeu, variables, cible, reglage, grille)
                alphas[pli] = alpha
                p = borner_et_ordonner(construire_ridge(X_app, alpha).fit(X_app, jeu.loc[app, cible]).predict(X_test))
            elif modele == "lightgbm_quantile":
                params = choisir_params(jeu, variables, cible, reglage, grille_lgbm)
                alphas[pli] = params
                Q = QuantilesLGBM(params).fit(X_app, jeu.loc[app, cible]).predict(X_test)
                p = Q[:, QUANTILES.index(0.5)]
                if calibration:
                    cqr = calibrer(jeu, variables, cible, reglage, lambda: QuantilesLGBM(params))
            else:
                # import local : torch n'est chargé que si le GRU est demandé
                from agroprevision.models.gru import GRILLE_GRU, QuantilesGRU, choisir_params_gru
                params = choisir_params_gru(jeu, variables, cible, reglage, grille_gru or GRILLE_GRU)
                alphas[pli] = params
                Q = QuantilesGRU(params).fit(X_app, jeu.loc[app, cible]).predict(X_test)
                p = Q[:, QUANTILES.index(0.5)]
                if calibration:
                    cqr = calibrer(jeu, variables, cible, reglage, lambda: QuantilesGRU(params))
        elif modele in fabriques:
            X_app = jeu.loc[app].assign(departement=departement.loc[app])
            X_test = jeu.loc[test].assign(departement=departement.loc[test])
            ref = fabriques[modele]().fit(X_app, jeu.loc[app, cible])
            p = borner_et_ordonner(ref.predict(X_test).to_numpy())
            if isinstance(ref, ReferenceDepartementCulture):
                niveau = ref.niveau(X_test).to_numpy()
        else:
            raise ValueError(f"modèle inconnu : {modele}")
        y = jeu.loc[test, cible].to_numpy()
        ligne = {"pli": pli if pli is not None else 0, "n_apprentissage": len(app), "n_test": len(test),
                 "rmse": rmse(y, p), "mae": mae(y, p), "r2": r2(y, p)}
        pred = pd.DataFrame({"id_obs": test, "pli": pli if pli is not None else 0,
                             "culture": jeu.loc[test, "culture"].to_numpy(), "y": y, "prediction": p})
        if niveau is not None:          # repli compté : lignes de test sans couple (département, culture) appris
            ligne["n_repli"] = int((niveau != "couple").sum())
            ligne["pct_repli"] = 100 * ligne["n_repli"] / len(test)
            pred["niveau_reference"] = niveau
        if Q is not None:
            ligne |= metriques_quantiles(y, Q)
            pred["q10"], pred["q90"] = Q[:, 0], Q[:, -1]
        if Q is not None and cqr is not None:
            correction, ids_cal = cqr
            if ids_cal.intersection(test).size or (jeu.loc[ids_cal, "annee"] == ANNEE_TEST_FINAL).any():
                raise ValueError("calibration sur le test évalué ou sur 2025")
            bas, haut = intervalle_calibre(Q[:, 0], Q[:, -1], correction)
            pred["q10_cal"], pred["q90_cal"] = bas, haut
            ligne |= {"Q": correction, "n_calibration": len(ids_cal),
                      "couverture_80_cal": couverture(y, bas, haut), "largeur_80_cal": float(np.mean(haut - bas))}
        lignes.append(ligne)
        predictions.append(pred)
    return Resultat(pd.DataFrame(lignes), pd.concat(predictions, ignore_index=True), alphas)


def metriques_quantiles(y: np.ndarray, Q: np.ndarray) -> dict:
    """Pinball par quantile, couverture BRUTE de [q10 ; q90] (cible 80 %) et largeur moyenne."""
    m = {f"pinball_q{int(round(a * 100))}": pinball(y, Q[:, i], a) for i, a in enumerate(QUANTILES)}
    m["couverture_80"] = couverture(y, Q[:, 0], Q[:, -1])
    m["largeur_80"] = float(np.mean(Q[:, -1] - Q[:, 0]))
    return m


def erreur_production_cooperative(predictions: pd.DataFrame) -> pd.DataFrame:
    """MET-06 : erreur sur la production totale par coopérative et par campagne (fonction pure).

    Entrée : une ligne par parcelle × campagne avec cooperative, annee, surface_ha, y (rendement
    observé, t/ha) et prediction (q50, t/ha). Production = somme(rendement × surface), en tonnes.
    Sortie : une ligne par (cooperative, annee) avec la production réelle, prévue, l'erreur en
    tonnes (prévue − réelle) et en % de la production réelle.
    """
    d = predictions.assign(reelle_t=predictions["y"] * predictions["surface_ha"],
                           prevue_t=predictions["prediction"] * predictions["surface_ha"])
    g = d.groupby(["cooperative", "annee"], as_index=False)[["reelle_t", "prevue_t"]].sum()
    g["erreur_t"] = g["prevue_t"] - g["reelle_t"]
    g["erreur_pct"] = 100 * g["erreur_t"] / g["reelle_t"]
    return g


def rmse_par_culture(predictions: pd.DataFrame) -> pd.Series:
    """RMSE sur l'ensemble des prédictions hors pli, culture par culture."""
    return predictions.groupby("culture").apply(lambda g: rmse(g["y"], g["prediction"]), include_groups=False)
