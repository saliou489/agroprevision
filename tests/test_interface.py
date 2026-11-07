"""Socle de l'interface (US22, consigne 24) : client de l'API, libellés français, page d'accueil et connexion.

Aucun réseau : l'API réelle tourne en processus (TestClient, sans paquet de modèle) ou un faux transport répond.
"""

import json
import secrets
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.api.app import creer_app  # noqa: E402
from agroprevision.api.securite import hacher  # noqa: E402
from agroprevision.interface import libelles  # noqa: E402
from agroprevision.interface.client_api import (  # noqa: E402
    API_INJOIGNABLE,
    ERREUR_INATTENDUE,
    ClientAPI,
    Session,
    message_d_erreur,
)

GRAINES = json.loads((RACINE / "tests" / "graines" / "comptes_test.json").read_text(encoding="utf-8"))["comptes"]
MOTS = {c["identifiant"]: c["mot_de_passe"] for c in GRAINES}
BASE = "http://api.invalid"
PAGES = RACINE / "dashboard"
NOMS_BRUTS = ("q10", "q50", "q90", "parcelle_id", "surface_ha", "rmse", "n_test", "couverture_80", "decade")


@pytest.fixture(scope="module")
def api_reelle(tmp_path_factory):
    """API réelle sans paquet : connexion, périmètre, NDVI et performance répondent ; les prévisions répondent 503."""
    chemin = tmp_path_factory.mktemp("comptes") / "comptes.json"
    chemin.write_text(json.dumps({"comptes": [{k: v for k, v in c.items() if k != "mot_de_passe"}
                                              | {"hash": hacher(c["mot_de_passe"], tours=4)} for c in GRAINES]}),
                      encoding="utf-8")
    return TestClient(creer_app({"AGRO_JWT_CLE": secrets.token_urlsafe(48), "AGRO_COMPTES": str(chemin)}))


def transport_de(tc):
    def envoyer(methode, url, params, donnees, entetes):
        r = tc.request(methode, url.removeprefix(BASE), params=params, data=donnees, headers=entetes)
        return r.status_code, r.json()
    return envoyer


def api_arretee(*args):
    raise ConnectionError("Connection refused [jeton-secret]")


class Fixe:
    """Faux transport : réponse fixe par chemin, garde les requêtes."""

    def __init__(self, reponses):
        self.reponses, self.recues = reponses, []

    def __call__(self, methode, url, params, donnees, entetes):
        chemin = url.removeprefix(BASE)
        self.recues.append((methode, chemin, params, entetes))
        return self.reponses[chemin]


def connecte(api_reelle, identifiant="test.technicien"):
    c = ClientAPI(BASE, transport_de(api_reelle))
    s, _ = c.connexion(identifiant, MOTS[identifiant])
    return c, s


def textes(at):
    """Tout le texte visible d'une exécution AppTest (titres, messages, légendes, tableaux)."""
    morceaux = []
    for groupe in ("title", "markdown", "caption", "info", "warning", "error", "success", "text"):
        morceaux += [str(e.value) for e in getattr(at, groupe)]
    for tableau in at.dataframe:
        morceaux += [str(c) for c in tableau.value.columns] + [tableau.value.to_string()]
    return "\n".join(morceaux)


# --- client de l'API ---------------------------------------------------------------------------------------

def test_connexion_et_jeton_cache(api_reelle):
    c, s = connecte(api_reelle)
    assert isinstance(s, Session) and s.role == "technicien" and s.jeton
    assert s.jeton not in repr(s) and "***" in repr(s)
    r = c.get("/perimetre", s)
    assert r.ok and r.donnees["cooperatives"] == ["COOP-KAO-02", "COOP-NIO-01"]


def test_connexion_refusee_sans_mot_de_passe_dans_le_message(api_reelle):
    c = ClientAPI(BASE, transport_de(api_reelle))
    s, message = c.connexion("test.technicien", "mauvais-mot-de-passe")
    assert s is None and message == "Identifiant ou mot de passe incorrect." and "mauvais" not in message


def test_api_arretee_message_francais_sans_trace():
    c = ClientAPI(BASE, api_arretee)
    s, message = c.connexion("x", "y")
    r = c.get("/perimetre", Session("x", "technicien", "jeton-secret"))
    assert s is None and message == API_INJOIGNABLE and not r.ok and r.message == API_INJOIGNABLE
    assert "jeton-secret" not in r.message and "refused" not in r.message
    statut, corps = c.appel_prevision()("PAR0001", "2024-09-30", "jeton-secret")
    assert statut == 503 and "jeton-secret" not in json.dumps(corps)


@pytest.mark.parametrize("statut,corps,attendu", [
    (401, {"detail": "jeton expiré"}, "Votre session a expiré"),
    (403, {"detail": "parcelle hors de votre périmètre"}, "Accès refusé"),
    (404, {"detail": "x"}, "introuvable"),
    (422, {"detail": "la campagne 2025 n'est pas proposée par l'API"}, "Demande impossible : la campagne 2025"),
    (422, {"detail": [{"loc": ["query", "date"], "msg": "Input should be a valid date", "type": "date_from_datetime"}]},
     "Demande invalide"),
    (503, {"detail": "aucun paquet"}, "pas prêt"),
    (500, None, ERREUR_INATTENDUE),
])
def test_messages_d_erreur_en_francais(statut, corps, attendu):
    assert attendu in message_d_erreur(statut, corps) and "Input should" not in message_d_erreur(statut, corps)


def test_appel_prevision_avec_le_jeton_de_l_utilisateur():
    t = Fixe({"/previsions": (403, {"detail": "parcelle hors de votre périmètre"})})
    statut, _ = ClientAPI(BASE, t).appel_prevision()("PAR0001", "2024-09-30", "jeton-utilisateur")
    assert statut == 403 and t.recues[0][3] == {"Authorization": "Bearer jeton-utilisateur"}
    assert t.recues[0][2] == {"parcelle_id": "PAR0001", "date": "2024-09-30"}


# --- libellés (ENF-14) -------------------------------------------------------------------------------------

def test_nombres_a_la_francaise():
    assert libelles.fr(1.234) == "1,23" and libelles.fr(None) == "—" and libelles.intervalle(0.8, 1.6) == "de 0,80 à 1,60"
    assert libelles.intervalle(None, 1.0) == "—"


def test_aucun_nom_brut_dans_les_libelles():
    for libelle in libelles.tous_les_libelles():
        assert not any(brut == libelle or f"{brut} " in libelle or libelle.endswith(brut) for brut in NOMS_BRUTS), libelle


# --- page d'accueil ----------------------------------------------------------------------------------------

def accueil(client):
    at = AppTest.from_file(str(PAGES / "Accueil.py"), default_timeout=60)
    at.session_state["client_api"] = client
    return at.run()


def connecter(at, identifiant, mot):
    at.text_input[0].input(identifiant)
    at.text_input[1].input(mot)
    at.button[0].click().run()
    return at


def test_sans_session_seul_l_ecran_de_connexion_sans_appel_d_api():
    t = Fixe({})
    at = accueil(ClientAPI(BASE, t))
    assert not at.exception and t.recues == []
    assert [x.label for x in at.text_input] == ["Identifiant", "Mot de passe"]
    assert [b.label for b in at.button] == ["Se connecter"]
    assert at.title[0].value == "AgroPrévision"
    for absent in ("Assistant", "Parcelles", "Courbe NDVI", "Performance", "Bienvenue", "Se déconnecter"):
        assert absent not in textes(at), absent


def test_api_arretee_refus_en_francais_a_la_connexion():
    at = connecter(accueil(ClientAPI(BASE, api_arretee)), "test.admin", "x")
    assert not at.exception and at.error[0].value == API_INJOIGNABLE and "session" not in at.session_state
    assert "Réessayer" not in API_INJOIGNABLE and "Relancez le service" in API_INJOIGNABLE    # consigne 35 : aucun bouton promis


def test_connexion_puis_accueil_et_deconnexion(api_reelle):
    at = connecter(accueil(ClientAPI(BASE, transport_de(api_reelle))), "test.responsable", MOTS["test.responsable"])
    assert not at.exception
    s = at.session_state["session"]
    assert s.identifiant == "test.responsable" and at.subheader[0].value == "Bienvenue, test.responsable"
    assert "Rôle : responsable de coopérative." in textes(at) and "Performance" in textes(at)
    assert libelles.MENTION_2025 in textes(at) and "scell" not in textes(at)
    assert "aucun modèle de prévision n'est chargé" in at.warning[0].value      # API sans paquet : dit en clair
    assert s.jeton not in textes(at) and MOTS["test.responsable"] not in textes(at)
    at.button[0].click().run()                                                   # « Se déconnecter »
    assert "session" not in at.session_state and not at.exception
    assert [b.label for b in at.button] == ["Se connecter"] and not at.subheader


def test_accueil_connecte_api_arretee_ne_plante_pas_et_garde_la_deconnexion():
    at = AppTest.from_file(str(PAGES / "Accueil.py"), default_timeout=60)
    at.session_state["client_api"] = ClientAPI(BASE, api_arretee)
    at.session_state["session"] = Session("test.admin", "administrateur", "jeton-essai")
    at.run()
    assert not at.exception and at.error[0].value == API_INJOIGNABLE
    assert [b.label for b in at.button] == ["Se déconnecter", "Réessayer"] and "jeton-essai" not in textes(at)


def test_accueil_mauvais_mot_de_passe(api_reelle):
    at = connecter(accueil(ClientAPI(BASE, transport_de(api_reelle))), "test.admin", "pas-le-bon")
    assert at.error[0].value == "Identifiant ou mot de passe incorrect." and "pas-le-bon" not in textes(at)
    assert "session" not in at.session_state


@pytest.mark.parametrize("page", sorted(p.name for p in (PAGES / "pages").glob("*.py")))
def test_pages_sans_session(page):
    t = Fixe({})
    at = AppTest.from_file(str(PAGES / "pages" / page), default_timeout=60)
    at.session_state["client_api"] = ClientAPI(BASE, t)
    at.run()
    assert not at.exception and at.info[0].value == "Connectez-vous d'abord" and t.recues == []
    assert "](/)" in at.markdown[0].value and not at.dataframe and not at.selectbox


CORPS_PARCELLES = {"intervalle": "intervalle à 80 %", "version_modele": "v1", "parcelles": [
    {"parcelle_id": "PAR0001", "culture": "Mil", "surface_ha": 1.5, "q10": 0.8, "q50": 1.1, "q90": 1.6,
     "decades_observees": 7, "raison": None},
    {"parcelle_id": "PAR0002", "culture": "Arachide", "surface_ha": 2.0, "q10": None, "q50": None, "q90": None,
     "decades_observees": None, "raison": "trop tôt : 6 décade(s) NDVI observée(s)"}]}
SOURCE = {"fichier": "docs/resultats/US16_comparaison.csv", "sha256": "a" * 64, "date_fichier_utc": "2026-10-30T10:00:00Z"}
CORPS_PERFORMANCE = {"protocoles": ["S", "D", "R", "ST"], "source": SOURCE,
                     "lignes": [{"modele": "gru", "protocole": "S", "culture": "toutes", "n_test": 1101, "rmse": 0.2554,
                                 "mae": 0.1685, "r2": 0.7862, "couverture_80": 0.7411, "largeur_80": 0.47,
                                 "source": {"origine": "US15 (réutilisé)"}},
                                {"modele": "ridge", "protocole": "D", "culture": "Mil", "n_test": 90, "rmse": 0.2,
                                 "mae": 0.1, "r2": 0.5, "couverture_80": None, "largeur_80": None,
                                 "source": {"origine": "même calcul"}}]}
CORPS_NDVI = {"culture": "Mil", "campagne": 2024, "decade_max": 7, "n_parcelles_culture": 12,
              "points": [{"decade": 1, "date": "2024-07-20", "ndvi": 0.1}, {"decade": 2, "date": "2024-07-30", "ndvi": None}],
              "moyenne_culture": [{"decade": 1, "ndvi_moyen": 0.12, "n_parcelles": 12},
                                  {"decade": 2, "ndvi_moyen": None, "n_parcelles": 3}]}


def test_tableau_parcelles_libelles_et_raison():
    t = libelles.tableau_parcelles(CORPS_PARCELLES)
    assert list(t.columns) == list(libelles.COL_PARCELLES.values()) and len(t) == 2
    assert t.iloc[0]["Intervalle probable (t/ha)"] == "de 0,80 à 1,60"
    assert t.iloc[1]["Remarque"].startswith("Pas de prévision : trop tôt")
    assert len(libelles.tableau_parcelles(CORPS_PARCELLES, "Mil")) == 1
    assert libelles.cultures(CORPS_PARCELLES) == ["Arachide", "Mil"]


def test_tableau_performance_et_source():
    t = libelles.tableau_performance(CORPS_PERFORMANCE, ["S"], "toutes")
    assert len(t) == 1 and t.iloc[0]["Modèle"] == "GRU (réseau récurrent)" and t.iloc[0]["Culture"] == "Toutes les cultures"
    assert t.iloc[0]["Protocole"].startswith("S : ") and len(libelles.tableau_performance(CORPS_PERFORMANCE)) == 2
    assert "docs/resultats/US16_comparaison.csv" in libelles.source_performance(CORPS_PERFORMANCE)


def test_tableau_ndvi_et_legende():
    t = libelles.tableau_ndvi(CORPS_NDVI)
    assert list(t.columns) == ["Décade", "NDVI de la parcelle", "NDVI moyen de la culture"]
    assert t.iloc[0].tolist() == [1, 0.1, 0.12] and t.iloc[1].isna().tolist() == [False, True, True]
    assert "12 parcelle(s)" in libelles.legende_ndvi(CORPS_NDVI) and "décade 7" in libelles.legende_ndvi(CORPS_NDVI)
    affiche = libelles.tableau_ndvi_affiche(t)                                     # consigne 36 : affichage seulement
    assert affiche.iloc[0].tolist() == [1, "0,100", "0,120"] and affiche.iloc[1].tolist() == [2, "absent", "absent"]
    assert t.iloc[0].tolist() == [1, 0.1, 0.12]                                    # chiffres d'origine inchangés
    assert libelles.nombre_fr(float("nan")) == "absent" and libelles.nombre_fr(0.78125) == "0,781"


class Arret(Exception):
    pass


class FauxSt:
    """Assez de Streamlit pour tester etat.py hors d'une page."""

    def __init__(self, bouton=False):
        self.session_state, self.messages, self._bouton = {}, [], bouton

    def info(self, m):
        self.messages.append(("info", m))

    def error(self, m):
        self.messages.append(("error", m))

    def button(self, libelle, key=None):
        return self._bouton

    def markdown(self, texte):
        self.messages.append(("markdown", texte))

    def rerun(self):
        raise Arret("rerun")

    def stop(self):
        raise Arret("stop")


def test_etat_session_erreur_perimetre(api_reelle, monkeypatch):
    from agroprevision.interface import etat
    st = FauxSt()
    with pytest.raises(Arret):
        etat.session(st)
    assert st.messages == [("info", etat.CONNEXION_REQUISE), ("markdown", etat.LIEN_ACCUEIL)]
    monkeypatch.setenv("AGRO_API_URL", "http://api.invalid:9")
    assert etat.client(st).base == "http://api.invalid:9" and etat.client(st) is st.session_state["client_api"]
    c, s = connecte(api_reelle)
    st.session_state.update({"client_api": c, "session": s})
    assert etat.session(st) is s and etat.perimetre(st, s)["campagnes"] == [2022, 2023, 2024]
    st.session_state["client_api"] = ClientAPI(BASE, api_arretee)
    with pytest.raises(Arret, match="stop"):
        etat.perimetre(st, s)
    assert st.messages[-1] == ("error", API_INJOIGNABLE)
    with pytest.raises(Arret, match="rerun"):
        etat.erreur(FauxSt(bouton=True), etat.client(st).sante(), "x")
    assert len(etat.empreinte_index()) == 64
