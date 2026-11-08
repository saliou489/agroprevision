"""US19 (ablation) : retirer un groupe ne retire que ses colonnes ; configurations du CdC ; refus de T."""

import sys
from pathlib import Path

import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import (  # noqa: E402
    charger_liste_blanche,
    configurations_ablation,
    variables,
    variables_sans,
)
from agroprevision.models.evaluation import evaluer  # noqa: E402

CONFIG = charger_liste_blanche()
TOUT = variables(CONFIG, "d7", "tout")


@pytest.mark.parametrize("groupe", ["ndvi", "parcelle", "pratiques"])
def test_retrait_d_un_groupe_ne_retire_que_ses_colonnes(groupe):
    sans = variables_sans(CONFIG, "d7", groupe)
    groupe_cols = CONFIG["dates"]["d7"][groupe]
    assert set(TOUT) - set(sans) == set(groupe_cols)                     # exactement le groupe retiré
    assert sans == [c for c in TOUT if c not in groupe_cols]             # rien d'autre, ordre conservé
    assert "culture" in sans


def test_groupes_non_retirables_ou_absents():
    with pytest.raises(ValueError):
        variables_sans(CONFIG, "d7", "contexte")                         # la culture reste toujours
    with pytest.raises(ValueError):
        variables_sans(CONFIG, "d7", "climat_saison")
    sans_pratiques = {"dates": {"d7": {k: v for k, v in CONFIG["dates"]["d7"].items() if k != "pratiques"}},
                      "ablation": CONFIG["ablation"]}
    with pytest.raises(ValueError):
        variables_sans(sans_pratiques, "d7", "pratiques")                # groupe retirable mais absent à cette date


def test_configurations_preenregistrees():
    c = configurations_ablation(CONFIG)
    assert list(c) == ["tout", "ndvi_seul", "climat_pratiques", "sans_ndvi", "sans_parcelle", "sans_pratiques"]
    d7 = CONFIG["dates"]["d7"]
    assert c["ndvi_seul"] == ["culture"] + d7["ndvi"]
    assert c["climat_pratiques"] == ["culture"] + d7["pratiques"]        # aucun climat à d7
    interdites = set(CONFIG["interdites"]) | set(d7["documentaire_hors_modele"])
    assert not any(set(v) & interdites for v in c.values())


def test_refus_de_t():
    with pytest.raises(ValueError):
        evaluer(pd.DataFrame(), pd.DataFrame({"id_obs": [], "departement": []}), "T", "lightgbm_quantile", TOUT)
