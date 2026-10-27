"""US16 : erreur relative (MET-02), gain sur la référence avec IC par grappes, moyenne des quantiles."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.models.comparaison import (  # noqa: E402
    erreur_relative,
    gain_relatif_bootstrap,
    metriques,
    moyenne_des_quantiles,
)


def test_erreur_relative_a_la_main():
    e = erreur_relative([1.0, 2.0], [1.5, 2.0])
    assert e["rmse_relatif_pct"] == pytest.approx(100 * np.sqrt(0.125) / 1.5)    # RMSE √(0,25/2), moyenne 1,5
    assert e["mape_pct"] == pytest.approx(25.0) and e["mape_n_exclues"] == 0       # (50 % + 0 %) / 2
    nul = erreur_relative([0.0, 1.0], [0.1, 1.5])                                  # rendement nul (D-22)
    assert nul["mape_pct"] == pytest.approx(50.0) and nul["mape_n_exclues"] == 1
    with pytest.raises(ValueError):
        erreur_relative([0.0], [0.1])


def test_metriques_avec_et_sans_quantiles():
    p = pd.DataFrame({"y": [1.0, 2.0], "prediction": [1.0, 2.0]})
    assert metriques(p)["rmse"] == 0 and "couverture_80" not in metriques(p)
    q = p.assign(q10=[0.5, 2.5], q90=[1.5, 3.0])
    m = metriques(q)
    assert m["couverture_80"] == pytest.approx(0.5) and m["largeur_80"] == pytest.approx(0.75)


def _table(y, p, ids):
    return pd.DataFrame({"y": y, "prediction": p}, index=pd.Index(ids, name="id_obs"))


def test_gain_relatif_bootstrap_cas_limites():
    ids = [f"o{i}" for i in range(8)]
    y = np.arange(1.0, 9.0)
    ref = _table(y, y + 1.0, ids)
    grappes = pd.Series(["a", "a", "b", "b", "c", "c", "d", "d"], index=ids)
    egal = gain_relatif_bootstrap(_table(y, y + 1.0, ids), ref, grappes, n_tirages=200)
    assert egal["gain_pct"] == pytest.approx(0) and egal["ic95_bas_pct"] == pytest.approx(0)
    moitie = gain_relatif_bootstrap(_table(y, y + 0.5, ids), ref, grappes, n_tirages=200)
    assert moitie["gain_pct"] == pytest.approx(50) and moitie["ic95_haut_pct"] == pytest.approx(50)
    assert moitie["n_grappes"] == 4
    with pytest.raises(ValueError):
        gain_relatif_bootstrap(_table(y[:4], y[:4], ids[:4]), ref, grappes)


def test_gain_relatif_bootstrap_apparie_et_reproductible():
    rng = np.random.default_rng(0)
    ids = [f"o{i}" for i in range(60)]
    y = rng.uniform(0.5, 2.0, 60)
    ref = _table(y, y + rng.normal(0, 0.4, 60), ids)
    mod = _table(y, y + rng.normal(0, 0.2, 60), ids)
    grappes = pd.Series(np.repeat(np.arange(20), 3), index=ids)
    a = gain_relatif_bootstrap(mod, ref, grappes, n_tirages=500)
    b = gain_relatif_bootstrap(mod.iloc[::-1], ref, grappes, n_tirages=500)     # ordre des lignes sans effet
    assert a == pytest.approx(b)
    assert a["ic95_bas_pct"] <= a["gain_pct"] <= a["ic95_haut_pct"]


def test_moyenne_des_quantiles():
    p = pd.DataFrame({"q10": [0.6], "prediction": [1.0], "q90": [1.7]})
    assert moyenne_des_quantiles(p).iloc[0] == pytest.approx(1.1)
