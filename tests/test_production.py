"""US16 (MET-06) : erreur sur la production totale par coopérative, calculée à la main."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.models.evaluation import erreur_production_cooperative  # noqa: E402


def test_erreur_production_cooperative_a_la_main():
    p = pd.DataFrame({"cooperative": ["A", "A", "B"], "annee": [2023, 2023, 2023],
                      "surface_ha": [2.0, 1.0, 4.0], "y": [1.0, 2.0, 0.5], "prediction": [1.5, 2.0, 0.25]})
    r = erreur_production_cooperative(p).set_index("cooperative")
    # A : réelle 2×1 + 1×2 = 4 t ; prévue 2×1,5 + 1×2 = 5 t -> +1 t, +25 %
    assert r.loc["A", "reelle_t"] == pytest.approx(4.0) and r.loc["A", "erreur_t"] == pytest.approx(1.0)
    assert r.loc["A", "erreur_pct"] == pytest.approx(25.0)
    # B : réelle 2 t, prévue 1 t -> −1 t, −50 %
    assert r.loc["B", "erreur_t"] == pytest.approx(-1.0) and r.loc["B", "erreur_pct"] == pytest.approx(-50.0)
