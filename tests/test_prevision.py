"""US21 (chaîne de prévision) : mêmes variables qu'à l'entraînement, troncature à d7, schéma strict,
série inexploitable refusée, quantiles calibrés triés et ≥ 0, regroupements additifs, agrégat à la main."""

import copy
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.explain import joueurs_gru, shapley_permutations  # noqa: E402
from agroprevision.final import charger_jeu_sans_2025, entrainer_final  # noqa: E402
from agroprevision.models.ridge import preparer_X  # noqa: E402
from agroprevision.prevision import (  # noqa: E402
    EXEMPLE,
    N_PERMUTATIONS,
    DecadeNdvi,
    EntreeParcelle,
    SerieInexploitable,
    agreger_cooperatives,
    construire_entree,
    contributions,
    entrees_depuis_fichiers,
    mesurer,
    prevoir,
    quantiles_calibres,
    regrouper,
)

MANIFESTE = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")


def entree_depuis_fichiers(parcelles: pd.DataFrame, ndvi: pd.DataFrame, id_obs: str) -> EntreeParcelle:
    entrees, refus = entrees_depuis_fichiers(parcelles[parcelles["id_obs"] == id_obs], ndvi)
    assert not refus
    return entrees[0]


@pytest.fixture(scope="module")
def donnees():
    parcelles = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    parcelles, ndvi = parcelles[parcelles["annee"] < 2025], ndvi[ndvi["annee"] < 2025]
    return parcelles, ndvi, charger_jeu_sans_2025()


@pytest.fixture(scope="module")
def paquet(donnees):
    return entrainer_final(donnees[2], MANIFESTE, "gru", "tout", jusqu_a_annee=2023,
                           grille=[{"taille_cachee": 8, "couches": 1, "taux": 0.01}])


def test_memes_variables_qu_a_l_entrainement(donnees, paquet):
    parcelles, ndvi, jeu = donnees
    ids = jeu[jeu["annee"] == 2024].index[:15]
    X = preparer_X(pd.concat([construire_entree(entree_depuis_fichiers(parcelles, ndvi, i)) for i in ids],
                             ignore_index=True), paquet.variables)
    attendu = preparer_X(jeu.loc[ids], paquet.variables).reset_index(drop=True)
    pd.testing.assert_frame_equal(X, attendu, check_dtype=False, atol=1e-9)


def test_troncature_les_decades_8_a_12_ne_changent_rien(donnees):
    parcelles, ndvi, jeu = donnees
    e = entree_depuis_fichiers(parcelles, ndvi, jeu[jeu["annee"] == 2023].index[0])
    sans_futur = e.model_copy(update={"ndvi": [d for d in e.ndvi if d.decade <= 7]})
    futur_absurde = e.model_copy(update={"ndvi": [d if d.decade <= 7 else DecadeNdvi(
        decade=d.decade, ndvi=0.99, couverture_nuageuse_pct=0) for d in e.ndvi]})
    reference = construire_entree(e)
    pd.testing.assert_frame_equal(reference, construire_entree(sans_futur))
    pd.testing.assert_frame_equal(reference, construire_entree(futur_absurde))


@pytest.mark.parametrize("modif", [
    {"culture": "Riz"}, {"latitude": 20.0}, {"surface_ha": 0.0}, {"type_sol": "inconnu"},
    {"semence_certifiee": "oui"}, {"date_semis": date(2023, 7, 1)}, {"champ_inconnu": 1},
    {"ndvi": [{"decade": 1, "ndvi": 0.2, "couverture_nuageuse_pct": 0}] * 2},
    {"ndvi": [{"decade": 1, "ndvi": 1.5, "couverture_nuageuse_pct": 0}]},
])
def test_refus_hors_schema(modif):
    with pytest.raises(ValidationError):
        EntreeParcelle(**(EXEMPLE.model_dump() | modif))


def test_serie_inexploitable_refusee():
    sans_d4 = EXEMPLE.model_copy(update={"ndvi": [d for d in EXEMPLE.ndvi if d.decade != 4]})
    un_seul = EXEMPLE.model_copy(update={"ndvi": [DecadeNdvi(decade=k, ndvi=0.3 if k == 7 else None,
                                                             couverture_nuageuse_pct=90) for k in range(1, 8)]})
    for e in (sans_d4, un_seul):
        with pytest.raises(SerieInexploitable):
            construire_entree(e)


def test_quantiles_calibres_tries_positifs_et_q_applique(paquet):
    X = preparer_X(construire_entree(EXEMPLE), paquet.variables)
    q = quantiles_calibres(paquet, X).iloc[0]
    assert 0 <= q["q10"] <= q["q50"] <= q["q90"]
    assert q["q10"] == pytest.approx(max(0.0, q["q10_brut"] - paquet.Q))
    assert q["q90"] == pytest.approx(q["q90_brut"] + paquet.Q)
    large = paquet.__class__(**{**paquet.__dict__, "Q": paquet.Q + 0.5})
    assert quantiles_calibres(large, X).iloc[0]["q90"] == pytest.approx(q["q90"] + 0.5)


def test_regroupement_somme_et_additivite(paquet):
    c = pd.DataFrame({"culture": [0.1], "variete": [-0.3], "ndvi_d7": [0.2], "ndvi_seq_d7": [0.05], "x": [1.0]})
    r = regrouper(c)
    assert r.loc[0, "culture et variété"] == pytest.approx(-0.2) and r.loc[0, "NDVI de fin de période"] == pytest.approx(0.25)
    assert set(r.columns) == {"x", "culture et variété", "NDVI de fin de période"}
    s = prevoir(paquet, [EXEMPLE])[0]
    X = preparer_X(construire_entree(EXEMPLE), paquet.variables)
    brut, base = contributions(paquet, X)
    np.testing.assert_allclose(regrouper(brut).sum(axis=1), brut.sum(axis=1))           # somme conservée
    assert s["explication"]["q50_brut"] == pytest.approx(paquet.sortie_brute(X)[0, 1], abs=1e-5)
    assert len(s["explication"]["facteurs"]) == 3 and "pas la largeur" in s["explication"]["note"]
    assert not {"culture", "variete", "ndvi_d7", "ndvi_seq_d7"} & {f["facteur"] for f in s["explication"]["facteurs"]}
    assert all(f["nom"] != f["facteur"] for f in s["explication"]["facteurs"])          # noms lisibles


def test_explication_rapide_identique_a_l_ancienne(donnees, paquet):
    """Consigne 14 : lignes hybrides évaluées sans être construites ; mêmes tirages, mêmes contributions."""
    jeu = donnees[2]
    a_2024 = jeu[jeu["annee"] == 2024]
    ids = a_2024.index[:110].union(a_2024.index[a_2024["engrais_kg_ha"].isna()][:5])   # engrais manquant inclus
    X = preparer_X(jeu.loc[ids], paquet.variables)
    assert len(X) >= 110 and X["engrais_kg_ha"].isna().any()
    fond, joueurs = paquet.fond[paquet.variables], joueurs_gru(paquet.variables)

    def comparer(modele):
        lent = shapley_permutations(lambda D: modele.sortie_brute(D)[:, 1], X, fond, joueurs, N_PERMUTATIONS, 42)
        vite = shapley_permutations(lambda D: modele.sortie_brute(D)[:, 1], X, fond, joueurs, N_PERMUTATIONS, 42,
                                    predire_hybrides=lambda x, f, s, d: modele.sortie_brute_hybrides(x, f, s, d)[:, 1])
        assert np.max(np.abs(lent[0].to_numpy() - vite[0].to_numpy())) <= 1e-6
        assert np.max(np.abs(lent[1] - vite[1])) <= 1e-6
        np.testing.assert_allclose(vite[0].sum(axis=1) + vite[1], modele.sortie_brute(X)[:, 1], atol=1e-5)   # additivité

    comparer(paquet.modele)
    sans_imputation = copy.deepcopy(paquet.modele)                  # branche sans imputation croisée
    sans_imputation.imputeur_.actif_ = False
    comparer(sans_imputation)
    with pytest.raises(ValueError, match="mêmes colonnes"):
        paquet.modele.sortie_brute_hybrides(X.iloc[[0]], fond.iloc[:, :-1], np.zeros(2, dtype=int),
                                            np.zeros((2, X.shape[1]), dtype=bool))
    assert "_cache_hybrides" in paquet.modele.__dict__ and "_cache_hybrides" not in paquet.modele.__getstate__()


def test_explication_lightgbm(donnees):
    paquet = entrainer_final(donnees[2], MANIFESTE, "lightgbm_quantile", "tout", jusqu_a_annee=2023,
                             grille=[{"num_leaves": 4, "min_child_samples": 20, "learning_rate": 0.1, "n_estimators": 30}])
    s = prevoir(paquet, [EXEMPLE])[0]
    X = preparer_X(construire_entree(EXEMPLE), paquet.variables)
    assert s["explication"]["q50_brut"] == pytest.approx(paquet.sortie_brute(X)[0, 1], abs=1e-6)
    assert s["q10"] <= s["q50"] <= s["q90"]


def test_agregat_cas_fait_a_la_main():
    cles = ("parcelle_id", "cooperative", "annee", "surface_ha", "q50", "q10_brut", "q90_brut")
    p = [dict(zip(cles, v)) for v in [("a", "C1", 2024, 2.0, 1.0, 0.4, 2.2), ("b", "C1", 2024, 1.0, 0.5, 0.2, 0.8),
                                      ("c", "C2", 2024, 3.0, 2.0, 1.0, 3.0)]]
    g = agreger_cooperatives(p).set_index("cooperative")
    assert g.loc["C1", "somme_medianes_t"] == pytest.approx(2 * 1.0 + 1 * 0.5)
    assert g.loc["C1", "estimateur_moyenne_t"] == pytest.approx(2 * (0.4 + 1 + 2.2) / 3 + 1 * (0.2 + 0.5 + 0.8) / 3)
    assert g.loc["C2", "somme_medianes_t"] == pytest.approx(6.0) and g.loc["C1", "n_parcelles"] == 2
    assert "pas la médiane de la somme" in g.loc["C1", "note"]


def test_mesure_du_temps():
    m = mesurer(lambda: None, n=100)
    assert m["n_appels"] == 100 and 0 <= m["mediane_s"] <= m["p90_s"]


def test_entrees_depuis_fichiers_compte_les_refus(donnees):
    parcelles, ndvi, _ = donnees
    p = parcelles[parcelles["annee"] == 2023].head(3).copy()
    p.loc[p.index[0], "culture"] = "Riz"                                  # hors schéma
    sans_serie = ndvi[ndvi["parcelle_id"] != p.iloc[1]["parcelle_id"]]   # série absente
    entrees, refus = entrees_depuis_fichiers(p, sans_serie)
    assert len(entrees) == 1 and set(refus) == set(p["id_obs"].iloc[:2])
