"""US14 : engrais par culture, bornage à 0, non-croisement, pinball et couverture, LightGBM."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.models.evaluation import (  # noqa: E402
    PROTOCOLES_US13,
    evaluer,
    metriques_quantiles,
    plis_de_reglage,
    plis_du_protocole,
)
from agroprevision.models.lightgbm_quantile import (  # noqa: E402
    QuantilesLGBM,
    choisir_params,
    couverture,
    pinball,
)
from agroprevision.models.preparation import ImputeurParCulture, borner_et_ordonner  # noqa: E402
from agroprevision.models.ridge import construire_ridge  # noqa: E402
from agroprevision.partitions import ensembles  # noqa: E402

PETITE_GRILLE = ({"num_leaves": 4, "min_child_samples": 20, "learning_rate": 0.1, "n_estimators": 30},
                 {"num_leaves": 8, "min_child_samples": 10, "learning_rate": 0.1, "n_estimators": 30})


@pytest.fixture(scope="module")
def donnees():
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")
    return jeu, manifeste, charger_liste_blanche()


# ---------------- engrais : médiane par culture, apprise sur l'apprentissage seul ----------------
def test_mediane_par_culture_et_repli_global():
    app = pd.DataFrame({"culture": ["Mil", "Mil", "Mil", "Maïs"], "engrais_kg_ha": [10.0, 30.0, np.nan, 200.0]})
    imp = ImputeurParCulture().fit(app)
    test = pd.DataFrame({"culture": ["Mil", "Maïs", "Niébé"], "engrais_kg_ha": [np.nan, np.nan, np.nan]})
    # Mil -> 20 (médiane de 10 et 30) ; Maïs -> 200 ; Niébé absent de l'apprentissage -> médiane globale 30
    assert imp.transform(test)["engrais_kg_ha"].tolist() == [20.0, 200.0, 30.0]


def test_mediane_n_apprend_pas_sur_le_test():
    app = pd.DataFrame({"culture": ["Mil", "Mil"], "engrais_kg_ha": [10.0, 30.0]})
    imp = ImputeurParCulture().fit(app)
    test = pd.DataFrame({"culture": ["Mil", "Mil"], "engrais_kg_ha": [1000.0, np.nan]})   # 1000 ne doit rien changer
    assert imp.transform(test)["engrais_kg_ha"].tolist() == [1000.0, 20.0] and imp.medianes_ == {"Mil": 20.0}


def test_imputeur_sans_effet_sans_engrais():
    X = pd.DataFrame({"culture": ["Mil"], "ndvi_d7": [0.5]})
    assert ImputeurParCulture().fit(X).transform(X).equals(X)


def test_ridge_contient_l_imputeur_par_culture():
    X = pd.DataFrame({"culture": ["Mil", "Mil", "Maïs"], "engrais_kg_ha": [10.0, np.nan, 50.0]})
    m = construire_ridge(X, 1.0).fit(X, pd.Series([1.0, 2.0, 3.0]))
    assert m.named_steps["engrais_par_culture"].medianes_ == {"Maïs": 50.0, "Mil": 10.0}


# ---------------- bornage à 0 et non-croisement ----------------
def test_bornage_et_tri_des_quantiles():
    Q = np.array([[0.5, 0.3, 0.9], [-0.2, 0.1, -0.1]])
    assert borner_et_ordonner(Q).tolist() == [[0.3, 0.5, 0.9], [0.0, 0.0, 0.1]]
    assert borner_et_ordonner(np.array([-1.0, 2.0])).tolist() == [0.0, 2.0]


# ---------------- pinball et couverture calculées à la main ----------------
def test_pinball_et_couverture_a_la_main():
    y, q = np.array([1.0, 2.0, 3.0]), np.array([2.0, 2.0, 2.0])
    # q10 : e = -1, 0, +1 -> pertes 0,9 ; 0 ; 0,1 -> moyenne 1/3
    assert pinball(y, q, 0.1) == pytest.approx(1.0 / 3)
    # q90 : pertes 0,1 ; 0 ; 0,9 -> moyenne 1/3 ; q50 : 0,5 ; 0 ; 0,5 -> 1/3
    assert pinball(y, q, 0.9) == pytest.approx(1.0 / 3) and pinball(y, q, 0.5) == pytest.approx(1.0 / 3)
    assert couverture(y, np.array([0.5, 2.5, 2.5]), np.array([1.5, 3.0, 3.5])) == pytest.approx(2 / 3)
    m = metriques_quantiles(y, np.column_stack([q - 1, q, q + 1]))
    assert m["couverture_80"] == pytest.approx(1.0) and m["largeur_80"] == pytest.approx(2.0)


# ---------------- LightGBM : sorties, réglage, 2025, reproductibilité ----------------
def test_quantiles_lgbm_ordonnes_et_positifs(donnees):
    jeu, _, config = donnees
    v = variables(config, "d7", "tout")
    ok = jeu[jeu["rendement_exploitable"] & (jeu["annee"] < 2025)]
    Q = QuantilesLGBM(PETITE_GRILLE[0]).fit(ok[v].head(400), ok["rendement_t_ha"].head(400)).predict(ok[v].tail(100))
    assert Q.shape == (100, 3) and (Q >= 0).all() and (np.diff(Q, axis=1) >= 0).all()


@pytest.mark.parametrize("protocole", PROTOCOLES_US13)
def test_reglage_lgbm_dans_l_apprentissage(donnees, protocole):
    """Les plis de réglage (communs à Ridge et LightGBM) ne touchent jamais le test évalué ni 2025."""
    jeu, manifeste, _ = donnees
    for pli in plis_du_protocole(protocole):
        app, test = ensembles(manifeste, protocole, pli)
        for a, v in plis_de_reglage(manifeste, protocole, app):
            assert a.union(v).isin(app).all() and not a.union(v).isin(test).any()
            assert (jeu.loc[a.union(v), "annee"] != 2025).all()


def test_lgbm_refuse_2025(donnees):
    jeu, manifeste, config = donnees
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "T", "lightgbm_quantile", variables(config, "d7", "ndvi_seul"))


def test_lgbm_reproductible_et_metriques(donnees):
    jeu, manifeste, config = donnees
    v = variables(config, "d7", "ndvi_seul")
    a = evaluer(jeu, manifeste, "D", "lightgbm_quantile", v, grille_lgbm=PETITE_GRILLE)
    b = evaluer(jeu, manifeste, "D", "lightgbm_quantile", v, grille_lgbm=PETITE_GRILLE)
    pd.testing.assert_frame_equal(a.par_pli, b.par_pli)
    assert a.alphas == b.alphas
    for c in ("pinball_q10", "pinball_q50", "pinball_q90", "couverture_80", "largeur_80"):
        assert c in a.par_pli.columns
    assert (a.predictions[["q10", "prediction", "q90"]] >= 0).all().all()
    assert (a.predictions["q10"] <= a.predictions["prediction"]).all()
    assert (a.predictions["prediction"] <= a.predictions["q90"]).all()


def test_ridge_et_references_bornes_a_zero(donnees):
    jeu, manifeste, config = donnees
    r = evaluer(jeu, manifeste, "D", "ridge", variables(config, "d7", "ndvi_seul"), grille=(0.1,))
    assert (r.predictions["prediction"] >= 0).all()          # US13 donnait 3 valeurs négatives ici


def test_choisir_params_sans_pli():
    with pytest.raises(ValueError):
        choisir_params(pd.DataFrame(), [], "y", [])


# ---------------- critère préenregistré decade_max_d7 (D-45) ----------------
def test_decision_du_critere():
    from agroprevision.models.critere import decision
    assert decision(0.01, 0.005) is True                 # faible importance ET pas de dégradation -> retirer
    assert decision(0.01, 0.02) is False                 # dégradation > 1 % -> garder
    assert decision(0.05, -0.01) is False                # importance >= 2 % -> garder


def test_calcul_du_critere_sans_2023_ni_2025(donnees):
    from agroprevision.models.critere import calculer_critere
    jeu, manifeste, config = donnees
    # variables telles qu'au moment de la décision D-45 : « tout » + decade_max_d7 (retirée ensuite)
    r = calculer_critere(jeu, manifeste, variables(config, "d7", "tout") + ["decade_max_d7"], grille=PETITE_GRILLE[:1])
    assert len(r["par_pli"]) == 6 and 0 <= r["part_shap_moyenne"] <= 1
    assert isinstance(r["retirer"], bool)
    # le critère n'a vu ni 2023 ni 2025 : les effectifs de test valent ceux des plis S sans 2023
    s_sans_2023 = sum(int((jeu.loc[ensembles(manifeste, "S", k)[1], "annee"] != 2023).sum()) for k in range(1, 7))
    assert sum(p["n_test"] for p in r["par_pli"]) == s_sans_2023
