"""Construit les jeux de modélisation d7 et rétrospectif (US11) depuis data/clean.

Usage (depuis la racine, de préférence dans Docker) :
    python scripts/run_dataset.py
Écrit data/features/jeu_d7.csv, data/features/jeu_retrospectif.csv, les corrélations
(correlations_d7.csv, correlations_retro.csv) et imprime les effectifs, les campagnes
exploitables par année et les parts de manquants.
"""

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import (  # noqa: E402
    CIBLE,
    CLES,
    charger_liste_blanche,
    colonnes_documentaires,
    construire_jeu,
)
from agroprevision.features import correlations_avec_rendement  # noqa: E402

SORTIES = {"d7": "jeu_d7.csv", "retro_complet": "jeu_retrospectif.csv"}
CORRELATIONS = {"d7": "correlations_d7.csv", "retro_complet": "correlations_retro.csv"}


def ecrire(jeu: pd.DataFrame, chemin: Path) -> None:
    # 6 décimales et fins de ligne fixes : mêmes octets sous Windows et Linux
    jeu.round(6).to_csv(chemin, index=False, lineterminator="\n")


def main() -> None:
    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    config = charger_liste_blanche()
    dossier = RACINE / "data" / "features"
    dossier.mkdir(parents=True, exist_ok=True)
    for date, nom in SORTIES.items():
        jeu = construire_jeu(parcelles, ndvi, date, config)
        ecrire(jeu, dossier / nom)
        documentaires = colonnes_documentaires(config, date)
        variables = [c for c in jeu.columns if c not in CLES + CIBLE + documentaires]
        exploitables = jeu[jeu["rendement_exploitable"]].groupby("annee").size().to_dict()
        manquants = jeu[variables].isna().mean().loc[lambda s: s > 0].round(4).to_dict()
        print(f"[{date}] {nom} : {len(jeu)} lignes, {len(variables)} variables de modèle, "
              f"colonnes documentaires hors modèle : {documentaires or 'aucune'}")
        print(f"  exploitables par année : {exploitables}")
        print(f"  parts de manquants : {manquants or 'aucun'}")
        # B5 : Spearman des variables NDVI avec le rendement, par culture (+ toutes cultures centrées)
        # descriptif : on y garde aussi les colonnes documentaires (ndvi_max_d7)
        corr = correlations_avec_rendement(jeu, config["dates"][date]["ndvi"] + documentaires)
        corr.to_csv(dossier / CORRELATIONS[date], index=False, lineterminator="\n")
        print(f"  corrélations : {CORRELATIONS[date]} ({len(corr)} lignes)")


if __name__ == "__main__":
    main()
