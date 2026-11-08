"""US21 (entraînement final) : refus de 2025, apprentissage et plis internes, variables, rechargement."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.dataset import charger_liste_blanche  # noqa: E402
from agroprevision.explain import INTERDITES  # noqa: E402
from agroprevision.features import COLONNES_SEQUENCE  # noqa: E402
from agroprevision.final import (  # noqa: E402
    apprentissage_final,
    charger,
    charger_jeu_sans_2025,
    dernier_paquet,
    entrainer_final,
    nom_version,
    plis_internes,
    sauvegarder,
    variables_du_modele,
)
from agroprevision.models.ridge import preparer_X  # noqa: E402

MANIFESTE = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")
GRILLE_GRU = [{"taille_cachee": 8, "couches": 1, "taux": 0.01}]
GRILLE_LGBM = [{"num_leaves": 4, "min_child_samples": 20, "learning_rate": 0.1, "n_estimators": 30}]


@pytest.fixture(scope="module")
def jeu():
    return charger_jeu_sans_2025()


def test_2025_absente_et_refusee(jeu):
    assert (jeu["annee"] < 2025).all()
    for n in (2025, 2026):
        with pytest.raises(ValueError):
            apprentissage_final(MANIFESTE, n)
    annee = MANIFESTE.set_index("id_obs")["annee"]
    assert set(annee.loc[apprentissage_final(MANIFESTE)]) == {2022, 2023, 2024}
    assert set(annee.loc[apprentissage_final(MANIFESTE, 2024)]) == {2022, 2023}


def test_plis_internes_dans_l_apprentissage():
    app = apprentissage_final(MANIFESTE, 2024)
    plis = plis_internes(MANIFESTE, app)
    assert len(plis) == 6
    for a, v in plis:
        assert not a.intersection(v).size and v.difference(app).empty and a.difference(app).empty


def test_variables_ordonnees_sans_interdite():
    config = charger_liste_blanche()
    gru = variables_du_modele("gru", "tout", config)
    assert gru[-len(COLONNES_SEQUENCE):] == COLONNES_SEQUENCE
    sans = variables_du_modele("gru", "sans_parcelle", config)
    assert set(gru) - set(sans) == set(config["dates"]["d7"]["parcelle"])
    for v in (gru, sans, variables_du_modele("lightgbm_quantile", "tout", config)):
        assert not set(v) & set(INTERDITES)
    with pytest.raises(ValueError):
        variables_du_modele("ridge", "tout", config)


@pytest.mark.parametrize("modele,grille", [("gru", GRILLE_GRU), ("lightgbm_quantile", GRILLE_LGBM)])
def test_rechargement_memes_predictions(jeu, tmp_path, modele, grille):
    paquet = entrainer_final(jeu, MANIFESTE, modele, "tout", jusqu_a_annee=2023, grille=grille)
    assert paquet.metadonnees["annees_apprentissage"] == [2022] and np.isfinite(paquet.Q)
    assert paquet.fond.index.isin(apprentissage_final(MANIFESTE, 2023)).all()        # fond pris dans l'apprentissage
    X = preparer_X(jeu[jeu["annee"] == 2023].head(20), paquet.variables)
    dossier = tmp_path / nom_version(paquet, "abcdef0123")
    meta = sauvegarder(paquet, dossier, "abcdef0123", {"x": "y"})
    assert meta["sha256_paquet"] and "parcelle_id" not in str(meta["variables"])
    recharge = charger(dossier)
    np.testing.assert_array_equal(paquet.predict(X), recharge.predict(X))
    np.testing.assert_array_equal(paquet.sortie_brute(X), recharge.sortie_brute(X))
    (dossier / "paquet.joblib").write_bytes(b"modifie")
    with pytest.raises(ValueError):
        charger(dossier)                                                              # paquet altéré refusé


def test_dernier_paquet_par_date_et_non_par_nom(tmp_path):
    for nom, date_utc in (("m-aaaaaaa", "2026-10-28T12:00:00Z"), ("m-zzzzzzz", "2026-10-28T09:00:00Z")):
        (tmp_path / nom).mkdir()
        (tmp_path / nom / "metadonnees.json").write_text(f'{{"date_utc": "{date_utc}"}}', encoding="utf-8")
    assert dernier_paquet("m-*", tmp_path).name == "m-aaaaaaa"
    with pytest.raises(FileNotFoundError):
        dernier_paquet("absent-*", tmp_path)
