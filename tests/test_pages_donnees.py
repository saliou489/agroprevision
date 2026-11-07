"""Pages de données (consigne 24) : Parcelles (EF-21), Courbe NDVI (EF-22), Performance (EF-23). Aucun réseau :
l'API réelle tourne en processus (TestClient) ou un faux transport répond ; aucun chiffre n'est calculé par la page."""

import json
import re
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "tests"))

from test_interface import (  # noqa: E402
    BASE,
    CORPS_PARCELLES,
    NOMS_BRUTS,
    Fixe,
    api_reelle,  # noqa: F401  (fixture)
    connecte,
    textes,
)

from agroprevision.interface import libelles  # noqa: E402
from agroprevision.interface.client_api import ClientAPI, Session  # noqa: E402

PAGES = RACINE / "dashboard" / "pages"
PERIMETRE = {"identifiant": "test.technicien", "role": "technicien", "cooperatives": ["COOP-KAO-02", "COOP-NIO-01"],
             "parcelles": [], "campagnes": [2022, 2023, 2024]}


def page(nom, client, session):
    at = AppTest.from_file(str(PAGES / nom), default_timeout=60)
    at.session_state["client_api"] = client
    at.session_state["session"] = session
    return at.run()


def sans_nom_brut(at):
    for tableau in at.dataframe:
        for colonne in tableau.value.columns:
            assert colonne not in NOMS_BRUTS, colonne


# --- Parcelles --------------------------------------------------------------------------------------------

def parcelles(reponse=(200, CORPS_PARCELLES), role="technicien"):
    t = Fixe({"/perimetre": (200, PERIMETRE), "/cooperatives/COOP-KAO-02/previsions": reponse,
              "/cooperatives/COOP-NIO-01/previsions": reponse})
    return page("2_Parcelles.py", ClientAPI(BASE, t), Session("test.technicien", role, "jeton-secret")), t


def test_parcelles_tableau_francais_depuis_l_api():
    at, t = parcelles()
    assert not at.exception
    table = at.dataframe[0].value
    assert list(table.columns) == ["Parcelle", "Culture", "Surface (ha)", "Rendement prévu (t/ha)",
                                   "Intervalle probable (t/ha)", "Décades NDVI observées", "Remarque"]
    assert table["Rendement prévu (t/ha)"].tolist()[0] == 1.1                    # valeur de l'API, telle quelle
    assert table.iloc[1]["Remarque"].startswith("Pas de prévision : trop tôt")    # listée, pas omise
    assert ("GET", "/cooperatives/COOP-KAO-02/previsions", {"date": "2024-10-31"}) == t.recues[-1][:3]
    assert "1 sans prévision possible" in at.caption[0].value and "jeton-secret" not in textes(at)
    assert [o for o in at.selectbox[1].options] == ["2022", "2023", "2024"]       # jamais 2025
    sans_nom_brut(at)


def test_parcelles_filtre_culture_et_tri():
    at, _ = parcelles()
    at.selectbox[2].select("Mil").run()
    assert at.dataframe[0].value["Culture"].tolist() == ["Mil"]
    at.selectbox[2].select("Toutes les cultures").run()
    at.selectbox[3].select("Parcelle").run()
    assert at.dataframe[0].value["Parcelle"].tolist() == ["PAR0001", "PAR0002"]
    at.selectbox[1].select("2022").run()
    assert not at.exception


def test_parcelles_refus_de_l_api_en_francais():
    at, _ = parcelles((403, {"detail": "coopérative hors de votre périmètre"}))
    assert not at.exception and at.error[0].value.startswith("Accès refusé") and at.button[0].label == "Réessayer"


def test_parcelles_producteur_sans_liste():
    at, t = parcelles(role="producteur")
    assert not at.exception and "n'a pas accès aux listes" in at.info[0].value and t.recues == []


def test_parcelles_perimetre_vide():
    t = Fixe({"/perimetre": (200, PERIMETRE | {"cooperatives": []})})
    at = page("2_Parcelles.py", ClientAPI(BASE, t), Session("x", "technicien", "j"))
    assert at.info[0].value == "Aucune coopérative dans votre périmètre."


def test_parcelles_aucune_ligne():
    at, _ = parcelles((200, {"parcelles": [], "intervalle": "", "version_modele": "v"}))
    assert at.info[0].value == "Aucune parcelle pour ces filtres."


# --- Courbe NDVI (parcelle réelle des données propres) -----------------------------------------------------

def test_ndvi_parcelle_reelle_arretee_a_la_decade_7(api_reelle):  # noqa: F811
    client, s = connecte(api_reelle)
    at = page("3_Courbe_NDVI.py", client, s)
    assert not at.exception, at.exception
    parcelle = at.selectbox[2].value
    brut = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv").query("annee == 2024")
    assert brut.loc[brut["parcelle_id"] == parcelle, "cooperative"].iloc[0] == "COOP-KAO-02"
    table = at.dataframe[0].value
    assert list(table.columns) == ["Décade", "NDVI de la parcelle", "NDVI moyen de la culture"]
    assert table["Décade"].max() <= 7 and len(at.get("plotly_chart")) == 1
    valeurs = [*table["NDVI de la parcelle"], *table["NDVI moyen de la culture"]]         # consigne 36
    assert all(v == "absent" or re.fullmatch(r"-?[0-9],[0-9]{3}", v) for v in valeurs) and "None" not in valeurs
    assert "parcelle(s) de la même culture" in at.caption[0].value and "décade 7" in at.caption[0].value
    sans_nom_brut(at)


def test_ndvi_producteur_ses_parcelles(api_reelle):  # noqa: F811
    client, s = connecte(api_reelle, "test.producteur")
    at = page("3_Courbe_NDVI.py", client, s)
    assert not at.exception and at.selectbox[1].options == ["PAR0223", "PAR0239"]


def test_ndvi_api_arretee():
    def arretee(*a):
        raise OSError("refusé")
    at = page("3_Courbe_NDVI.py", ClientAPI(BASE, arretee), Session("x", "technicien", "j"))
    assert not at.exception and "ne répond pas" in at.error[0].value


def test_ndvi_sans_parcelle():
    t = Fixe({"/perimetre": (200, PERIMETRE), "/cooperatives/COOP-KAO-02/parcelles": (200, {"parcelles": []})})
    at = page("3_Courbe_NDVI.py", ClientAPI(BASE, t), Session("x", "technicien", "j"))
    assert at.info[0].value == "Aucune parcelle pour cette campagne dans votre périmètre."


def test_ndvi_liste_refusee():
    t = Fixe({"/perimetre": (200, PERIMETRE), "/cooperatives/COOP-KAO-02/parcelles": (403, {"detail": "x"})})
    at = page("3_Courbe_NDVI.py", ClientAPI(BASE, t), Session("x", "technicien", "j"))
    assert at.error[0].value.startswith("Accès refusé")


def test_ndvi_courbe_refusee():
    t = Fixe({"/perimetre": (200, PERIMETRE),
              "/cooperatives/COOP-KAO-02/parcelles": (200, {"parcelles": [{"parcelle_id": "PAR0001", "annee": 2024}]}),
              "/parcelles/PAR0001/ndvi": (404, {"detail": "x"})})
    at = page("3_Courbe_NDVI.py", ClientAPI(BASE, t), Session("x", "technicien", "j"))
    assert at.error[0].value == "Élément introuvable pour cette campagne."


def test_graphique_sobre_palette_traits_titre_en_francais(api_reelle):  # noqa: F811
    client, s = connecte(api_reelle)
    at = page("3_Courbe_NDVI.py", client, s)
    figure = json.loads(at.get("plotly_chart")[0].proto.spec)
    traces = {t["name"]: t for t in figure["data"]}
    parcelle, moyenne = libelles.COL_NDVI["parcelle"], libelles.COL_NDVI["moyenne"]
    assert traces[parcelle]["line"]["color"] == "#2F5D3A" and traces[moyenne]["line"]["color"] == "#6B7280"
    assert traces[parcelle]["line"]["dash"] != traces[moyenne]["line"]["dash"]             # pas la couleur seule
    assert traces[parcelle]["marker"]["symbol"] != traces[moyenne]["marker"]["symbol"]
    assert figure["layout"]["title"]["text"].startswith("NDVI de la parcelle PAR")
    assert figure["layout"]["xaxis"]["title"]["text"] == "Décade de la campagne" and figure["layout"]["separators"] == ", "
    assert figure["layout"]["yaxis"]["title"]["text"] == "NDVI (indice de végétation)"


# --- Performance ------------------------------------------------------------------------------------------

def test_performance_depuis_les_fichiers_jamais_T(api_reelle):  # noqa: F811
    client, s = connecte(api_reelle, "test.producteur")
    at = page("4_Performance.py", client, s)
    assert not at.exception
    table = at.dataframe[0].value
    assert set(table["Protocole"].str.split(" :").str[0]) == {"S", "D", "R", "ST"}
    assert set(table["Culture"]) == {"Toutes les cultures"}
    assert "docs/resultats/US16_comparaison.csv" in at.caption[0].value and at.caption[1].value == libelles.MENTION_2025
    assert "scell" not in " ".join(c.value for c in at.caption)
    attendu = pd.read_csv(RACINE / "docs" / "resultats" / "US16_comparaison.csv").query(
        "modele == 'gru' and protocole == 'S' and culture == 'toutes'")["rmse"].iloc[0]
    gru_s = table[(table["Modèle"] == "GRU (réseau récurrent)") & table["Protocole"].str.startswith("S :")]
    assert gru_s["Erreur quadratique moyenne, RMSE (t/ha)"].iloc[0] == pytest.approx(attendu)
    sans_nom_brut(at)


def test_performance_gru_sur_st_avec_sa_source(api_reelle):  # noqa: F811
    """Consigne 29 : le GRU sur ST est affiché, avec son origine (US17), et vaut le RMSE de US17_choix_modele.json."""
    client, s = connecte(api_reelle)
    at = page("4_Performance.py", client, s)
    table = at.dataframe[0].value
    gru_st = table[(table["Modèle"] == "GRU (réseau récurrent)") & table["Protocole"].str.startswith("ST :")]
    assert len(gru_st) == 1
    assert "US17_predictions_calibrees.csv" in gru_st["Origine de la valeur"].iloc[0]
    choix = json.loads((RACINE / "docs" / "resultats" / "US17_choix_modele.json").read_text(encoding="utf-8"))
    assert gru_st["Erreur quadratique moyenne, RMSE (t/ha)"].iloc[0] == pytest.approx(choix["rmse"]["gru"]["ST"], abs=5e-5)
    assert not table["Protocole"].str.startswith("R :")[table["Modèle"] == "GRU (réseau récurrent)"].any()


def test_performance_filtres(api_reelle):  # noqa: F811
    client, s = connecte(api_reelle)
    at = page("4_Performance.py", client, s)
    at.multiselect[0].set_value(["D"]).run()
    at.selectbox[0].select("Mil").run()
    table = at.dataframe[0].value
    assert set(table["Culture"]) == {"Mil"} and set(table["Protocole"]) == {"D : année sèche (test rétrospectif)"}
    at.multiselect[0].set_value([]).run()
    assert not at.exception


def test_performance_vide_et_erreur():
    t = Fixe({"/performance": (200, {"protocoles": ["S"], "lignes": [], "source": {}})})
    at = page("4_Performance.py", ClientAPI(BASE, t), Session("x", "technicien", "j"))
    assert at.info[0].value == "Aucune métrique pour ces filtres."
    t = Fixe({"/performance": (503, {"detail": "x"})})
    at = page("4_Performance.py", ClientAPI(BASE, t), Session("x", "technicien", "j"))
    assert "pas prêt" in at.error[0].value
