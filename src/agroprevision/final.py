"""Entraînement final et paquet d'artefacts (US21, consigne 12, étape C).

Le modèle servi est entraîné sur l'apprentissage du protocole T (2022-2024, lignes à rendement
exploitable), avec la même procédure que l'évaluation (`evaluer`) :
  * hyperparamètres choisis par validation interne (D-44) sur les plis départementaux de S,
    restreints à l'apprentissage ;
  * correction Q de la CQR calculée sur les prédictions hors pli internes, exactement selon
    docs/protocoles/preenregistrement_calibration.md ;
  * modèle ajusté ensuite sur tout l'apprentissage.
`jusqu_a_annee=N` ne garde que les années < N (essai à blanc : N = 2024). N ≥ 2025 est refusé :
l'évaluation finale sur 2025 n'est pas faite ici. Les lignes de 2025 sont écartées dès la lecture.

Le paquet (modèle avec ses prétraitements, variables ordonnées, hyperparamètres, Q, fond pour
l'explication) est écrit dans artefacts/ (ignoré par Git) ; ses métadonnées JSON, sans donnée
nominative, sont commitées dans docs/modeles/.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from agroprevision.dataset import charger_liste_blanche, variables, variables_sans
from agroprevision.explain import verifier_variables
from agroprevision.features import COLONNES_SEQUENCE, sequences_ndvi_d7
from agroprevision.models.calibration import calibrer
from agroprevision.models.evaluation import verifier_sans_2025
from agroprevision.models.lightgbm_quantile import GRILLE_LGBM, QuantilesLGBM, choisir_params
from agroprevision.models.ridge import preparer_X
from agroprevision.partitions import ANNEE_TEST_FINAL, N_PLIS, empreinte, ensembles, ensembles_de_reglage

RACINE = Path(__file__).resolve().parents[2]
CIBLE = "rendement_t_ha"
GRAINE = 42
TAILLE_FOND = 100
CONFIGURATIONS = ("tout", "sans_parcelle")
MODELES = ("gru", "lightgbm_quantile")


def charger_jeu_sans_2025(racine: Path = RACINE) -> pd.DataFrame:
    """jeu_d7 + séquences NDVI d1-d7, indexé par id_obs ; les lignes de 2025 sont écartées à la lecture."""
    ndvi = pd.read_csv(racine / "data" / "clean" / "ndvi_clean.csv")
    ndvi = ndvi[ndvi["annee"] < ANNEE_TEST_FINAL]
    jeu = pd.read_csv(racine / "data" / "features" / "jeu_d7.csv")
    jeu = jeu[jeu["annee"] < ANNEE_TEST_FINAL]
    return jeu.merge(sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], how="left",
                     validate="one_to_one").set_index("id_obs")


def variables_du_modele(modele: str, configuration: str, config: dict | None = None) -> list[str]:
    """Liste ORDONNÉE des entrées : configuration d7 (+ séquence NDVI pour le GRU), sans variable interdite."""
    config = config or charger_liste_blanche()
    if configuration not in CONFIGURATIONS or modele not in MODELES:
        raise ValueError(f"modèle {modele} ou configuration {configuration} non prévu")
    v = variables(config, "d7", "tout") if configuration == "tout" else variables_sans(config, "d7", "parcelle")
    v = v + COLONNES_SEQUENCE if modele == "gru" else v
    verifier_variables(v)
    return v


def apprentissage_final(manifeste: pd.DataFrame, jusqu_a_annee: int | None = None) -> pd.Index:
    """Lignes d'apprentissage du protocole T, éventuellement limitées aux années < jusqu_a_annee."""
    if jusqu_a_annee is not None and jusqu_a_annee >= ANNEE_TEST_FINAL:
        raise ValueError("jusqu_a_annee ≥ 2025 refusé : l'évaluation finale n'est pas faite par ce module")
    app, _ = ensembles(manifeste, "T")
    if jusqu_a_annee is not None:
        annee = manifeste.set_index("id_obs")["annee"]
        app = app[(annee.loc[app] < jusqu_a_annee).to_numpy()]
    return app


def plis_internes(manifeste: pd.DataFrame, app: pd.Index) -> list[tuple[pd.Index, pd.Index]]:
    """Plis départementaux de S restreints à l'apprentissage (réglage et calibration, comme pour T)."""
    plis = []
    for j in range(1, N_PLIS + 1):
        a, v = ensembles_de_reglage(manifeste, "S", j, protocole_evalue="T")
        a, v = a.intersection(app), v.intersection(app)
        if len(a) and len(v):
            plis.append((a, v))
    return plis


@dataclass
class PaquetModele:
    """Tout ce qu'il faut pour prévoir et expliquer : le modèle porte ses prétraitements."""

    modele: Any                     # QuantilesGRU ou QuantilesLGBM, avec leurs prétraitements
    nom_modele: str
    configuration: str
    variables: list[str]
    params: dict
    Q: float
    fond: pd.DataFrame
    metadonnees: dict = field(default_factory=dict)

    def sortie_brute(self, X: pd.DataFrame) -> np.ndarray:
        """(n, 3) q10, q50, q90 avant bornage : ce qu'explique SHAP."""
        X = X[self.variables]
        if self.nom_modele == "gru":
            return self.modele.sortie_brute(X)
        return np.column_stack([m.predict(X) for m in self.modele.modeles_])

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """(n, 3) bornés à 0 et triés, avant calibration."""
        return self.modele.predict(X[self.variables])


def _medianes_engrais(modele: Any, nom: str) -> dict:
    imputeur = modele.imputeur_ if nom == "gru" else modele.modeles_[0].named_steps["engrais_par_culture"]
    return {str(k): float(v) for k, v in imputeur.medianes_.items()}


def entrainer_final(jeu: pd.DataFrame, manifeste: pd.DataFrame, nom_modele: str = "gru",
                    configuration: str = "tout", jusqu_a_annee: int | None = None,
                    grille: list[dict] | None = None) -> PaquetModele:
    """Réglage interne, Q par CQR, ajustement sur tout l'apprentissage ; 2025 refusée partout."""
    vars_ = variables_du_modele(nom_modele, configuration)
    app = apprentissage_final(manifeste, jusqu_a_annee)
    verifier_sans_2025(jeu, app)
    plis = plis_internes(manifeste, app)
    for a, v in plis:
        verifier_sans_2025(jeu, a.union(v))
    if nom_modele == "gru":
        # import local : torch n'est chargé que si le GRU est demandé
        from agroprevision.models.gru import GRILLE_GRU, QuantilesGRU, choisir_params_gru
        params = choisir_params_gru(jeu, vars_, CIBLE, plis, grille or GRILLE_GRU)
        def fabrique():
            return QuantilesGRU(params)
    else:
        params = choisir_params(jeu, vars_, CIBLE, plis, grille or GRILLE_LGBM)
        def fabrique():
            return QuantilesLGBM(params)
    Q, ids_cal = calibrer(jeu, vars_, CIBLE, plis, fabrique)
    if ids_cal.difference(app).size:
        raise ValueError("calibration hors de l'apprentissage")
    X_app = preparer_X(jeu.loc[app], vars_)
    modele = fabrique().fit(X_app, jeu.loc[app, CIBLE])
    fond = X_app.loc[pd.Index(np.random.default_rng(GRAINE).choice(app.to_numpy(), min(TAILLE_FOND, len(app)),
                                                                   replace=False))]
    annees = sorted(int(a) for a in jeu.loc[app, "annee"].unique())
    meta = {"modele": nom_modele, "configuration": configuration, "variables": vars_, "params": params,
            "Q": float(Q), "n_calibration": int(len(ids_cal)), "n_apprentissage": int(len(app)),
            "annees_apprentissage": annees, "jusqu_a_annee": jusqu_a_annee, "graine": GRAINE,
            "taille_fond": len(fond), "medianes_engrais_par_culture": _medianes_engrais(modele, nom_modele),
            "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    return PaquetModele(modele, nom_modele, configuration, vars_, params, float(Q), fond, meta)


def nom_version(paquet: PaquetModele, commit: str) -> str:
    fin = f"jusqua{paquet.metadonnees['jusqu_a_annee']}" if paquet.metadonnees["jusqu_a_annee"] else "2022-2024"
    return f"{paquet.nom_modele}-{paquet.configuration}-{fin}-{commit[:7]}"


def sauvegarder(paquet: PaquetModele, dossier: Path, commit: str, empreintes: dict[str, str]) -> dict:
    """Écrit paquet.joblib et metadonnees.json ; l'empreinte du paquet entre dans les métadonnées."""
    dossier.mkdir(parents=True, exist_ok=True)
    joblib.dump(paquet, dossier / "paquet.joblib")
    meta = paquet.metadonnees | {"version": dossier.name, "commit_git": commit, "empreintes_entrees": empreintes,
                                 "sha256_paquet": empreinte(dossier / "paquet.joblib")}
    (dossier / "metadonnees.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n",
                                             encoding="utf-8", newline="\n")
    return meta


def charger(dossier: Path) -> PaquetModele:
    """Recharge un paquet après vérification de son empreinte (un paquet modifié est refusé)."""
    meta = json.loads((dossier / "metadonnees.json").read_text(encoding="utf-8"))
    if hashlib.sha256((dossier / "paquet.joblib").read_bytes()).hexdigest() != meta["sha256_paquet"]:
        raise ValueError(f"{dossier} : le paquet ne correspond pas à ses métadonnées")
    paquet = joblib.load(dossier / "paquet.joblib")
    paquet.metadonnees = meta
    return paquet


def dernier_paquet(motif: str, dossier: Path | None = None) -> Path:
    """Paquet le plus RÉCENT (date_utc de ses métadonnées, pas l'ordre alphabétique du hash de commit)."""
    candidats = list((dossier or RACINE / "artefacts").glob(motif))
    if not candidats:
        raise FileNotFoundError(f"aucun paquet {motif}")
    return max(candidats, key=lambda d: json.loads((d / "metadonnees.json").read_text(encoding="utf-8"))["date_utc"])
