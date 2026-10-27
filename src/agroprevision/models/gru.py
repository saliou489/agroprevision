"""GRU compact en régression quantile (US15, CdC §7.1 « séquentiel profond », MOD-04, D-46).

Entrées : la séquence NDVI des décades 1 à 7 (tronquée à d7 avant interpolation, voir
features.sequences_ndvi_d7 : 3 canaux par décade) + les variables statiques de la configuration
« tout » (sans ndvi_max_d7 ni decade_max_d7, D-45). Sorties : q10, q50, q90 (perte pinball),
puis bornage à 0 et tri, comme LightGBM.

Choix pour un PC portable sans GPU (décision de Saliou) : 1 ou 2 couches au plus, 8 ou 16
neurones cachés, apprentissage complet en un seul lot sur CPU. Toutes les statistiques
(imputation, standardisation des variables, des canaux et de la cible) sont apprises sur
l'apprentissage seul. L'arrêt anticipé utilise 15 % de l'apprentissage, jamais le test.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
import torch
from joblib import Parallel, delayed
from torch import nn

from agroprevision.features import CANAUX_SEQUENCE, COLONNES_SEQUENCE, DECADE_PREVISION
from agroprevision.models.lightgbm_quantile import QUANTILES, pinball
from agroprevision.models.preparation import ImputeurParCulture, borner_et_ordonner
from agroprevision.models.ridge import construire_preparation, preparer_X

GRAINE = 42
EPOQUES_MAX = 300
PATIENCE = 20
PART_ARRET = 0.15
# 2 tailles × 2 profondeurs × 2 taux = 8 combinaisons : assez pour situer le GRU, assez petit
# pour tenir en quelques minutes sur CPU (limite de la consigne : environ 40 minutes au total).
GRILLE_GRU = tuple({"taille_cachee": h, "couches": c, "taux": lr}
                   for h in (8, 16) for c in (1, 2) for lr in (0.003, 0.01))


class ReseauGRU(nn.Module):
    """GRU sur la séquence, dont le dernier état est concaténé aux variables statiques -> 3 quantiles."""

    def __init__(self, n_canaux: int, n_statiques: int, taille_cachee: int, couches: int) -> None:
        super().__init__()
        self.gru = nn.GRU(n_canaux, taille_cachee, num_layers=couches, batch_first=True)
        self.tete = nn.Linear(taille_cachee + n_statiques, len(QUANTILES))

    def forward(self, sequence: torch.Tensor, statiques: torch.Tensor) -> torch.Tensor:
        _, h = self.gru(sequence)                       # h : (couches, n, taille_cachee)
        return self.tete(torch.cat([h[-1], statiques], dim=1))


def perte_pinball(sortie: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """Somme des pertes pinball des 3 quantiles (moyenne sur les lignes)."""
    q = torch.tensor(QUANTILES, dtype=sortie.dtype)
    e = y.unsqueeze(1) - sortie
    return torch.mean(torch.maximum(q * e, (q - 1) * e)) * len(QUANTILES)


def separer(X: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray]:
    """Variables statiques (DataFrame) et séquence (n, 7, 3) depuis les colonnes seq_*."""
    statiques = X[[c for c in X.columns if c not in COLONNES_SEQUENCE]]
    seq = X[COLONNES_SEQUENCE].to_numpy(dtype=np.float32).reshape(len(X), len(CANAUX_SEQUENCE), DECADE_PREVISION)
    return statiques, seq.transpose(0, 2, 1)            # (n, décades, canaux)


class QuantilesGRU:
    """Même interface que QuantilesLGBM : fit(X, y) puis predict(X) -> (n, 3) borné et trié."""

    def __init__(self, params: dict) -> None:
        self.params = params

    def _tenseurs(self, X: pd.DataFrame) -> tuple[torch.Tensor, torch.Tensor]:
        statiques, seq = separer(X)
        z = self.preparation_.transform(self.imputeur_.transform(statiques))
        z = z.toarray() if hasattr(z, "toarray") else np.asarray(z)
        seq = (seq - self.moy_seq_) / self.et_seq_
        return torch.tensor(seq, dtype=torch.float32), torch.tensor(z, dtype=torch.float32)

    def fit(self, X: pd.DataFrame, y: pd.Series) -> QuantilesGRU:
        torch.manual_seed(GRAINE)
        torch.use_deterministic_algorithms(True)
        torch.set_num_threads(1)
        statiques, seq = separer(X)
        self.imputeur_ = ImputeurParCulture().fit(statiques)
        self.preparation_ = construire_preparation(statiques).fit(self.imputeur_.transform(statiques))
        self.moy_seq_ = seq.mean(axis=(0, 1))
        self.et_seq_ = seq.std(axis=(0, 1)) + 1e-6
        self.moy_y_, self.et_y_ = float(y.mean()), float(y.std()) + 1e-6
        S, Z = self._tenseurs(X)
        Y = torch.tensor(((y.to_numpy() - self.moy_y_) / self.et_y_), dtype=torch.float32)
        # arrêt anticipé : 15 % de l'apprentissage tirés avec une graine fixe (jamais le test)
        ordre = np.random.default_rng(GRAINE).permutation(len(X))
        n_arret = max(1, int(PART_ARRET * len(X)))
        arret, app = ordre[:n_arret], ordre[n_arret:]
        self.reseau_ = ReseauGRU(S.shape[2], Z.shape[1], self.params["taille_cachee"], self.params["couches"])
        optim = torch.optim.Adam(self.reseau_.parameters(), lr=self.params["taux"])
        meilleure, etat, attente = float("inf"), None, 0
        for _ in range(EPOQUES_MAX):
            self.reseau_.train()
            optim.zero_grad()
            perte = perte_pinball(self.reseau_(S[app], Z[app]), Y[app])
            perte.backward()
            optim.step()
            self.reseau_.eval()
            with torch.no_grad():
                val = float(perte_pinball(self.reseau_(S[arret], Z[arret]), Y[arret]))
            if val < meilleure - 1e-6:
                meilleure, etat, attente = val, {k: v.clone() for k, v in self.reseau_.state_dict().items()}, 0
            else:
                attente += 1
                if attente >= PATIENCE:
                    break
        if etat is not None:
            self.reseau_.load_state_dict(etat)
        return self

    def sortie_brute(self, X: pd.DataFrame) -> np.ndarray:
        """Sorties du réseau en t/ha (q10, q50, q90), avant bornage et tri : ce qu'explique SHAP (US18)."""
        S, Z = self._tenseurs(X)
        self.reseau_.eval()
        with torch.no_grad():
            return self.reseau_(S, Z).numpy() * self.et_y_ + self.moy_y_

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return borner_et_ordonner(self.sortie_brute(X))


def _pinball_interne_gru(jeu: pd.DataFrame, variables: list[str], cible: str,
                         plis: list[tuple[pd.Index, pd.Index]], params: dict) -> float:
    pertes = []
    for app, val in plis:
        Q = QuantilesGRU(params).fit(preparer_X(jeu.loc[app], variables), jeu.loc[app, cible]) \
            .predict(preparer_X(jeu.loc[val], variables))
        y = jeu.loc[val, cible].to_numpy()
        pertes.append(np.mean([pinball(y, Q[:, i], a) for i, a in enumerate(QUANTILES)]))
    return float(np.mean(pertes))


def choisir_params_gru(jeu: pd.DataFrame, variables: list[str], cible: str,
                       plis: list[tuple[pd.Index, pd.Index]], grille: Sequence[dict] = GRILLE_GRU,
                       n_jobs: int = -1) -> dict:
    """Combinaison qui minimise la pinball moyenne sur les plis internes (comme LightGBM, D-44)."""
    if not plis:
        raise ValueError("aucun pli de réglage disponible")
    scores = Parallel(n_jobs=n_jobs)(delayed(_pinball_interne_gru)(jeu, variables, cible, plis, p) for p in grille)
    return dict(grille[int(np.argmin(scores))])
