"""US15 (GRU) et MET-06 : séquence causale, tenseurs, reproductibilité, 2025, bornage, production."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.features import COLONNES_SEQUENCE, sequences_ndvi_d7  # noqa: E402
from agroprevision.models.evaluation import evaluer  # noqa: E402
from agroprevision.models.gru import QuantilesGRU, choisir_params_gru, separer  # noqa: E402

PARAMS = {"taille_cachee": 8, "couches": 1, "taux": 0.01}


@pytest.fixture(scope="module")
def donnees():
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").merge(
        sequences_ndvi_d7(ndvi), on=["parcelle_id", "annee"], validate="one_to_one").set_index("id_obs")
    config = charger_liste_blanche()
    return jeu, ndvi, pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv"), \
        variables(config, "d7", "tout") + COLONNES_SEQUENCE


def test_sequence_sans_fuite_des_decades_8_a_12(donnees):
    """La séquence d1-7 est identique avec ou sans les décades 8 à 12 dans les données."""
    _, ndvi, _, _ = donnees
    complete = sequences_ndvi_d7(ndvi)
    tronquee = sequences_ndvi_d7(ndvi[ndvi["decade"] <= 7])
    pd.testing.assert_frame_equal(complete, tronquee)
    futur = ndvi.copy()
    futur.loc[futur["decade"] > 7, "ndvi"] = 0.99                       # futur arbitraire
    pd.testing.assert_frame_equal(complete, sequences_ndvi_d7(futur))


def test_forme_des_tenseurs(donnees):
    jeu, _, _, v = donnees
    statiques, seq = separer(jeu[v].head(5))
    assert seq.shape == (5, 7, 3) and not set(COLONNES_SEQUENCE) & set(statiques.columns)


def _petit_jeu(jeu, v):
    ok = jeu[jeu["rendement_exploitable"] & (jeu["annee"] < 2025)]
    return ok[v].iloc[:300], ok["rendement_t_ha"].iloc[:300], ok[v].iloc[300:360]


def test_reproductibilite_bornage_et_non_croisement(donnees):
    jeu, _, _, v = donnees
    X, y, X_test = _petit_jeu(jeu, v)
    a = QuantilesGRU(PARAMS).fit(X, y).predict(X_test)
    b = QuantilesGRU(PARAMS).fit(X, y).predict(X_test)
    np.testing.assert_array_equal(a, b)                                  # même graine, mêmes sorties
    assert a.shape == (60, 3) and (a >= 0).all() and (np.diff(a, axis=1) >= 0).all()


def test_statistiques_apprises_sur_l_apprentissage_seul(donnees):
    jeu, _, _, v = donnees
    X, y, _ = _petit_jeu(jeu, v)
    m = QuantilesGRU(PARAMS).fit(X, y)
    assert m.moy_y_ == pytest.approx(float(y.mean()))
    _, seq = separer(X)
    np.testing.assert_allclose(m.moy_seq_, seq.mean(axis=(0, 1)), rtol=1e-6)


def test_gru_refuse_2025(donnees):
    jeu, _, manifeste, v = donnees
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "T", "gru", v)


def test_choisir_params_gru_sans_pli():
    with pytest.raises(ValueError):
        choisir_params_gru(pd.DataFrame(), [], "y", [])



def test_evaluer_gru_sur_d_bornes_et_metriques(donnees):
    """Branche « gru » d'evaluer sur D (grille d'une seule combinaison pour rester rapide)."""
    jeu, _, manifeste, v = donnees
    r = evaluer(jeu, manifeste, "D", "gru", v, grille_gru=(PARAMS,), calibration=True)
    assert r.alphas == {None: PARAMS} and len(r.par_pli) == 1
    assert {"couverture_80", "largeur_80", "pinball_q50", "Q", "couverture_80_cal"} <= set(r.par_pli.columns)
    assert (r.predictions["q10_cal"] <= r.predictions["q90_cal"]).all()
    p = r.predictions
    assert (p[["q10", "prediction", "q90"]] >= 0).all().all() and (p["q10"] <= p["q90"]).all()


def test_pinball_interne_dans_le_processus_principal(donnees):
    """Les fonctions évaluées en parallèle par joblib, appelées ici directement (mesure de couverture)."""
    from agroprevision.models.evaluation import plis_de_reglage
    from agroprevision.models.gru import _pinball_interne_gru
    from agroprevision.models.lightgbm_quantile import _pinball_interne
    from agroprevision.partitions import ensembles
    jeu, _, manifeste, v = donnees
    app, _ = ensembles(manifeste, "D", None)
    pli = plis_de_reglage(manifeste, "D", app)[:1]
    statiques = [c for c in v if c not in COLONNES_SEQUENCE]
    assert _pinball_interne_gru(jeu, v, "rendement_t_ha", pli, PARAMS) > 0
    lgbm = {"num_leaves": 4, "min_child_samples": 20, "learning_rate": 0.1, "n_estimators": 20}
    assert _pinball_interne(jeu, statiques, "rendement_t_ha", pli, lgbm) > 0
