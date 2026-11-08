"""Notebook L3 (consigne 29, REP-04) : exécutable de bout en bout, sorties nettoyées, aucune étiquette de 2025 lue."""

import re
from pathlib import Path

import nbformat
import pandas as pd
from nbclient import NotebookClient

RACINE = Path(__file__).resolve().parents[1]
NOTEBOOK = RACINE / "notebooks" / "agroprevision_L3.ipynb"
RESULTATS = RACINE / "docs" / "resultats"


def code() -> str:
    nb = nbformat.read(NOTEBOOK, as_version=4)
    return "\n".join(c.source for c in nb.cells if c.cell_type == "code")


def test_notebook_commite_sans_sorties():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    for c in nb.cells:
        if c.cell_type == "code":
            assert c.outputs == [] and c.execution_count is None


def test_aucune_lecture_interdite():
    """Ni données brutes, ni jeu de variables (qui porte la cible de 2025), ni paquets, ni réseau, ni clé, ni T."""
    source = code()
    for interdit in ("jeu_d7", "jeu_retrospectif", "data/raw", "\"raw\"", "artefacts", "evaluer_T_unique", "AGRO_GEMINI",
                     "requests", "httpx", "urllib", "socket", "charger_jeu_sans_2025"):
        assert interdit not in source, interdit
    # les deux seules lectures de data/ : sans la colonne cible, ou sans aucune colonne de rendement
    lectures = re.findall(r'pd\.read_csv\(RACINE / "data"[^\n]*', source)
    assert len(lectures) == 2 and all("usecols=" in ligne for ligne in lectures)
    assert 'def sans_cible(colonne: str) -> bool:' in source and 'return colonne != "rendement_t_ha"' in source


def test_fichiers_de_predictions_relus_sans_2025():
    """Chaque fichier relu qui porte des étiquettes (y) ne contient aucune observation de 2025 (manifeste)."""
    annee = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv").set_index("id_obs")["annee"]
    lus = set(re.findall(r'RES / "([^"]+\.csv)"', code()))
    avec_obs = [f for f in lus if "id_obs" in pd.read_csv(RESULTATS / f, nrows=0).columns]
    assert {"US16_predictions_hors_pli.csv", "US17_predictions_calibrees.csv", "US19_predictions_hors_pli.csv",
            "US18_contributions.csv"} <= set(avec_obs)
    for f in avec_obs:
        ids = pd.read_csv(RESULTATS / f, usecols=["id_obs"])["id_obs"]
        assert (ids.map(annee) < 2025).all(), f


def test_notebook_s_execute_et_tous_les_controles_passent():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(NOTEBOOK.parent)}}).execute()
    sorties = "".join(o.get("text", "") for c in nb.cells if c.cell_type == "code" for o in c.outputs)
    assert "contrôles, tous dans l'arrondi de leur fichier" in sorties
    assert "manifeste préenregistré : SHA-256 a01ff80a" in sorties
    assert not any(o.get("output_type") == "error" for c in nb.cells if c.cell_type == "code" for o in c.outputs)
