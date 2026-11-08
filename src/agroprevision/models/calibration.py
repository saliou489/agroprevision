"""US17 : calibration conforme (CQR), appliquée EXACTEMENT selon docs/protocoles/preenregistrement_calibration.md.

  * score sᵢ = max(q10ᵢ − yᵢ, yᵢ − q90ᵢ) sur l'ensemble de calibration ;
  * Q = la ⌈(n + 1) · 0,8⌉-ième plus petite valeur des n scores (+∞ si ce rang dépasse n) ;
  * intervalle = [q10 − Q ; q90 + Q] ; si la borne basse dépasse la borne haute (Q < 0), les deux
    sont ramenées à leur point milieu ; puis bornage à 0 ; q50 n'est pas modifiée.
L'ensemble de calibration est l'union des validations internes Vⱼ (plis de réglage restreints à
l'apprentissage du pli évalué, sans 2023 pour D) ; sur chacune, le modèle est réajusté sur Aⱼ seul
avec les hyperparamètres du pli évalué. Le test évalué et 2025 n'y entrent jamais.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import pandas as pd

from agroprevision.models.ridge import preparer_X

NIVEAU = 0.8


def scores_cqr(y: np.ndarray, q10: np.ndarray, q90: np.ndarray) -> np.ndarray:
    """Positif si y sort de [q10 ; q90], négatif s'il est à l'intérieur."""
    y, q10, q90 = (np.asarray(a, dtype=float) for a in (y, q10, q90))
    return np.maximum(q10 - y, y - q90)


def correction_cqr(scores: np.ndarray, niveau: float = NIVEAU) -> float:
    """Q : la ⌈(n + 1) · niveau⌉-ième plus petite valeur des n scores ; +∞ si ce rang dépasse n."""
    s = np.sort(np.asarray(scores, dtype=float))
    if len(s) == 0:
        raise ValueError("ensemble de calibration vide")
    rang = math.ceil((len(s) + 1) * niveau)
    return float("inf") if rang > len(s) else float(s[rang - 1])


def intervalle_calibre(q10: np.ndarray, q90: np.ndarray, Q: float) -> tuple[np.ndarray, np.ndarray]:
    """[q10 − Q ; q90 + Q], point milieu si les bornes se croisent, puis bornage à 0."""
    bas, haut = np.asarray(q10, dtype=float) - Q, np.asarray(q90, dtype=float) + Q
    croise = bas > haut
    milieu = (bas + haut) / 2
    bas, haut = np.where(croise, milieu, bas), np.where(croise, milieu, haut)
    return np.clip(bas, 0, None), np.clip(haut, 0, None)


def calibrer(jeu: pd.DataFrame, variables: list[str], cible: str, plis: list[tuple[pd.Index, pd.Index]],
             fabrique: Callable[[], object]) -> tuple[float, pd.Index]:
    """Q calculé sur les prédictions hors pli internes ; renvoie (Q, lignes de calibration).

    `plis` doit être entièrement contenu dans l'apprentissage du pli évalué (plis_de_reglage) ;
    les validations internes doivent être disjointes (une seule prédiction par ligne).
    """
    if not plis:
        raise ValueError("aucun pli de calibration disponible")
    validations = [v for _, v in plis]
    ids = validations[0].append(validations[1:]) if len(validations) > 1 else validations[0]
    if not ids.is_unique:
        raise ValueError("les validations internes de calibration se recouvrent")
    scores = []
    for app, val in plis:
        modele = fabrique().fit(preparer_X(jeu.loc[app], variables), jeu.loc[app, cible])  # type: ignore[attr-defined]
        q = modele.predict(preparer_X(jeu.loc[val], variables))
        scores.append(scores_cqr(jeu.loc[val, cible].to_numpy(), q[:, 0], q[:, -1]))
    return correction_cqr(np.concatenate(scores)), ids
