"""Protocoles de validation préenregistrés (CdC §7.2, décision D-03 du 24/10/2026).

Le manifeste attribue à chaque observation son rôle dans chaque protocole :
  * T  : temporel principal, apprentissage 2022-2024 -> test 2025 ;
  * D  : année sèche (rétrospectif, non chronologique), 2022 + 2024 -> 2023 ;
  * S  : spatial, GroupKFold par département (6 plis de 2 départements) sur 2022-2024 ;
  * R  : aléatoire naïf, KFold mélangé sur EXACTEMENT les observations de S ;
  * ST : spatio-temporel, 2022-2023 hors départements du pli -> 2024 des départements du pli.
Les observations sans rendement exploitable sont exclues partout (jamais imputées).
Le manifeste est figé AVANT tout entraînement ; son empreinte est vérifiée à l'évaluation.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

N_PLIS = 6
GRAINE_ALEATOIRE = 2026
ANNEES_DEV = (2022, 2023, 2024)      # développement : S, R, réglage, calibration
ANNEE_TEST_FINAL = 2025
ANNEE_SECHE = 2023
APPRENTISSAGE, TEST, HORS = "apprentissage", "test", "hors_protocole"
EXCLU = "exclu_cible"                # rendement manquant ou invalide
COLONNES = ["id_obs", "parcelle_id", "departement", "annee", "cible_exploitable",
            "T_role", "D_role", "pli_departement", "pli_aleatoire", "ST_role"]


def affecter_plis_departements(tailles: pd.Series, n_plis: int = N_PLIS) -> dict[str, int]:
    """Affectation déterministe (sans hasard) des départements aux plis.

    Départements triés par taille décroissante (puis par nom), chacun placé dans le pli
    le moins rempli : même principe que GroupKFold de scikit-learn, mais explicite.
    """
    ordre = sorted(tailles.items(), key=lambda kv: (-kv[1], kv[0]))
    charge = [0] * n_plis
    plis: dict[str, int] = {}
    for dep, taille in ordre:
        pli = min(range(n_plis), key=lambda i: (charge[i], i))
        plis[dep] = pli + 1
        charge[pli] += int(taille)
    return plis


def plis_aleatoires(n: int, n_plis: int = N_PLIS, graine: int = GRAINE_ALEATOIRE) -> np.ndarray:
    """Numéro de pli (1..n_plis) de n observations mélangées (comme KFold(shuffle=True))."""
    permutation = np.random.default_rng(graine).permutation(n)
    plis = np.empty(n, dtype=int)
    for i, morceau in enumerate(np.array_split(permutation, n_plis)):
        plis[morceau] = i + 1
    return plis


def construire_manifeste(parcelles: pd.DataFrame) -> pd.DataFrame:
    """Une ligne par observation, avec son rôle dans chaque protocole."""
    m = parcelles[["id_obs", "parcelle_id", "departement", "annee"]].copy()
    m["cible_exploitable"] = parcelles["rendement_exploitable"].astype(bool)
    m = m.sort_values("id_obs").reset_index(drop=True)
    ok = m["cible_exploitable"]

    m["T_role"] = np.where(m["annee"] == ANNEE_TEST_FINAL, TEST, APPRENTISSAGE)
    m["D_role"] = np.select([m["annee"] == ANNEE_SECHE, m["annee"].isin([2022, 2024])],
                            [TEST, APPRENTISSAGE], HORS)

    dev = ok & m["annee"].isin(ANNEES_DEV)
    tailles = m[dev].groupby("departement").size()
    m["pli_departement"] = m["departement"].map(affecter_plis_departements(tailles)).astype(int)

    m["pli_aleatoire"] = 0                   # 0 = hors de l'ensemble de développement
    m.loc[dev, "pli_aleatoire"] = plis_aleatoires(int(dev.sum()))

    m["ST_role"] = np.select([m["annee"].isin([2022, 2023]), m["annee"] == 2024],
                             [APPRENTISSAGE, TEST], HORS)

    for col in ("T_role", "D_role", "ST_role"):
        m.loc[~ok, col] = EXCLU
    return m[COLONNES]


def ensembles(manifeste: pd.DataFrame, protocole: str, pli: int | None = None) -> tuple[pd.Index, pd.Index]:
    """Renvoie (id_obs d'apprentissage, id_obs de test) pour un protocole et un pli."""
    m = manifeste.set_index("id_obs")
    if protocole in ("T", "D"):
        role = m[f"{protocole}_role"]
        return role.index[role == APPRENTISSAGE], role.index[role == TEST]
    if pli is None or not 1 <= pli <= N_PLIS:
        raise ValueError(f"{protocole} : pli entre 1 et {N_PLIS} requis")
    if protocole in ("S", "R"):
        dev = m["pli_aleatoire"] > 0
        groupe = m["pli_departement"] if protocole == "S" else m["pli_aleatoire"]
        return m.index[dev & (groupe != pli)], m.index[dev & (groupe == pli)]
    if protocole == "ST":
        role, dans_pli = m["ST_role"], m["pli_departement"] == pli
        return m.index[(role == APPRENTISSAGE) & ~dans_pli], m.index[(role == TEST) & dans_pli]
    raise ValueError(f"protocole inconnu : {protocole}")


def ensembles_sans_annee(manifeste: pd.DataFrame, protocole: str, pli: int,
                         annee_exclue: int) -> tuple[pd.Index, pd.Index]:
    """Ensembles S ou R d'un pli, privés des lignes d'une année (le manifeste n'est pas modifié).

    Règle (consigne 01, A3) : pour tout modèle évalué sur le protocole D (test 2023),
    les hyperparamètres et la calibration sont choisis avec annee_exclue=2023, pour que
    l'année sèche reste un vrai hold-out : aucune ligne de 2023 ne sert au réglage.
    """
    if protocole not in ("S", "R"):
        raise ValueError(f"{protocole} : filtrage par année prévu pour S et R seulement")
    app, test = ensembles(manifeste, protocole, pli)
    garder = manifeste.set_index("id_obs")["annee"] != annee_exclue
    return app[garder.loc[app].to_numpy()], test[garder.loc[test].to_numpy()]


def ensembles_de_reglage(manifeste: pd.DataFrame, protocole: str, pli: int,
                         protocole_evalue: str) -> tuple[pd.Index, pd.Index]:
    """Point d'entrée UNIQUE pour tout réglage d'hyperparamètres ou calibration conforme.

    protocole : plis utilisés pour régler ("S" ou "R") ; protocole_evalue : protocole sur
    lequel le modèle réglé sera ensuite évalué. Si c'est "D" (test sur l'année sèche 2023),
    les lignes de 2023 sont retirées des plis de réglage : sinon 2023 servirait à choisir
    le modèle qu'on prétend tester sur 2023, et le test D ne serait plus un vrai hold-out.
    Passer toujours par cette fonction rend cette règle impossible à oublier.
    """
    if protocole_evalue == "D":
        return ensembles_sans_annee(manifeste, protocole, pli, annee_exclue=ANNEE_SECHE)
    return ensembles(manifeste, protocole, pli)


def empreinte(chemin: str | Path) -> str:
    """SHA-256 d'un fichier (sert de preuve de préenregistrement)."""
    return hashlib.sha256(Path(chemin).read_bytes()).hexdigest()
