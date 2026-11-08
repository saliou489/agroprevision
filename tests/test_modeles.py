"""US13 : références naïves, pipeline Ridge sans fuite, réglage interne, refus de 2025."""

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
    choisir_alpha,
    evaluer,
    mae,
    plis_de_reglage,
    plis_du_protocole,
    r2,
    rmse,
    rmse_par_culture,
    verifier_sans_2025,
)
from agroprevision.models.references import (  # noqa: E402
    ReferenceCulture,
    ReferenceDepartementCulture,
    ReferenceGlobale,
)
from agroprevision.models.ridge import colonnes_categorielles, construire_ridge, preparer_X  # noqa: E402
from agroprevision.partitions import ensembles  # noqa: E402


@pytest.fixture(scope="module")
def donnees():
    jeu = pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv").set_index("id_obs")
    manifeste = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")
    return jeu, manifeste, charger_liste_blanche()


# ---------------- références naïves ----------------
def test_reference_globale():
    X = pd.DataFrame({"culture": ["Mil", "Maïs"]}, index=["a", "b"])
    p = ReferenceGlobale().fit(X, pd.Series([1.0, 3.0], index=X.index)).predict(X)
    assert p.tolist() == [2.0, 2.0]


def test_reference_culture_repli_si_culture_absente_du_pli():
    app = pd.DataFrame({"culture": ["Mil", "Mil", "Niébé"]})
    ref = ReferenceCulture().fit(app, pd.Series([1.0, 2.0, 0.6]))
    p = ref.predict(pd.DataFrame({"culture": ["Mil", "Maïs"]}))
    assert p.tolist() == pytest.approx([1.5, (1.0 + 2.0 + 0.6) / 3])   # Maïs absent -> moyenne globale


def test_reference_departement_culture_couple_connu_absent_et_culture_absente():
    app = pd.DataFrame({"departement": ["Bambey", "Bambey", "Fatick", "Fatick"],
                        "culture": ["Mil", "Mil", "Mil", "Niébé"]})
    ref = ReferenceDepartementCulture().fit(app, pd.Series([1.0, 2.0, 4.0, 0.6]))
    test = pd.DataFrame({"departement": ["Bambey", "Fatick", "Kaolack", "Bambey"],
                         "culture": ["Mil", "Niébé", "Mil", "Maïs"]})
    assert ref.predict(test).tolist() == pytest.approx([
        1.5,                                   # couple connu : moyenne de (Bambey, Mil)
        0.6,                                   # couple connu : (Fatick, Niébé)
        (1.0 + 2.0 + 4.0) / 3,                 # département absent -> moyenne du Mil
        (1.0 + 2.0 + 4.0 + 0.6) / 4])          # culture absente -> moyenne globale
    assert ref.niveau(test).tolist() == ["couple", "couple", "culture", "globale"]


def test_reference_departement_culture_apprise_sur_l_apprentissage_seul(donnees):
    """Sous D, la moyenne d'un couple est celle des seules lignes d'apprentissage (2022 et 2024)."""
    jeu, manifeste, _ = donnees
    r = evaluer(jeu, manifeste, "D", "reference_departement_culture", ["culture"])
    app, _ = ensembles(manifeste, "D", None)
    dep = manifeste.set_index("id_obs")["departement"]
    ligne = r.predictions[r.predictions["niveau_reference"] == "couple"].iloc[0]
    d, c = dep[ligne["id_obs"]], ligne["culture"]
    attendu = jeu.loc[[i for i in app if dep[i] == d and jeu.loc[i, "culture"] == c], "rendement_t_ha"].mean()
    assert ligne["prediction"] == pytest.approx(attendu)
    assert r.par_pli.loc[0, "n_repli"] == (r.predictions["niveau_reference"] != "couple").sum()


def test_reference_departement_culture_repli_total_en_validation_spatiale(donnees):
    """Sous S, le département testé n'est jamais appris : 100 % de repli, identique à la référence culture."""
    jeu, manifeste, _ = donnees
    dc = evaluer(jeu, manifeste, "S", "reference_departement_culture", ["culture"])
    c = evaluer(jeu, manifeste, "S", "reference_culture", ["culture"])
    assert (dc.par_pli["pct_repli"] == 100).all()
    np.testing.assert_allclose(dc.predictions["prediction"], c.predictions["prediction"])


def test_reference_departement_culture_refuse_2025(donnees):
    jeu, manifeste, _ = donnees
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "T", "reference_departement_culture", ["culture"])


# ---------------- pipeline Ridge : aucune fuite ----------------
def test_imputeur_et_scaler_n_apprennent_que_l_apprentissage():
    app = pd.DataFrame({"engrais": [10.0, np.nan, 30.0], "culture": ["Mil", None, "Mil"]})
    test = pd.DataFrame({"engrais": [1000.0, np.nan], "culture": ["Maïs", "Mil"]})   # valeurs extrêmes
    m = construire_ridge(app, alpha=1.0).fit(app, pd.Series([1.0, 2.0, 3.0]))
    num = m.named_steps["preparation"].named_transformers_["num"]
    assert num.named_steps["imputer"].statistics_[0] == pytest.approx(20.0)        # médiane de 10 et 30
    assert num.named_steps["scaler"].mean_[0] == pytest.approx(20.0)               # 10, 20 (imputé), 30
    m.predict(test)                                                                # Maïs jamais vu : ignoré
    assert m.named_steps["preparation"].named_transformers_["num"].named_steps["scaler"].mean_[0] == pytest.approx(20.0)


def test_preparer_X_et_colonnes_categorielles():
    jeu = pd.DataFrame({"culture": ["Mil"], "variete_manquant": [True], "ndvi_d7": [0.5]})
    X = preparer_X(jeu, ["culture", "variete_manquant", "ndvi_d7"])
    assert X["variete_manquant"].tolist() == [1.0] and colonnes_categorielles(X) == ["culture"]


# ---------------- protocoles et 2025 ----------------
def test_t_et_2025_refuses(donnees):
    jeu, manifeste, _ = donnees
    with pytest.raises(ValueError):
        plis_du_protocole("T")
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "T", "reference_culture", ["culture"])
    with pytest.raises(ValueError):
        verifier_sans_2025(jeu, jeu.index[jeu["annee"] == 2025][:1])


@pytest.mark.parametrize("protocole", PROTOCOLES_US13)
def test_reglage_dans_l_apprentissage_jamais_dans_le_test(donnees, protocole):
    jeu, manifeste, _ = donnees
    for pli in plis_du_protocole(protocole):
        app, test = ensembles(manifeste, protocole, pli)
        plis = plis_de_reglage(manifeste, protocole, app)
        assert plis
        for a, v in plis:
            assert a.union(v).isin(app).all() and not a.union(v).isin(test).any()
            assert (jeu.loc[a.union(v), "annee"] != 2025).all()
            if protocole == "D":
                assert (jeu.loc[a.union(v), "annee"] != 2023).all()           # année sèche hors réglage


def test_reproductibilite_meme_scores(donnees):
    jeu, manifeste, config = donnees
    v = variables(config, "d7", "ndvi_seul")
    a = evaluer(jeu, manifeste, "D", "ridge", v, grille=(0.1, 1.0, 10.0))
    b = evaluer(jeu, manifeste, "D", "ridge", v, grille=(0.1, 1.0, 10.0))
    pd.testing.assert_frame_equal(a.par_pli, b.par_pli)
    assert a.alphas == b.alphas


def test_ndvi_max_d7_jamais_entree_du_modele(donnees):
    _, _, config = donnees
    for c in ("ndvi_seul", "climat_pratiques", "tout"):
        assert "ndvi_max_d7" not in variables(config, "d7", c)


# ---------------- métriques et erreurs ----------------
def test_metriques_valeurs_connues():
    y, p = np.array([1.0, 2.0, 3.0]), np.array([1.0, 2.0, 5.0])
    assert rmse(y, p) == pytest.approx(np.sqrt(4 / 3)) and mae(y, p) == pytest.approx(2 / 3)
    assert r2(y, y) == pytest.approx(1.0)
    pred = pd.DataFrame({"culture": ["Mil", "Mil", "Maïs"], "y": [1.0, 2.0, 2.0], "prediction": [1.0, 2.0, 3.0]})
    assert rmse_par_culture(pred).to_dict() == pytest.approx({"Maïs": 1.0, "Mil": 0.0})


def test_erreurs_explicites(donnees):
    jeu, manifeste, _ = donnees
    with pytest.raises(ValueError):
        choisir_alpha(jeu, ["culture"], "rendement_t_ha", [])
    with pytest.raises(ValueError):
        evaluer(jeu, manifeste, "D", "foret_magique", ["culture"])
