"""Rapport HTML L2 (EF-05, US08) : une ligne par règle, comptes et avant/après présents."""

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from run_cleaning import fichier_ndvi  # noqa: E402

from agroprevision.cleaning import nettoyer_ndvi, nettoyer_parcelles  # noqa: E402
from agroprevision.quality_report import manquants_avant_apres, rapport_html  # noqa: E402


def test_rapport_contient_chaque_regle_et_les_sections():
    pb = pd.read_csv(RACINE / "data" / "raw" / "parcelles_rendements_agrosahel_brut.csv")
    nb = pd.read_csv(fichier_ndvi(RACINE / "data" / "raw"))
    p, j1 = nettoyer_parcelles(pb, nb)
    n, j2 = nettoyer_ndvi(nb)
    regles = pd.concat([j1.vers_dataframe(), j2.vers_dataframe()], ignore_index=True)
    page = rapport_html(regles, pb, p, nb, n)
    assert page.startswith("<!doctype html>") and 'lang="fr"' in page
    for regle in regles["regle"].unique():
        assert f"<td>{regle}</td>" in page
    sections = ("Volumes", "Règles appliquées", "manquantes avant / après", "Plages de valeurs", "NDVI avant",
                "Choix d'imputation")
    for section in sections:
        assert section in page
    assert "http" not in page.split("<body>")[0]          # aucune ressource externe


def test_manquants_avant_apres():
    avant = pd.DataFrame({"a": [1, None, None], "b": [1, 2, 3]})
    apres = pd.DataFrame({"a": [1, 2, None], "b": [1, 2, 3]})
    t = manquants_avant_apres(avant, apres, ["a", "b"])
    assert t["manquants avant"].tolist() == [2, 0] and t["manquants après"].tolist() == [1, 0]
