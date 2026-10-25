"""Un test par règle de nettoyage (CdC §12.2 : « chaque règle a un test unitaire »)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.cleaning import (  # noqa: E402
    ajouter_series_reconstruites,
    nettoyer_ndvi,
    nettoyer_parcelles,
    reconstruire_serie,
    verifier_jointure,
)


def ligne(i: int = 1, **kw) -> dict:
    """Une ligne parcelle valide ; on écrase ce qu'on veut tester."""
    base = dict(
        id_obs=f"OBS{i}", parcelle_id=f"PAR{i}", cooperative="C1", region="Kaolack",
        departement="Kaolack", latitude=14.0, longitude=-16.0, annee=2023,
        culture="Arachide", variete="Fleur 11", surface_ha=2.0, type_sol="Dior (sableux)",
        pH_sol=6.0, matiere_organique_pct=1.0, date_semis="2023-07-01", pluie_cumul_mm=600.0,
        nb_jours_pluie=40, pause_pluvio_max_j=5, temp_max_moy_c=33.0, engrais_kg_ha=100.0,
        semence_certifiee="Oui", irrigation="Non", appui_technique="Non", rendement_t_ha=1.0)
    base.update(kw)
    return base


def nettoyer(*lignes: dict) -> pd.DataFrame:
    propre, _ = nettoyer_parcelles(pd.DataFrame(lignes))
    return propre


# ---------------- parcelles ----------------
def test_r01_supprime_les_doublons_exacts():
    a = ligne(1)
    propre = nettoyer(a, dict(a), ligne(2))
    assert len(propre) == 2


def test_r02_libelles_culture():
    propre = nettoyer(ligne(1, culture="ARACHIDES", variete=None), ligne(2, culture="MIL ", variete=None),
                      ligne(3, culture="Cowpea", variete=None), ligne(4, culture="Sorgo", variete=None),
                      ligne(5, culture="mais", variete=None))
    assert list(propre["culture"]) == ["Arachide", "Mil", "Niébé", "Sorgho", "Maïs"]


def test_r02_libelle_inconnu_leve_une_erreur():
    with pytest.raises(ValueError):
        nettoyer(ligne(1, culture="Pastèque"))


def test_r03_libelles_region():
    # départements cohérents avec la région saisie : seule l'orthographe est en cause
    propre = nettoyer(ligne(1, region="Fatik", departement="Gossas"), ligne(2, region="KAOLACK "),
                      ligne(3, region="Kafrine", departement="Koungheul"))
    assert list(propre["region"]) == ["Fatick", "Kaolack", "Kaffrine"]


def test_r03b_region_deduite_du_departement():
    # cas réel : « Fatik » saisi pour Bambey, qui est dans la région de Diourbel
    propre, journal = nettoyer_parcelles(pd.DataFrame([ligne(1, region="Fatik", departement="Bambey"),
                                                       ligne(2, region="Kaolack", departement="Nioro du Rip")]))
    assert list(propre["region"]) == ["Diourbel", "Kaolack"]
    assert journal.vers_dataframe().set_index("regle").loc["R03b", "lignes_touchees"] == 1


def test_r03b_departement_manquant_garde_sa_region():
    propre, journal = nettoyer_parcelles(pd.DataFrame([ligne(1, region="Fatick", departement=None)]))
    assert propre.loc[0, "region"] == "Fatick"                       # aucun effacement par NaN
    assert journal.vers_dataframe().set_index("regle").loc["R03b", "lignes_touchees"] == 0


def test_r03b_departement_inconnu_leve_une_erreur():
    with pytest.raises(ValueError):
        nettoyer(ligne(1, departement="Dakar"))


def ndvi_d1(*cles: tuple[str, int, str]) -> pd.DataFrame:
    """NDVI brut réduit à la décade 1 : (parcelle, année, date de la décade 1)."""
    return pd.DataFrame([{"parcelle_id": p, "annee": a, "decade": 1, "date": d} for p, a, d in cles])


def test_r05b_date_semis_reconstruite_depuis_le_ndvi():
    brut = pd.DataFrame([ligne(1, date_semis=None), ligne(2, date_semis="2023-07-01")])
    propre, _ = nettoyer_parcelles(brut, ndvi_d1(("PAR1", 2023, "2023-07-06"), ("PAR2", 2023, "2023-07-02")))
    assert propre.loc[0, "date_semis"] == pd.Timestamp("2023-07-05")
    assert propre["date_semis_reconstruite"].tolist() == [True, False]


def test_r05b_refuse_si_la_relation_est_contredite():
    brut = pd.DataFrame([ligne(1, date_semis=None), ligne(2, date_semis="2023-07-01")])
    with pytest.raises(ValueError):
        nettoyer_parcelles(brut, ndvi_d1(("PAR1", 2023, "2023-07-06"), ("PAR2", 2023, "2023-07-10")))


def test_r05b_annee_aberrante_sans_date_leve_une_erreur():
    brut = pd.DataFrame([ligne(1, annee=2032, date_semis=None)])
    with pytest.raises(ValueError, match="année aberrante sans date de semis"):
        nettoyer_parcelles(brut, ndvi_d1(("PAR1", 2023, "2023-07-06")))


def test_r05b_sans_ndvi_la_date_reste_manquante():
    propre = nettoyer(ligne(1, date_semis=None))
    assert pd.isna(propre.loc[0, "date_semis"]) and not propre.loc[0, "date_semis_reconstruite"]


def test_r04_oui_non():
    propre = nettoyer(ligne(1, semence_certifiee="oui"), ligne(2, semence_certifiee="N"),
                      ligne(3, semence_certifiee="1"), ligne(4, semence_certifiee="0"))
    assert list(propre["semence_certifiee"]) == ["Oui", "Non", "Oui", "Non"]


def test_r05_date_francaise_convertie():
    propre = nettoyer(ligne(1, date_semis="29/06/2023"))
    assert propre.loc[0, "date_semis"] == pd.Timestamp("2023-06-29")


def test_r06_annee_aberrante_reprise_de_la_date_de_semis():
    propre = nettoyer(ligne(1, annee=2032, date_semis="2024-07-05"), ligne(2, annee=1925, date_semis="2022-07-01"))
    assert list(propre["annee"]) == [2024, 2022]


def test_r07a_rendement_kg_vers_t():
    assert nettoyer(ligne(1, rendement_t_ha=903.5)).loc[0, "rendement_t_ha"] == pytest.approx(0.9035)


def test_r07b_surface_m2_vers_ha():
    assert nettoyer(ligne(1, surface_ha=20000.0)).loc[0, "surface_ha"] == pytest.approx(2.0)


def test_r07c_temperature_fahrenheit_vers_celsius():
    assert nettoyer(ligne(1, temp_max_moy_c=91.4)).loc[0, "temp_max_moy_c"] == pytest.approx(33.0)


def test_r07d_pluie_cm_vers_mm():
    assert nettoyer(ligne(1, pluie_cumul_mm=60.2)).loc[0, "pluie_cumul_mm"] == pytest.approx(602.0)


def test_r08_hors_domaine_devient_manquant():
    propre = nettoyer(ligne(1, rendement_t_ha=-1.0), ligne(2, pluie_cumul_mm=9999.0),
                      ligne(3, pluie_cumul_mm=-50.0), ligne(4, pluie_cumul_mm=0.0),
                      ligne(5, pH_sol=65.0), ligne(6, pH_sol=-1.0))
    assert np.isnan(propre.loc[0, "rendement_t_ha"])
    assert propre.loc[1:3, "pluie_cumul_mm"].isna().all()   # 9999, -50 et 0 mm
    assert propre.loc[4:5, "pH_sol"].isna().all()


def test_r09_latitude_longitude_inversees():
    propre = nettoyer(ligne(1, latitude=-16.2, longitude=14.3))
    assert (propre.loc[0, "latitude"], propre.loc[0, "longitude"]) == (14.3, -16.2)


def test_r10_variete_incoherente_devient_manquante_culture_conservee():
    propre = nettoyer(ligne(1, culture="Arachide", variete="Souna 3"))
    assert pd.isna(propre.loc[0, "variete"]) and propre.loc[0, "culture"] == "Arachide"


def test_r11_constantes_reprises_dune_autre_campagne():
    a = ligne(1, annee=2022, type_sol=None, pH_sol=5.5)
    b = ligne(2, annee=2023, parcelle_id="PAR1", type_sol="Deck-Dior", pH_sol=65.0)
    propre = nettoyer(a, b).sort_values("annee").reset_index(drop=True)
    assert propre["type_sol"].tolist() == ["Deck-Dior", "Deck-Dior"]
    assert propre["pH_sol"].tolist() == [5.5, 5.5]          # le 65 invalidé est récupéré


def test_r11_ne_comble_pas_si_aucune_autre_campagne_na_la_valeur():
    propre = nettoyer(ligne(1, type_sol=None))
    assert propre["type_sol"].isna().all()                   # pas de médiane inventée ici


def test_r11c_conflit_signale_et_non_utilise():
    a = ligne(1, annee=2022, type_sol="Dior (sableux)")
    b = ligne(2, annee=2023, parcelle_id="PAR1", type_sol="Deck-Dior")
    c = ligne(3, annee=2024, parcelle_id="PAR1", type_sol=None)
    propre, journal = nettoyer_parcelles(pd.DataFrame([a, b, c]))
    assert pd.isna(propre.sort_values("annee").iloc[2]["type_sol"])     # on ne choisit pas au hasard
    conflits = journal.vers_dataframe().query("regle == 'R11c' and colonne == 'type_sol'")
    assert conflits["lignes_touchees"].iloc[0] == 3


def test_r12b_rendement_nul_conserve_et_signale():
    propre = nettoyer(ligne(1, rendement_t_ha=0.0), ligne(2))
    assert propre["rendement_t_ha"].tolist() == [0.0, 1.0]
    assert propre["rendement_suspect"].tolist() == [True, False]
    assert propre["rendement_exploitable"].tolist() == [True, True]


def test_r13_indicateurs_de_manquants_sans_imputation():
    propre = nettoyer(ligne(1, engrais_kg_ha=np.nan, variete=None), ligne(2))
    assert propre["engrais_kg_ha_manquant"].tolist() == [True, False]
    assert propre["variete_manquant"].tolist() == [True, False]
    assert np.isnan(propre.loc[0, "engrais_kg_ha"])                    # pas de valeur inventée


def test_r12_rendement_exploitable():
    propre = nettoyer(ligne(1, rendement_t_ha=np.nan), ligne(2), ligne(3, rendement_t_ha=-1.0))
    assert propre["rendement_exploitable"].tolist() == [False, True, False]


def test_aucune_ligne_perdue_hors_doublons():
    assert len(nettoyer(ligne(1), ligne(2), ligne(3))) == 3


def test_journal_trace_les_regles():
    _, journal = nettoyer_parcelles(pd.DataFrame([ligne(1, rendement_t_ha=500.0)]))
    table = journal.vers_dataframe().set_index("regle")
    assert table.loc["R07a", "lignes_touchees"] == 1
    assert table.loc["R07a", "exemple_avant"] == "500.0"


# ---------------- NDVI ----------------
def serie(valeurs, parcelle="PAR1", annee=2023) -> pd.DataFrame:
    n = len(valeurs)
    return pd.DataFrame({"parcelle_id": parcelle, "annee": annee, "decade": range(1, n + 1),
                         "date": "2023-07-05", "ndvi": valeurs, "evi": 0.1,
                         "couverture_nuageuse_pct": 10})


def test_n01_valeurs_impossibles_deviennent_manquantes():
    propre, _ = nettoyer_ndvi(serie([0.1, -9999.0, 2.0, 0.3, 0.4]))
    assert propre["ndvi_masque"].tolist() == [False, True, True, False, False]


def test_n01b_ndvi_negatif_implausible_devient_manquant():
    s = serie([0.1, -0.5, 0.3, -0.2])
    s.loc[3, "evi"] = -0.05                     # EVI négatif aussi : pas implausible, conservé
    propre, _ = nettoyer_ndvi(s)
    assert propre["ndvi_masque"].tolist() == [False, True, False, False]


def test_n01b_ndvi_negatif_sous_nuages_non_concerne():
    s = serie([0.1, -0.5, 0.3])
    s.loc[1, "couverture_nuageuse_pct"] = 80
    propre, _ = nettoyer_ndvi(s)
    assert not propre.loc[1, "ndvi_masque"]


def test_n03_les_trous_sont_combles():
    propre, _ = nettoyer_ndvi(serie([0.1, np.nan, 0.3, np.nan, 0.5, 0.6, 0.7]))
    assert propre["ndvi_interp"].notna().all()
    assert propre.loc[1, "ndvi_interp"] == pytest.approx(0.2)


def test_n03_bords_combles_par_la_valeur_la_plus_proche():
    interp, _ = reconstruire_serie([np.nan, 0.2, 0.3, 0.4, np.nan])
    assert interp[0] == 0.2 and interp[-1] == 0.4


def test_serie_entierement_manquante_reste_manquante():
    interp, lisse = reconstruire_serie([np.nan] * 6)
    assert np.isnan(interp).all() and np.isnan(lisse).all()


def test_lissage_reste_dans_les_bornes():
    _, lisse = reconstruire_serie([0.9, 1.0, 0.9, 1.0, 0.95, 1.0, 0.9])
    assert lisse.max() <= 1.0


def test_pas_de_fuite_du_futur_a_date_partielle():
    """Changer la décade 9 ne doit pas modifier la série reconstruite jusqu'à la décade 7."""
    base = [0.1, 0.12, np.nan, 0.2, 0.3, np.nan, 0.6, 0.55, 0.4, 0.3, 0.2, 0.1]
    modifie = list(base)
    modifie[8] = 0.99
    modifie[7] = np.nan
    a = ajouter_series_reconstruites(serie(base), jusqu_a_decade=7)
    b = ajouter_series_reconstruites(serie(modifie), jusqu_a_decade=7)
    assert len(a) == 7
    np.testing.assert_allclose(a["ndvi_lisse"], b["ndvi_lisse"])


def test_jointure():
    p = pd.DataFrame({"parcelle_id": ["P1", "P2"], "annee": [2022, 2023]})
    n = pd.DataFrame({"parcelle_id": ["P1", "P3"], "annee": [2022, 2024]})
    res = verifier_jointure(p, n)
    assert res["communes"] == 1 and res["parcelles_sans_ndvi"] == [("P2", 2023)]
