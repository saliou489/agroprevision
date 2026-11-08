"""Jeux de modélisation (US11, EF-12), construits à partir de la liste blanche D-01.

Une ligne par parcelle × campagne (1 500 lignes) : clés, cible, puis les SEULES variables
autorisées à la date choisie par config/variables_par_date.yaml.
  * date "d7"            -> data/features/jeu_d7.csv           (prévision opérationnelle) ;
  * date "retro_complet" -> data/features/jeu_retrospectif.csv  (informations futures).

Aucune imputation ici : les manquants (engrais, variété, pluie hors domaine) restent
manquants. Ils seront imputés DANS chaque pli, avec des statistiques calculées sur
l'apprentissage seul ; sinon les lignes de test influenceraient l'apprentissage.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from agroprevision.features import variables_ndvi_d7, variables_ndvi_retro

CONFIG = Path(__file__).resolve().parents[2] / "config" / "variables_par_date.yaml"
CLES = ["id_obs", "parcelle_id", "annee"]
CIBLE = ["rendement_t_ha", "rendement_exploitable", "rendement_suspect"]
DATES = {"d7": variables_ndvi_d7, "retro_complet": variables_ndvi_retro}
CLIMAT_SAISON = "climat_saison"
DOCUMENTAIRE = "documentaire_hors_modele"   # écrit dans les fichiers, jamais donné aux modèles


def charger_liste_blanche(chemin: str | Path = CONFIG) -> dict:
    """Lit la liste blanche et refuse un fichier qui violerait les règles de D-01."""
    with open(chemin, encoding="utf-8") as f:
        config = yaml.safe_load(f)
    for date, groupes in config["dates"].items():
        for groupe, colonnes in groupes.items():
            for c in colonnes:
                if c in config["interdites"] or any(c.startswith(p) for p in config["prefixes_interdits"]):
                    raise ValueError(f"{date}/{groupe} : « {c} » est interdite comme variable")
    if CLIMAT_SAISON in config["dates"]["d7"]:
        raise ValueError("d7 : les variables de saison complète sont interdites (D-01)")
    for nom, groupes in config["ablation"].items():
        if DOCUMENTAIRE in groupes:
            raise ValueError(f"ablation {nom} : le groupe {DOCUMENTAIRE} ne doit jamais entrer dans un modèle")
    return config


def variables(config: dict, date: str, configuration: str = "tout") -> list[str]:
    """Variables d'une configuration d'ablation à une date (groupes absents à cette date ignorés)."""
    groupes = config["dates"][date]
    return [c for g in config["ablation"][configuration] if g in groupes for c in groupes[g]]


# Ablation (US19, docs/protocoles/preenregistrement_ablation.md) : les 3 configurations du CdC §7.4,
# puis « tout » privée d'un seul groupe à la fois (consigne 11 ; « sans pratiques » = sensibilité D-43).
CONFIGURATIONS_CDC = ("tout", "ndvi_seul", "climat_pratiques")
GROUPES_RETIRABLES = ("ndvi", "parcelle", "pratiques")


def variables_sans(config: dict, date: str, groupe: str) -> list[str]:
    """Configuration « tout » privée des SEULES colonnes d'un groupe ; ordre des autres conservé."""
    if groupe not in GROUPES_RETIRABLES:
        raise ValueError(f"groupe {groupe} non retirable (la culture reste toujours)")
    retirees = set(config["dates"][date].get(groupe, []))
    if not retirees:
        raise ValueError(f"{date} : groupe {groupe} absent")
    return [c for c in variables(config, date, "tout") if c not in retirees]


def configurations_ablation(config: dict, date: str = "d7") -> dict[str, list[str]]:
    """Les 6 configurations préenregistrées : nom -> variables (hors séquence NDVI du GRU)."""
    configurations = {nom: variables(config, date, nom) for nom in CONFIGURATIONS_CDC}
    return configurations | {f"sans_{g}": variables_sans(config, date, g) for g in GROUPES_RETIRABLES}


def colonnes_documentaires(config: dict, date: str) -> list[str]:
    """Colonnes gardées dans le fichier pour la traçabilité (D-01) mais exclues des modèles."""
    return list(config["dates"][date].get(DOCUMENTAIRE, []))


def construire_jeu(parcelles: pd.DataFrame, ndvi: pd.DataFrame, date: str, config: dict) -> pd.DataFrame:
    """Jeu d'une date : clés + cible + variables de « tout » + colonnes documentaires (hors modèle)."""
    p = parcelles.copy()
    p["jour_semis"] = pd.to_datetime(p["date_semis"]).dt.day_of_year   # connu dès le semis
    ndvi_vars = DATES[date](ndvi)
    # one_to_one : une campagne = une série NDVI ; toute duplication ferait une erreur
    jeu = p.merge(ndvi_vars, on=["parcelle_id", "annee"], how="left", validate="one_to_one")
    if len(jeu) != len(parcelles):
        raise ValueError(f"{date} : {len(parcelles)} campagnes attendues, {len(jeu)} obtenues")
    return jeu[CLES + CIBLE + variables(config, date) + colonnes_documentaires(config, date)]
