"""API (US21, EF-20, ENF-06 à ENF-09, ROL-01 à ROL-05) : authentification, rôles et périmètre, schéma,
sorties, confidentialité du fond, démarrage. Paquet GRU réduit entraîné sur 2022 ; 2025 jamais servie."""

import json
import logging
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.api import app as module_app  # noqa: E402
from agroprevision.api.securite import (  # noqa: E402
    Compte,
    ConfigurationInvalide,
    charger_comptes,
    creer_jeton,
    hacher,
)
from agroprevision.final import charger_jeu_sans_2025, entrainer_final, nom_version, sauvegarder  # noqa: E402

MANIFESTE = pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv")
GRAINES = json.loads((RACINE / "tests" / "graines" / "comptes_test.json").read_text(encoding="utf-8"))["comptes"]
MOTS = {c["identifiant"]: c["mot_de_passe"] for c in GRAINES}
ROLE_DE = {c["role"]: c["identifiant"] for c in GRAINES}
CLE = secrets.token_urlsafe(48)
REPONSES: list = []                                           # toutes les réponses, pour le test du fond
_JETONS: dict = {}


@pytest.fixture(scope="module")
def paquet_dossier(tmp_path_factory):
    jeu = charger_jeu_sans_2025()
    paquet = entrainer_final(jeu, MANIFESTE, "gru", "tout", jusqu_a_annee=2023,
                             grille=[{"taille_cachee": 8, "couches": 1, "taux": 0.01}])
    dossier = tmp_path_factory.mktemp("paquet") / nom_version(paquet, "abcdef0123")
    sauvegarder(paquet, dossier, "abcdef0123", {})
    return dossier, paquet


@pytest.fixture(scope="module")
def comptes_fichier(tmp_path_factory):
    chemin = tmp_path_factory.mktemp("comptes") / "comptes.json"
    comptes = [{k: v for k, v in c.items() if k != "mot_de_passe"} | {"hash": hacher(c["mot_de_passe"], tours=4)}
               for c in GRAINES]
    chemin.write_text(json.dumps({"comptes": comptes}), encoding="utf-8")
    return chemin


def environnement(comptes_fichier, paquet_dossier=None, **autres):
    env = {"AGRO_JWT_CLE": CLE, "AGRO_COMPTES": str(comptes_fichier)}
    if paquet_dossier is not None:
        env["AGRO_PAQUET"] = str(paquet_dossier)
    return env | autres


@pytest.fixture(scope="module")
def client(paquet_dossier, comptes_fichier):
    return TestClient(module_app.creer_app(environnement(comptes_fichier, paquet_dossier[0])))


@pytest.fixture(scope="module")
def cas():
    """Parcelles de 2024 : une dans COOP-KAO-02 (périmètre des comptes restreints), une hors périmètre."""
    p = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv")
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    p = p[p["annee"] == 2024]

    def dates(parcelle):
        s = ndvi[(ndvi["parcelle_id"] == parcelle) & (ndvi["annee"] == 2024)]
        return s.loc[s["decade"] == 7, "date"].iloc[0], s.loc[s["decade"] == 6, "date"].iloc[0]

    dedans = p.loc[p["cooperative"] == "COOP-KAO-02", "parcelle_id"].iloc[0]
    coop_dehors = "COOP-MBA-01"
    dehors = p.loc[p["cooperative"] == coop_dehors, "parcelle_id"].iloc[0]
    return {"dedans": (dedans, *dates(dedans)), "dehors": (dehors, *dates(dehors)), "coop_dehors": coop_dehors}


def connexion(client, role):
    if role not in _JETONS:
        ident = ROLE_DE[role]
        r = client.post("/auth/jeton", data={"username": ident, "password": MOTS[ident]})
        assert r.status_code == 200, r.text
        _JETONS[role] = r.json()["access_token"]
    return _JETONS[role]


def appeler(client, url, role=None, jeton=None):
    if role is not None:
        jeton = connexion(client, role)
    entetes = {"Authorization": f"Bearer {jeton}"} if jeton is not None else {}
    r = client.get(url, headers=entetes)
    REPONSES.append(r.json())
    return r


# --- authentification -------------------------------------------------------------------------------

def test_sante_sans_jeton(client):
    r = appeler(client, "/sante")
    assert r.status_code == 200 and r.json()["paquet_charge"] is True


@pytest.mark.parametrize("url", ["/previsions?parcelle_id=PAR0001&date=2024-09-30", "/cooperatives/COOP-KAO-02/parcelles"])
def test_sans_jeton_401(client, url):
    r = appeler(client, url)
    assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"


def test_connexion_refusee(client):
    for ident, mdp in (("test.admin", "mauvais"), ("inconnu", "fictif-admin-test")):
        r = client.post("/auth/jeton", data={"username": ident, "password": mdp})
        REPONSES.append(r.json())
        assert r.status_code == 401 and "access_token" not in r.json()


def test_jetons_invalides_401(client):
    admin = Compte("test.admin", "administrateur", "")
    maintenant = datetime.now(timezone.utc)
    expire = creer_jeton(admin, CLE, 30, maintenant - timedelta(hours=2))
    autre_cle = creer_jeton(admin, secrets.token_urlsafe(48))
    sans_signature = jwt.encode({"sub": "test.admin", "role": "administrateur", "iss": "agroprevision",
                                 "iat": maintenant, "exp": maintenant + timedelta(minutes=5)}, None, algorithm="none")
    role_falsifie = creer_jeton(Compte("test.producteur", "administrateur", ""), CLE)   # rôle ≠ compte
    inconnu = creer_jeton(Compte("personne", "administrateur", ""), CLE)
    url = "/cooperatives/COOP-KAO-02/parcelles"
    r = appeler(client, url, jeton=expire)
    assert r.status_code == 401 and r.json()["detail"] == "jeton expiré"
    for j in (autre_cle, sans_signature, role_falsifie, inconnu, "pas.un.jeton"):
        r = appeler(client, url, jeton=j)
        assert r.status_code == 401 and r.json()["detail"] == "jeton invalide"


def test_jeton_court_et_signe(client):
    r = client.post("/auth/jeton", data={"username": "test.admin", "password": MOTS["test.admin"]})
    charge = jwt.decode(r.json()["access_token"], CLE, algorithms=["HS256"], issuer="agroprevision")
    assert charge["exp"] - charge["iat"] == 30 * 60 and set(charge) == {"sub", "role", "iss", "iat", "exp"}


# --- rôles et périmètre (ENF-06, ROL-01 à ROL-05) ----------------------------------------------------

ATTENDU = {  # rôle -> (prévision dans le périmètre, hors périmètre, liste dans le périmètre, hors périmètre)
    "technicien": (200, 403, 200, 403), "responsable_cooperative": (200, 403, 200, 403),
    "producteur": (200, 403, 403, 403),                          # SES parcelles, jamais de liste (D-59)
    "data_scientist": (200, 200, 200, 200), "administrateur": (200, 200, 200, 200)}


@pytest.mark.parametrize("role", list(ATTENDU))
def test_roles_x_endpoints(client, cas, role):
    prev_dedans, prev_dehors, liste_dedans, liste_dehors = ATTENDU[role]
    p, d7, _ = cas["dedans"]
    assert appeler(client, f"/previsions?parcelle_id={p}&date={d7}", role=role).status_code == prev_dedans
    p, d7, _ = cas["dehors"]
    assert appeler(client, f"/previsions?parcelle_id={p}&date={d7}", role=role).status_code == prev_dehors
    assert appeler(client, "/cooperatives/COOP-KAO-02/parcelles", role=role).status_code == liste_dedans
    assert appeler(client, f"/cooperatives/{cas['coop_dehors']}/parcelles", role=role).status_code == liste_dehors


def test_producteur_limite_a_ses_parcelles(client, cas, paquet_dossier, comptes_fichier, tmp_path):
    ses = next(c for c in GRAINES if c["role"] == "producteur")["parcelles"]
    p, d7, _ = cas["dedans"]
    assert p in ses                                               # la parcelle « dans le périmètre » est la sienne
    # autre parcelle de SA coopérative, et parcelle inexistante : 403 dans les deux cas (aucun indice d'existence)
    for autre in ("PAR0351", "PAR9999"):
        r = appeler(client, f"/previsions?parcelle_id={autre}&date={d7}", role="producteur")
        assert r.status_code == 403 and r.json()["detail"] == "parcelle hors de votre périmètre"
    # la requête ne peut pas élargir le périmètre
    assert appeler(client, f"/previsions?parcelle_id={p}&date={d7}&parcelles=PAR0351", role="producteur").status_code == 422
    # un jeton valide portant une liste de parcelles est ignoré : le périmètre vient du compte
    maintenant = datetime.now(timezone.utc)
    gonfle = jwt.encode({"sub": "test.producteur", "role": "producteur", "iss": "agroprevision", "iat": maintenant,
                         "exp": maintenant + timedelta(minutes=5), "parcelles": ["PAR0351"]}, CLE, algorithm="HS256")
    assert appeler(client, f"/previsions?parcelle_id=PAR0351&date={d7}", jeton=gonfle).status_code == 403
    # le périmètre est relu dans les comptes : même jeton, comptes sans parcelle -> refus
    comptes = json.loads(comptes_fichier.read_text(encoding="utf-8"))
    for c in comptes["comptes"]:
        if c["role"] == "producteur":
            c["parcelles"] = []
    vides = tmp_path / "comptes_sans_parcelle.json"
    vides.write_text(json.dumps(comptes), encoding="utf-8")
    autre_app = TestClient(module_app.creer_app(environnement(vides, paquet_dossier[0])))
    jeton = connexion(client, "producteur")
    assert appeler(autre_app, f"/previsions?parcelle_id={p}&date={d7}", jeton=jeton).status_code == 403


def test_liste_cooperative_sans_2025(client):
    r = appeler(client, "/cooperatives/COOP-KAO-02/parcelles", role="responsable_cooperative").json()
    assert r["campagnes"] == [2022, 2023, 2024] and r["n_lignes"] == len(r["parcelles"]) > 0
    assert set(r["parcelles"][0]) == {"parcelle_id", "annee", "culture", "surface_ha"}   # minimisation
    assert appeler(client, "/cooperatives/COOP-INCONNUE/parcelles", role="administrateur").status_code == 404


# --- schéma et requêtes impossibles (422, 404) --------------------------------------------------------

def test_entrees_hors_schema_422(client, cas):
    p, d7, d6 = cas["dedans"]
    for url, morceau in [
        (f"/previsions?parcelle_id={p}&date=30-09-2024", "date"),
        (f"/previsions?parcelle_id={p}", "date"),
        (f"/previsions?parcelle_id={p}&date={d7}&inconnu=1", "inconnu"),
        (f"/previsions?parcelle_id=PAR%3B1&date={d7}", "parcelle_id"),
        ("/cooperatives/COOP-KAO-02/parcelles?annee=2024", "annee"),
    ]:
        r = appeler(client, url, role="administrateur")
        assert r.status_code == 422 and morceau in json.dumps(r.json()), url
        assert all(set(e) == {"loc", "msg", "type"} for e in r.json()["detail"])          # sans « input »
    for url, message in [
        (f"/previsions?parcelle_id={p}&date=2025-09-30", "pas proposée par l'API"),
        (f"/previsions?parcelle_id={p}&date=2021-09-30", "non disponible"),
        (f"/previsions?parcelle_id={p}&date={d6}", "trop tôt"),
    ]:
        r = appeler(client, url, role="administrateur")
        assert r.status_code == 422 and message in r.json()["detail"], url
    assert appeler(client, f"/previsions?parcelle_id=PAR9999&date={d7}", role="administrateur").status_code == 404


# --- sorties ------------------------------------------------------------------------------------------

def test_prevision_triee_positive_versionnee(client, cas, paquet_dossier):
    p, d7, _ = cas["dedans"]
    s = appeler(client, f"/previsions?parcelle_id={p}&date={d7}", role="technicien").json()
    assert 0 <= s["q10"] <= s["q50"] <= s["q90"] and s["parcelle_id"] == p and s["annee"] == 2024
    assert s["decades_observees"] == 7 and s["decade_du_modele"] == 7 and "calibré" in s["intervalle"]
    assert s["versions"]["modele"] == paquet_dossier[0].name and set(s["versions"]["donnees_sha256"]) == {
        "parcelles_clean.csv", "ndvi_clean.csv"}
    e = s["explication"]
    assert "q50 avant bornage" in e["note"] and "pas la largeur de l'intervalle calibré" in e["note"]
    assert len(e["facteurs"]) == 3 and all(f["sens"] in ("hausse", "baisse") for f in e["facteurs"])
    seule = appeler(client, f"/previsions?parcelle_id={p}&date={d7}&expliquer=false", role="technicien").json()
    assert "explication" not in seule and seule["q50"] == pytest.approx(s["q50"])
    # une date plus tardive (décades 8 et suivantes observées) donne la même prévision : série coupée à d7
    tard = appeler(client, f"/previsions?parcelle_id={p}&date=2024-12-31", role="technicien").json()
    assert tard["decades_observees"] > 7 and tard["q50"] == pytest.approx(s["q50"])


# --- confidentialité (ENF-08) -------------------------------------------------------------------------

def _feuilles(x):
    if isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from _feuilles(v)
    elif isinstance(x, list):
        for v in x:
            yield from _feuilles(v)
    else:
        yield x


def test_aucune_valeur_du_fond_dans_les_reponses(client, paquet_dossier):
    """Parcourt récursivement TOUTES les réponses reçues (succès et erreurs) des tests précédents."""
    fond = paquet_dossier[1].fond
    assert len(fond) > 0 and len(REPONSES) > 30
    ids = set(fond.index.astype(str))
    nombres = fond.select_dtypes("number").to_numpy(dtype=float).ravel()
    valeurs = {round(v, 9) for v in nombres[np.isfinite(nombres)] if abs(v - round(v, 2)) > 1e-9}  # décimales fines
    assert valeurs
    for reponse in REPONSES:
        for f in _feuilles(reponse):
            assert not (isinstance(f, str) and f in ids), f
            assert not (isinstance(f, float) and round(f, 9) in valeurs), f
            assert f != "fond"


def test_journaux_sans_donnee_nominative(paquet_dossier, comptes_fichier, cas, caplog):
    c = TestClient(module_app.creer_app(environnement(comptes_fichier, paquet_dossier[0])))
    jeton = c.post("/auth/jeton", data={"username": "test.admin", "password": MOTS["test.admin"]}).json()["access_token"]
    p, d7, _ = cas["dedans"]
    with caplog.at_level(logging.INFO, logger="agroprevision.api"):
        c.get(f"/previsions?parcelle_id={p}&date={d7}", headers={"Authorization": f"Bearer {jeton}"})
        c.get("/cooperatives/COOP-KAO-02/parcelles", headers={"Authorization": f"Bearer {jeton}"})
    texte = caplog.text
    assert "/previsions" in texte and "/cooperatives/{cooperative}/parcelles" in texte
    for interdit in (p, "COOP-KAO-02", jeton, MOTS["test.admin"], "test.admin"):
        assert interdit not in texte


def test_erreur_interne_sans_detail(paquet_dossier, comptes_fichier, cas, monkeypatch, caplog):
    # raise_server_exceptions=True (défaut) : le test échoue si l'exception remonte jusqu'au serveur, où
    # uvicorn journaliserait sa trace avec son message
    c = TestClient(module_app.creer_app(environnement(comptes_fichier, paquet_dossier[0])))
    jeton = c.post("/auth/jeton", data={"username": "test.admin", "password": MOTS["test.admin"]}).json()["access_token"]
    fond = paquet_dossier[1].fond

    def panne(*a, **k):
        raise RuntimeError(f"fuite {fond.index[0]} {fond.iloc[0].to_dict()}")

    monkeypatch.setattr(module_app, "prevoir", panne)
    p, d7, _ = cas["dedans"]
    with caplog.at_level(logging.INFO, logger="agroprevision.api"):
        r = c.get(f"/previsions?parcelle_id={p}&date={d7}", headers={"Authorization": f"Bearer {jeton}"})
    assert r.status_code == 500 and r.json() == {"detail": "erreur interne"}
    assert str(fond.index[0]) not in caplog.text and "RuntimeError" in caplog.text


# --- démarrage et paquet ------------------------------------------------------------------------------

@pytest.mark.parametrize("cle,message", [("", "absente"), ("courte", "trop courte"),
                                         ("a_remplacer_par_une_cle_aleatoire_d_au_moins_32_caracteres", "exemple")])
def test_refus_de_demarrer_sans_cle_valide(comptes_fichier, cle, message):
    with pytest.raises(ConfigurationInvalide, match=message):
        module_app.creer_app(environnement(comptes_fichier, AGRO_JWT_CLE=cle))


def test_refus_de_demarrer_sans_comptes(tmp_path):
    with pytest.raises(ConfigurationInvalide, match="AGRO_COMPTES"):
        module_app.creer_app({"AGRO_JWT_CLE": CLE})
    (tmp_path / "c.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ConfigurationInvalide, match="illisible"):
        charger_comptes(tmp_path / "c.json")
    (tmp_path / "r.json").write_text('{"comptes": [{"identifiant": "x", "role": "chef", "hash": "h"}]}', encoding="utf-8")
    with pytest.raises(ConfigurationInvalide, match="rôle inconnu"):
        charger_comptes(tmp_path / "r.json")


def test_503_sans_paquet_ou_paquet_altere(comptes_fichier, cas, tmp_path):
    p, d7, _ = cas["dedans"]
    for env, message in ((environnement(comptes_fichier), "aucun paquet"),
                         (environnement(comptes_fichier, tmp_path / "absent"), "introuvable ou altéré")):
        c = TestClient(module_app.creer_app(env))
        jeton = c.post("/auth/jeton", data={"username": "test.admin", "password": MOTS["test.admin"]}).json()["access_token"]
        r = c.get(f"/previsions?parcelle_id={p}&date={d7}", headers={"Authorization": f"Bearer {jeton}"})
        assert r.status_code == 503 and message in r.json()["detail"]
        assert c.get("/sante").json()["paquet_charge"] is False
        assert c.get("/cooperatives/COOP-KAO-02/parcelles",                       # la liste reste servie
                     headers={"Authorization": f"Bearer {jeton}"}).status_code == 200


def test_openapi_documente_les_deux_endpoints(client):
    chemins = client.get("/openapi.json").json()["paths"]
    assert {"/previsions", "/cooperatives/{cooperative}/parcelles", "/auth/jeton", "/sante"} <= set(chemins)


# --- consigne 24 : points d'accès du tableau de bord (D-88, D-90) ------------------------------------------------

PARCELLES_2024 = pd.read_csv(RACINE / "data" / "clean" / "parcelles_clean.csv").query("annee == 2024")


def test_previsions_cooperative_toutes_les_parcelles(client, cas):
    parcelle, d7, _ = cas["dedans"]
    r = appeler(client, f"/cooperatives/COOP-KAO-02/previsions?date={d7}", "technicien")
    assert r.status_code == 200, r.text
    corps = r.json()
    attendues = set(PARCELLES_2024.loc[PARCELLES_2024["cooperative"] == "COOP-KAO-02", "parcelle_id"])
    assert {p["parcelle_id"] for p in corps["parcelles"]} == attendues and corps["campagne"] == 2024
    for p in corps["parcelles"]:
        if p["raison"] is None:
            assert 0 <= p["q10"] <= p["q50"] <= p["q90"] and p["decades_observees"] >= 7
        else:
            assert p["q50"] is None and p["raison"]                  # listée avec sa raison, jamais omise
    assert next(p for p in corps["parcelles"] if p["parcelle_id"] == parcelle)["q50"] is not None
    individuelle = appeler(client, f"/previsions?parcelle_id={parcelle}&date={d7}&expliquer=false", "technicien").json()
    meme = next(p for p in corps["parcelles"] if p["parcelle_id"] == parcelle)
    assert meme["q50"] == pytest.approx(individuelle["q50"]) and meme["q90"] == pytest.approx(individuelle["q90"])


def test_previsions_cooperative_trop_tot_listee(client, cas):
    parcelle, _, d6 = cas["dedans"]
    r = appeler(client, f"/cooperatives/COOP-KAO-02/previsions?date={d6}", "administrateur")
    ligne = next(p for p in r.json()["parcelles"] if p["parcelle_id"] == parcelle)
    assert r.status_code == 200 and ligne["q50"] is None and ligne["raison"].startswith("trop tôt")


@pytest.mark.parametrize("role,url,code", [
    (None, "/cooperatives/COOP-KAO-02/previsions?date=2024-10-30", 401),
    ("producteur", "/cooperatives/COOP-KAO-02/previsions?date=2024-10-30", 403),
    ("responsable_cooperative", "/cooperatives/COOP-MBA-01/previsions?date=2024-10-30", 403),
    ("administrateur", "/cooperatives/COOP-INCONNUE/previsions?date=2024-10-30", 404),
    ("administrateur", "/cooperatives/COOP-KAO-02/previsions?date=2025-10-30", 422),
    ("administrateur", "/cooperatives/COOP-KAO-02/previsions?date=2021-10-30", 422),
    ("administrateur", "/cooperatives/COOP-KAO-02/previsions?date=30-10-2024", 422),
    ("administrateur", "/cooperatives/COOP-KAO-02/previsions?date=2024-10-30&x=1", 422),
    (None, "/parcelles/PAR0001/ndvi?date=2024-10-30", 401),
    ("producteur", "/parcelles/PAR0001/ndvi?date=2024-10-30", 403),
    ("administrateur", "/parcelles/PAR9999/ndvi?date=2024-10-30", 404),
    ("administrateur", "/parcelles/PAR0001/ndvi?date=2025-10-30", 422),
    (None, "/performance", 401),
])
def test_tableau_de_bord_codes(client, role, url, code):
    r = appeler(client, url, role)
    assert r.status_code == code, r.text
    if code == 422 and "2025" in url:
        assert "pas proposée par l'API" in r.json()["detail"] and "scellée" not in r.json()["detail"]


def test_ndvi_hors_perimetre_pour_un_responsable(client, cas):
    r = appeler(client, f"/parcelles/{cas['dehors'][0]}/ndvi?date=2024-10-30", "responsable_cooperative")
    assert r.status_code == 403


def test_ndvi_arrete_a_la_date_et_jamais_apres_d7(client, cas):
    parcelle, d7, d6 = cas["dedans"]
    for jour, n_max in ((d6, 6), (d7, 7), ("2024-12-31", 7)):
        r = appeler(client, f"/parcelles/{parcelle}/ndvi?date={jour}", "technicien")
        assert r.status_code == 200, r.text
        corps = r.json()
        assert [p["decade"] for p in corps["points"]] == list(range(1, n_max + 1))
        assert all(p["date"] <= jour for p in corps["points"])                  # aucun point après la date
        assert max(p["decade"] for p in corps["moyenne_culture"]) <= 7        # moyenne tronquée de même
        assert corps["n_parcelles_culture"] == PARCELLES_2024["culture"].eq(corps["culture"]).sum()
        assert all(m["ndvi_moyen"] is None or m["n_parcelles"] >= 5 for m in corps["moyenne_culture"])
    brut = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv").query("parcelle_id == @parcelle and annee == 2024")
    d1 = brut[brut["decade"] == 1].iloc[0]
    attendu = None if d1["ndvi_masque"] else float(d1["ndvi"])
    assert corps["points"][0]["ndvi"] == attendu                               # NDVI brut, non interpolé


def test_ndvi_producteur_sur_sa_parcelle(client):
    r = appeler(client, "/parcelles/PAR0223/ndvi?date=2024-12-31", "producteur")
    assert r.status_code in (200, 404)                                         # 404 : pas de campagne 2024
    if r.status_code == 200:
        assert r.json()["parcelle_id"] == "PAR0223"


def test_performance_sans_T_et_avec_source(client):
    r = appeler(client, "/performance", "producteur")
    assert r.status_code == 200
    corps = r.json()
    protocoles = {ligne["protocole"] for ligne in corps["lignes"]}
    assert protocoles == {"S", "D", "R", "ST"} and "T" not in protocoles and "scellé" not in json.dumps(corps["lignes"])
    assert all(ligne["source"]["fichier"] == "docs/resultats/US16_comparaison.csv" and len(ligne["source"]["sha256"]) == 64
               for ligne in corps["lignes"])
    gru_s = next(ligne for ligne in corps["lignes"]
                 if (ligne["modele"], ligne["protocole"], ligne["culture"]) == ("gru", "S", "toutes"))
    table = pd.read_csv(RACINE / "docs" / "resultats" / "US16_comparaison.csv")
    attendu = table.query("modele == 'gru' and protocole == 'S' and culture == 'toutes'")["rmse"].iloc[0]
    assert gru_s["rmse"] == pytest.approx(attendu) and gru_s["source"]["origine"] == "US15 (réutilisé)"


def test_performance_fichier_absent_503(comptes_fichier, tmp_path):
    c = TestClient(module_app.creer_app(environnement(comptes_fichier, AGRO_PERFORMANCE=str(tmp_path / "absent.csv"))))
    jeton = c.post("/auth/jeton", data={"username": "test.admin", "password": MOTS["test.admin"]}).json()["access_token"]
    r = c.get("/performance", headers={"Authorization": f"Bearer {jeton}"})
    assert r.status_code == 503 and "introuvable" in r.json()["detail"]


def test_previsions_cooperative_sans_paquet_503(comptes_fichier):
    c = TestClient(module_app.creer_app(environnement(comptes_fichier)))
    jeton = c.post("/auth/jeton", data={"username": "test.admin", "password": MOTS["test.admin"]}).json()["access_token"]
    r = c.get("/cooperatives/COOP-KAO-02/previsions?date=2024-10-30", headers={"Authorization": f"Bearer {jeton}"})
    assert r.status_code == 503


def test_openapi_documente_les_nouveaux_points(client):
    chemins = client.get("/openapi.json").json()["paths"]
    assert {"/cooperatives/{cooperative}/previsions", "/parcelles/{parcelle_id}/ndvi", "/performance"} <= set(chemins)
    description = client.get("/openapi.json").json()["info"]["description"]
    assert "2025 n'est pas proposée par l'API" in description and "scell" not in description


@pytest.mark.parametrize("role,cooperatives,parcelles", [
    ("technicien", ["COOP-KAO-02", "COOP-NIO-01"], []), ("responsable_cooperative", ["COOP-KAO-02"], []),
    ("producteur", [], ["PAR0223", "PAR0239"])])
def test_perimetre(client, role, cooperatives, parcelles):
    corps = appeler(client, "/perimetre", role).json()
    assert corps["cooperatives"] == cooperatives and corps["parcelles"] == parcelles
    assert corps["campagnes"] == [2022, 2023, 2024]                            # jamais 2025


def test_perimetre_acces_complet(client):
    corps = appeler(client, "/perimetre", "administrateur").json()
    assert len(corps["cooperatives"]) == PARCELLES_2024["cooperative"].nunique() and corps["parcelles"] == []
    assert appeler(client, "/perimetre").status_code == 401


def points_d_acces(cas):
    """Chaque point d'accès, dans le périmètre (« dedans ») et hors du périmètre (« dehors ») des comptes restreints."""
    p, d7, _ = cas["dedans"]
    q, d7_q, _ = cas["dehors"]
    coop = cas["coop_dehors"]
    return {"sante": "/sante", "perimetre": "/perimetre", "performance": "/performance",
            "previsions_dedans": f"/previsions?parcelle_id={p}&date={d7}",
            "previsions_dehors": f"/previsions?parcelle_id={q}&date={d7_q}",
            "parcelles_dedans": "/cooperatives/COOP-KAO-02/parcelles", "parcelles_dehors": f"/cooperatives/{coop}/parcelles",
            "coop_previsions_dedans": "/cooperatives/COOP-KAO-02/previsions?date=2024-10-30",
            "coop_previsions_dehors": f"/cooperatives/{coop}/previsions?date=2024-10-30",
            "ndvi_dedans": f"/parcelles/{p}/ndvi?date=2024-10-30", "ndvi_dehors": f"/parcelles/{q}/ndvi?date=2024-10-30"}


ROLES = ("technicien", "responsable_cooperative", "producteur", "data_scientist", "administrateur")
OUVERT, RESTREINT, LISTE = (200,) * 5, (403, 403, 403, 200, 200), (200, 200, 403, 200, 200)
CODES_PAR_ROLE = {"sante": OUVERT, "perimetre": OUVERT, "performance": OUVERT, "previsions_dedans": OUVERT,
                  "previsions_dehors": RESTREINT, "parcelles_dedans": LISTE, "parcelles_dehors": RESTREINT,
                  "coop_previsions_dedans": LISTE, "coop_previsions_dehors": RESTREINT, "ndvi_dedans": OUVERT,
                  "ndvi_dehors": RESTREINT}


@pytest.mark.parametrize("role", ROLES)
@pytest.mark.parametrize("point", list(CODES_PAR_ROLE))
def test_chaque_role_sur_chaque_point_d_acces(client, cas, role, point):
    """ROL-01 à ROL-05 : autorisé et refusé, pour les 5 rôles, sur chaque point d'accès (consigne 32)."""
    r = appeler(client, points_d_acces(cas)[point], role=role)
    assert r.status_code == CODES_PAR_ROLE[point][ROLES.index(role)], r.text


@pytest.mark.parametrize("role", ROLES)
def test_chaque_role_obtient_un_jeton(client, role):
    assert connexion(client, role)


@pytest.mark.parametrize("point", [p for p in CODES_PAR_ROLE if p != "sante"])
def test_chaque_point_d_acces_exige_un_jeton(client, cas, point):
    assert appeler(client, points_d_acces(cas)[point]).status_code == 401
