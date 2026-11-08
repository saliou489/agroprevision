"""US18 (SHAP) : 3 facteurs à la main, Shapley exact sur un cas linéaire, additivité, refus de T,
variables interdites absentes, reproductibilité (graine)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche, variables  # noqa: E402
from agroprevision.explain import (  # noqa: E402
    INTERDITES,
    importance_globale,
    joueurs_gru,
    shap_lgbm,
    shapley_permutations,
    top_k,
    verifier_explicables,
    verifier_variables,
)
from agroprevision.features import COLONNES_SEQUENCE  # noqa: E402
from agroprevision.models.lightgbm_quantile import QuantilesLGBM  # noqa: E402
from agroprevision.models.ridge import preparer_X  # noqa: E402


def lineaire(D: pd.DataFrame) -> np.ndarray:
    return (2 * D["x1"] - 3 * D["x2"] + D["x3"]).to_numpy()


def test_top_k_cas_fait_a_la_main():
    c = pd.Series({"a": 0.1, "b": -0.5, "c": 0.3, "d": -0.05})
    t = top_k(c)
    assert t["variable"].tolist() == ["b", "c", "a"]
    assert t["contribution"].tolist() == [-0.5, 0.3, 0.1]
    assert t["sens"].tolist() == ["baisse", "hausse", "hausse"]
    assert top_k(pd.Series({"u": 0.2, "v": -0.2}), k=1)["variable"].tolist() == ["u"]   # égalité : ordre d'origine


def test_shapley_exact_sur_un_modele_lineaire_avec_un_joueur_groupe():
    X = pd.DataFrame({"x1": [1.0, 4.0], "x2": [2.0, 0.0], "x3": [5.0, -1.0]})
    fond = pd.DataFrame({"x1": [0.5], "x2": [1.0], "x3": [2.0]})
    joueurs = {"g": ["x1", "x2"], "x3": ["x3"]}
    phi, base = shapley_permutations(lineaire, X, fond, joueurs, n_permutations=7, graine=3)
    # modèle additif, fond d'une ligne : Shapley = effet de chaque joueur seul, quel que soit l'ordre
    np.testing.assert_allclose(phi["g"], [2 * 0.5 - 3 * 1.0, 2 * 3.5 - 3 * -1.0])
    np.testing.assert_allclose(phi["x3"], [3.0, -3.0])
    np.testing.assert_allclose(phi.sum(axis=1) + base, lineaire(X))     # additivité


def test_additivite_reproductibilite_et_graine_sur_un_modele_non_additif():
    rng = np.random.default_rng(0)
    fond = pd.DataFrame(rng.normal(size=(30, 3)), columns=["x1", "x2", "x3"])
    X = pd.DataFrame(rng.normal(size=(4, 3)), columns=["x1", "x2", "x3"])
    def produit(D):
        return (D["x1"] * D["x2"] + D["x3"]).to_numpy()
    joueurs = {c: [c] for c in X.columns}
    a, base = shapley_permutations(produit, X, fond, joueurs, 20, graine=1)
    b, _ = shapley_permutations(produit, X, fond, joueurs, 20, graine=1)
    c, _ = shapley_permutations(produit, X, fond, joueurs, 20, graine=2)
    pd.testing.assert_frame_equal(a, b)                                  # même graine, mêmes valeurs
    assert not np.allclose(a.to_numpy(), c.to_numpy())                  # autre graine : autre tirage
    np.testing.assert_allclose(a.sum(axis=1) + base, produit(X))


def test_colonne_sans_joueur_refusee():
    X = pd.DataFrame({"x1": [1.0], "x2": [1.0], "x3": [1.0]})
    with pytest.raises(ValueError):
        shapley_permutations(lineaire, X, X, {"x1": ["x1"], "x2": ["x2"]})


def test_refus_de_2025():
    jeu = pd.DataFrame({"annee": [2022, 2025]}, index=["a", "b"])
    verifier_explicables(jeu, pd.Index(["a"]))
    with pytest.raises(ValueError):
        verifier_explicables(jeu, pd.Index(["a", "b"]))


def test_variables_interdites_absentes_des_joueurs():
    tout = variables(charger_liste_blanche(), "d7", "tout")
    joueurs = joueurs_gru(tout + COLONNES_SEQUENCE)
    assert not set(joueurs) & set(INTERDITES)
    assert [f"ndvi_seq_d{k}" for k in range(1, 8)] == list(joueurs)[-7:]
    assert "ndvi_d7" in joueurs and joueurs["ndvi_d7"] == ["ndvi_d7"]   # statique distincte de la séquence
    for nom in ("departement", "decade_max_d7"):
        with pytest.raises(ValueError):
            joueurs_gru(tout + [nom])
        with pytest.raises(ValueError):
            verifier_variables([nom])


def test_shap_lgbm_additif_et_par_variable_brute():
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv")
    jeu = jeu[jeu["rendement_exploitable"] & (jeu["annee"] < 2025)]
    tout = variables(charger_liste_blanche(), "d7", "tout")
    X = preparer_X(jeu, tout)
    params = {"num_leaves": 4, "min_child_samples": 20, "learning_rate": 0.1, "n_estimators": 30}
    q50 = QuantilesLGBM(params).fit(X.iloc[:300], jeu["rendement_t_ha"].iloc[:300]).modeles_[1]
    c, base = shap_lgbm(q50, X.iloc[300:340])
    assert sorted(c.columns) == sorted(tout)                            # one-hot regroupé : une colonne par variable
    np.testing.assert_allclose(c.sum(axis=1) + base, q50.predict(X.iloc[300:340]), atol=1e-6)
    imp = importance_globale(c)
    assert imp.sum() == pytest.approx(1.0) and imp.is_monotonic_decreasing


def test_colonne_texte_absente_dans_x_mais_presente_dans_le_fond():
    X = pd.DataFrame({"x1": [1.0], "cat": [np.nan]})
    fond = pd.DataFrame({"x1": [0.0, 2.0], "cat": ["a", "b"]})
    def f(D):
        return (D["x1"] + D["cat"].map({"a": 1.0, "b": 2.0}).fillna(0.0)).to_numpy()
    phi, base = shapley_permutations(f, X, fond, {"x1": ["x1"], "cat": ["cat"]}, 10, graine=0)
    np.testing.assert_allclose(phi.sum(axis=1) + base, f(X))
