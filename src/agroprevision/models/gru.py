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

    def _preparer_statiques(self, statiques: pd.DataFrame) -> np.ndarray:
        z = self.preparation_.transform(self.imputeur_.transform(statiques))
        return z.toarray() if hasattr(z, "toarray") else np.asarray(z)

    def _tenseurs_depuis(self, seq: np.ndarray, z: np.ndarray) -> tuple[torch.Tensor, torch.Tensor]:
        seq = (seq - self.moy_seq_) / self.et_seq_
        return torch.tensor(seq, dtype=torch.float32), torch.tensor(z, dtype=torch.float32)

    def _tenseurs(self, X: pd.DataFrame) -> tuple[torch.Tensor, torch.Tensor]:
        statiques, seq = separer(X)
        return self._tenseurs_depuis(seq, self._preparer_statiques(statiques))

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
        return self._sortie(*self._tenseurs(X))

    def _sortie(self, S: torch.Tensor, Z: torch.Tensor) -> np.ndarray:
        self.reseau_.eval()
        with torch.no_grad():
            return self.reseau_(S, Z).numpy() * self.et_y_ + self.moy_y_

    def sortie_brute_hybrides(self, x: pd.DataFrame, fond: pd.DataFrame, source: np.ndarray,
                              depuis_x: np.ndarray) -> np.ndarray:
        """sortie_brute de N lignes hybrides, SANS les construire (explication du GRU, US18, consigne 14).

        La ligne r prend la colonne c dans x (une ligne) si depuis_x[r, c], sinon dans fond.iloc[source[r]].
        La préparation agit colonne par colonne (imputation médiane, standardisation, one-hot), sauf
        l'imputation de l'engrais par culture : on prépare donc seulement 1 + 3 m lignes prototypes
        (x, le fond, le fond avec la culture de x, x avec la culture du fond) puis on rassemble les
        colonnes préparées. Résultat identique à sortie_brute(lignes construites), en bien moins de temps.
        """
        colonnes = list(x.columns)
        if colonnes != list(fond.columns) or depuis_x.shape != (len(source), len(colonnes)):
            raise ValueError("x, fond et depuis_x doivent porter les mêmes colonnes")
        m = len(fond)
        col = {c: k for k, c in enumerate(colonnes)}
        statiques = [c for c in colonnes if c not in COLONNES_SEQUENCE]
        # mêmes types que les lignes construites : numérique seulement si numérique dans x ET dans le fond
        types = {c: x[c].dtype if pd.api.types.is_numeric_dtype(x[c]) and pd.api.types.is_numeric_dtype(fond[c])
                 else object for c in statiques}
        xs = x[statiques].astype(types)
        croise = self.imputeur_.actif_
        groupe, colonne = self.imputeur_.groupe, self.imputeur_.colonne
        # prototypes du fond : ne dépendent que du fond, des types et (pour l'engrais) de la culture de x
        fs, z_fond, z_fond_culture = self._prototypes_fond(fond, statiques, types)
        if croise:
            culture_x = xs[groupe].iloc[0]
            if culture_x not in z_fond_culture:
                z_fond_culture[culture_x] = self._preparer_statiques(fs.assign(**{groupe: culture_x}))
            cultures = list(dict.fromkeys(fs[groupe]))                          # x avec chaque culture du fond
            variante = fs[groupe].map({g: i for i, g in enumerate(cultures)}).to_numpy()
            # une seule préparation par requête : x, puis x avec chaque culture du fond
            z_x = self._preparer_statiques(pd.concat([xs] * (1 + len(cultures)), ignore_index=True)
                                           .assign(**{groupe: [culture_x] + cultures}).astype(types))
            zp = np.vstack([z_x[:1], z_fond, z_fond_culture[culture_x], z_x[1:]])
        else:
            zp = np.vstack([self._preparer_statiques(xs), z_fond])
        sources = colonnes_sources(self.preparation_)
        if len(sources) != zp.shape[1]:
            raise ValueError("colonnes préparées non reliées à leurs variables")
        lignes = np.empty((len(source), zp.shape[1]), dtype=np.int64)
        for k, c in enumerate(sources):
            lignes[:, k] = np.where(depuis_x[:, col[c]], 0, 1 + source)
            if croise and c == colonne:
                dx_e, dx_g = depuis_x[:, col[colonne]], depuis_x[:, col[groupe]]
                lignes[:, k] = np.select([dx_e & dx_g, dx_e & ~dx_g, ~dx_e & dx_g],
                                         [0, 1 + 2 * m + variante[source], 1 + m + source], 1 + source)
        z = zp[lignes, np.arange(zp.shape[1])]
        # séquence : mélange des valeurs brutes, puis exactement le même calcul que separer
        k_seq = [col[c] for c in COLONNES_SEQUENCE]
        brut = np.where(depuis_x[:, k_seq], x[COLONNES_SEQUENCE].to_numpy(dtype=float),
                        fond[COLONNES_SEQUENCE].to_numpy(dtype=float)[source])
        seq = brut.astype(np.float32).reshape(len(source), len(CANAUX_SEQUENCE), DECADE_PREVISION).transpose(0, 2, 1)
        return self._sortie(*self._tenseurs_depuis(seq, z))

    def _prototypes_fond(self, fond: pd.DataFrame, statiques: list[str], types: dict) -> tuple[pd.DataFrame, np.ndarray, dict]:
        """Fond préparé, mis en cache par contenu du fond et types (jamais sauvegardé avec le paquet)."""
        cle = (int(pd.util.hash_pandas_object(fond, index=False).sum()), tuple(fond.columns),
               tuple(str(types[c]) for c in statiques))
        cache = self.__dict__.setdefault("_cache_hybrides", {})
        if cle not in cache:
            fs = fond[statiques].astype(types).reset_index(drop=True)
            cache.clear()
            cache[cle] = (fs, self._preparer_statiques(fs), {})
        return cache[cle]

    def __getstate__(self) -> dict:
        etat = self.__dict__.copy()
        etat.pop("_cache_hybrides", None)
        return etat

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return borner_et_ordonner(self.sortie_brute(X))


def colonnes_sources(preparation) -> list[str]:
    """Variable d'origine de chaque colonne préparée par construire_preparation (one-hot inclus)."""
    sources: list[str] = []
    for nom, etape, colonnes in preparation.transformers_:
        if nom == "num":
            sources += list(etape.get_feature_names_out(colonnes))
        elif nom == "cat":
            sources += [c for c, cats in zip(colonnes, etape.named_steps["onehot"].categories_) for _ in cats]
    return sources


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
