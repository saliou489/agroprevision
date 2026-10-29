"""Explication des prévisions (US18, EF-14, INC-02) : contributions par variable et 3 facteurs.

* LightGBM (modèle d'arbres, exigé par le CdC §7.4) : SHAP exact (TreeExplainer) sur le modèle q50.
  Les colonnes one-hot d'une même variable sont additionnées : une contribution par variable brute.
* GRU (bonus du CdC §7.4, modèle retenu par la règle, D-48) : pas d'explication exacte. Valeurs de
  Shapley estimées par permutations aléatoires, sur un fond tiré de l'APPRENTISSAGE du pli
  (jamais du test). Joueurs : chaque variable statique, et chaque décade k = 1..7 de la séquence
  NDVI (ses 3 canaux seq_ndvi_dk, seq_masque_dk, seq_nuage_dk forment un seul joueur « ndvi_seq_dk »,
  distinct de la variable statique ndvi_d7).
  Pour chaque permutation, les contributions somment exactement à f(x) − f(fond tiré).

Dans les deux cas on explique la sortie BRUTE du modèle pour q50 (avant bornage à 0), et jamais
l'intervalle calibré : la correction CQR est une constante par pli, sans contribution par variable.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd
import shap

from agroprevision.features import CANAUX_SEQUENCE, DECADE_PREVISION
from agroprevision.partitions import ANNEE_TEST_FINAL

# Jamais des variables (config/variables_par_date.yaml, D-01) ; ndvi_max_d7 et decade_max_d7 sont
# documentaires seulement (D-45) : aucune ne doit apparaître dans une explication.
INTERDITES = ("departement", "region", "cooperative", "id_obs", "parcelle_id", "annee",
              "ndvi_max_d7", "decade_max_d7")


def verifier_explicables(jeu: pd.DataFrame, ids: pd.Index) -> None:
    """Refus de 2025 (T scellé) : aucune ligne expliquée ni aucun fond ne vient du test final."""
    if (jeu.loc[ids, "annee"] == ANNEE_TEST_FINAL).any():
        raise ValueError("ligne de 2025 : le test final ne doit pas être expliqué avant l'évaluation finale")


def verifier_variables(noms: list[str]) -> None:
    interdites = sorted(set(noms) & set(INTERDITES))
    if interdites:
        raise ValueError(f"variables interdites dans l'explication : {interdites}")


def joueurs_gru(colonnes: list[str]) -> dict[str, list[str]]:
    """Joueurs de Shapley pour le GRU : variables statiques, puis ndvi_seq_d1..ndvi_seq_d7 (3 canaux chacun)."""
    seq = {f"seq_{c}_d{k}" for c in CANAUX_SEQUENCE for k in range(1, DECADE_PREVISION + 1)}
    joueurs = {c: [c] for c in colonnes if c not in seq}
    for k in range(1, DECADE_PREVISION + 1):
        groupe = [f"seq_{c}_d{k}" for c in CANAUX_SEQUENCE]
        if set(groupe) <= set(colonnes):
            joueurs[f"ndvi_seq_d{k}"] = groupe
    verifier_variables(list(joueurs))
    return joueurs


def shapley_permutations(predire: Callable[[pd.DataFrame], np.ndarray], X: pd.DataFrame,
                         fond: pd.DataFrame, joueurs: dict[str, list[str]], n_permutations: int = 50,
                         graine: int = 42, predire_hybrides: Callable | None = None) -> tuple[pd.DataFrame, np.ndarray]:
    """Valeurs de Shapley estimées (fond interventionnel) pour chaque ligne de X.

    Pour chaque ligne et chaque permutation : on part d'une ligne du fond, on remplace les joueurs
    un à un (dans l'ordre de la permutation) par leurs valeurs dans x, et chaque joueur reçoit la
    variation de prédiction qu'il provoque. Moyenne sur les permutations.
    Renvoie (contributions (n, joueurs), base) où base[i] = moyenne de f(fond tiré) pour la ligne i :
    contributions.sum(axis=1) + base = f(x) exactement (à l'arrondi flottant près).

    predire_hybrides(x, fond, source, depuis_x), facultatif : évalue les mêmes lignes hybrides sans les
    construire (QuantilesGRU.sortie_brute_hybrides). Mêmes tirages, mêmes lignes, même méthode : seul
    le calcul est plus rapide (consigne 14).
    """
    rng = np.random.default_rng(graine)
    noms = list(joueurs)
    J, P = len(noms), n_permutations
    colonnes = list(X.columns)
    joueur_de = {c: j for j, n in enumerate(noms) for c in joueurs[n]}
    if set(joueur_de) != set(colonnes):
        raise ValueError("chaque colonne doit appartenir à exactement un joueur")
    joueur_col = np.array([joueur_de[c] for c in colonnes])
    # numérique seulement si la colonne l'est dans X ET dans le fond (une variété absente, NaN,
    # dans X reste un texte dans le fond)
    types = {c: X[c].dtype if pd.api.types.is_numeric_dtype(X[c]) and pd.api.types.is_numeric_dtype(fond[c])
             else object for c in colonnes}
    phi = np.zeros((len(X), J))
    base = np.zeros(len(X))
    for i in range(len(X)):
        ordres = np.array([rng.permutation(J) for _ in range(P)])           # (P, J)
        tires = rng.integers(0, len(fond), P)
        rang = np.argsort(ordres, axis=1)                                   # rang[p, j] = position de j
        # étape s de la permutation p : les joueurs de rang < s ont la valeur de x, les autres celle du fond
        depuis_x = rang[:, joueur_col][:, None, :] < np.arange(J + 1)[None, :, None]   # (P, J+1, colonnes)
        if predire_hybrides is not None:
            f = np.asarray(predire_hybrides(X.iloc[[i]], fond, np.repeat(tires, J + 1),
                                            depuis_x.reshape(P * (J + 1), len(colonnes))), dtype=float).reshape(P, J + 1)
        else:
            etats = pd.DataFrame({c: np.where(depuis_x[:, :, k].ravel(), X[c].iloc[i],
                                              np.repeat(fond[c].to_numpy()[tires], J + 1))
                                  for k, c in enumerate(colonnes)}).astype(types)
            f = np.asarray(predire(etats), dtype=float).reshape(P, J + 1)
        np.add.at(phi[i], ordres.ravel(), np.diff(f, axis=1).ravel())
        phi[i] /= P
        base[i] = f[:, 0].mean()
    return pd.DataFrame(phi, index=X.index, columns=noms), base


def noms_bruts_lgbm(pipeline) -> list[str]:
    """Variable brute de chaque colonne préparée (one-hot inclus) d'un pipeline LightGBM."""
    transfo = pipeline.named_steps["preparation"]
    noms: list[str] = []
    for nom, etape, colonnes in transfo.transformers_:
        if nom == "num":
            noms += list(colonnes)
        elif nom == "cat":
            categories = etape.named_steps["onehot"].categories_
            noms += [c for c, cats in zip(colonnes, categories) for _ in cats]
    return noms


def shap_lgbm(pipeline, X: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """SHAP exact (TreeExplainer) du modèle q50, regroupé par variable brute ; renvoie (contributions, base)."""
    Z = pipeline[:-1].transform(X)
    Z = Z.toarray() if hasattr(Z, "toarray") else np.asarray(Z)
    explicateur = shap.TreeExplainer(pipeline.named_steps["lgbm"])
    valeurs = pd.DataFrame(explicateur.shap_values(Z), index=X.index, columns=noms_bruts_lgbm(pipeline))
    contributions = valeurs.T.groupby(level=0, sort=False).sum().T
    verifier_variables(list(contributions.columns))
    return contributions, float(np.ravel(explicateur.expected_value)[0])


def top_k(contributions: pd.Series, k: int = 3) -> pd.DataFrame:
    """Les k facteurs qui pèsent le plus dans une prévision, triés par |contribution| décroissante.

    sens = « hausse » si la variable augmente la prévision, « baisse » sinon. En cas d'égalité des
    valeurs absolues, l'ordre d'origine des variables est conservé (tri stable).
    """
    ordre = contributions.abs().sort_values(ascending=False, kind="stable").index[:k]
    return pd.DataFrame({"variable": ordre, "contribution": contributions.loc[ordre].to_numpy(),
                         "sens": np.where(contributions.loc[ordre].to_numpy() >= 0, "hausse", "baisse")})


def importance_globale(contributions: pd.DataFrame) -> pd.Series:
    """|contribution| moyenne par variable, triée, en part du total."""
    m = contributions.abs().mean()
    return (m / m.sum()).sort_values(ascending=False)
