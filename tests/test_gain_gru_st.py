"""Consigne 31 : gain du GRU sur ST, avec contrôle sur le Ridge publié. Aucun ré-entraînement."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import gain_gru_st as S  # noqa: E402


def predictions(modele, n=24, graine=0, bruit=0.2):
    rng = np.random.default_rng(graine)
    y = rng.uniform(0.5, 2.0, n)
    return pd.DataFrame(
        {
            "id_obs": [f"O{i}" for i in range(n)],
            "y": y,
            "prediction": y + rng.normal(0, bruit, n),
            "modele": modele,
            "protocole": "ST",
        }
    )


def test_gain_gru_st_et_controle_sur_le_ridge():
    refs = [predictions(r, bruit=0.5) for r in S.REFERENCES]
    p16 = pd.concat([predictions("ridge", graine=1), *refs])
    p17 = predictions("gru", graine=2, bruit=0.1)
    manifeste = pd.DataFrame(
        {"id_obs": p17["id_obs"], "parcelle_id": [f"P{i}" for i in range(24)], "departement": ["D1", "D2"] * 12}
    )
    vrai = pd.DataFrame(
        S.lignes(
            "ridge",
            p16,
            p16,
            {
                "parcelle": manifeste.set_index("id_obs")["parcelle_id"],
                "departement": manifeste.set_index("id_obs")["departement"],
            },
        )
    )
    gru, ecart = S.calculer(p16, p17, manifeste, vrai)
    assert ecart == 0 and len(gru) == 4 and (gru["gain_pct"] > 0).all()
    faux = vrai.assign(gain_pct=vrai["gain_pct"] + 5)
    with pytest.raises(ValueError, match="ne retrouve pas"):
        S.calculer(p16, p17, manifeste, faux)
    assert "| reference_culture | parcelle |" in S.rapport(gru, ecart)
