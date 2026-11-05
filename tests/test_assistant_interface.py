"""Page « Assistant » (EF-34, US26, consigne 24) : un test par état d'honnêteté. Faux LLM et faux transport :
aucun appel à Google, aucun réseau."""

import json
import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.interface.assistant import (  # noqa: E402
    BANDEAU_FORCE,
    MENTION_MINIMAL,
    PANNE_AUTRE,
    PANNE_CONFIGURATION,
    REFUS,
    Assistant,
    CompteurAppels,
    chemin_de,
)
from agroprevision.interface.client_api import Session  # noqa: E402
from agroprevision.interface.etat import empreinte_index  # noqa: E402
from agroprevision.rag.cache import CacheReponses  # noqa: E402
from agroprevision.rag.chaine import BANDEAU_SECOURS, ClientGemini, FauxLLM, Limiteur  # noqa: E402

CLE = "CLE-SECRETE-INTERFACE-0123456789"
PASSAGE = {"id": "S08-001", "doc_id": "S08", "titre": "Fiche arachide", "page_debut": 1, "page_fin": 4,
           "url": "https://exemple.invalid/s08", "texte": "La moyenne des taux de germination est d'au moins 85%.",
           "score": 0.9}
REPONSE_OK = "Il faut au moins 85 % de germination [1]."
OK = (200, {"candidates": [{"content": {"parts": [{"text": REPONSE_OK}]}}]})
INDISPONIBLE = (503, {"error": {"message": f"high demand {CLE}"}})
PAR_JOUR = (429, {"error": {"code": 429, "message": f"limit: 20 per day {CLE}", "status": "RESOURCE_EXHAUSTED",
                            "details": [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]},
                                        {"retryDelay": "70000s"}]}})
PREVISION = {"parcelle_id": "PAR0223", "annee": 2024, "culture": "Mil", "date_demandee": "2024-09-30",
             "q10": 0.81, "q50": 1.12, "q90": 1.47,
             "explication": {"facteurs": [{"nom": "NDVI de fin de période", "sens": "hausse", "contribution_t_ha": 0.21}]}}
JETON = "jeton-utilisateur-secret"


def recherche(question, culture):
    return {"refus": False, "passages": [PASSAGE]}


def recherche_vide(question, culture):
    return {"refus": True, "passages": []}


class Transport:
    """Faux transport Gemini : réponses par modèle, dans l'ordre."""

    def __init__(self, reponses):
        self.reponses, self.modeles = {m: list(r) for m, r in reponses.items()}, []

    def __call__(self, url, entetes, corps):
        modele = url.rsplit("/", 1)[1].split(":")[0]
        self.modeles.append(modele)
        return self.reponses[modele].pop(0)


def gemini(transport, relais=""):
    env = {"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "gemini-3.6-flash", "AGRO_GEMINI_MODELES_RELAIS": relais}
    compteur = CompteurAppels(transport)
    return ClientGemini(env, transport=compteur, attendre=lambda s: None), compteur


class API:
    def __init__(self, statut=200, corps=None):
        self.statut, self.corps, self.recus = statut, corps or PREVISION, []

    def __call__(self, parcelle_id, jour, jeton):
        self.recus.append((parcelle_id, jour, jeton))
        return self.statut, dict(self.corps)


def assistant(llm, tmp_path, recherche_=recherche, api=None, compteur=None):
    return Assistant(llm, recherche_, api or API(), CacheReponses(tmp_path / "cache"), empreinte_index(),
                     compteur=compteur, limiteur=Limiteur(limite=4), modele="gemini-3.6-flash")


def tout(a):
    return json.dumps([(q, x.texte, x.mentions, x.sources) for q, x in a.historique], ensure_ascii=False)


def test_reponse_normale_avec_sources(tmp_path):
    a = assistant(FauxLLM([REPONSE_OK]), tmp_path)
    x = a.poser("Quel taux de germination faut-il pour les semences d'arachide ?", JETON)
    assert x.etat == "reponse" and x.chemin == "chaine" and x.mentions == [] and x.texte == REPONSE_OK
    assert x.sources == ["Fiche arachide (S08), pages 1-4"]


def test_secours_apres_deux_503_bandeau_en_tete(tmp_path):
    t = Transport({"gemini-3.6-flash": [INDISPONIBLE, INDISPONIBLE]})
    llm, compteur = gemini(t)
    a = assistant(llm, tmp_path, compteur=compteur)
    x = a.poser("Quel taux de germination ?", JETON)
    assert t.modeles == ["gemini-3.6-flash"] * 2 and x.etat == "secours" and x.mentions[0] == BANDEAU_SECOURS
    assert not x.texte.startswith("Mode de secours") and "Fiche arachide" in x.texte and x.sources
    assert compteur.appels == 2 and "Appels réels à Google cette session : 2" in a.etat_quota()
    assert CLE not in tout(a)


def test_cache_a_la_seconde_question_identique_sans_appel(tmp_path):
    t = Transport({"gemini-3.6-flash": [OK]})
    llm, compteur = gemini(t)
    a = assistant(llm, tmp_path, compteur=compteur)
    premiere = a.poser("Quel taux de germination ?", JETON)
    seconde = a.poser("  quel taux de GERMINATION ?", JETON)
    assert premiere.etat == "reponse" and seconde.etat == "memorisee" and compteur.appels == 1
    assert seconde.mentions[0].startswith("Réponse mémorisée : réponse d'origine du ") and " UTC" in seconde.mentions[0]
    assert seconde.texte == REPONSE_OK and seconde.sources == premiere.sources


def test_cache_sans_empreinte_refuse_des_la_construction(tmp_path):
    with pytest.raises(ValueError, match="empreinte"):
        Assistant(FauxLLM([REPONSE_OK]), recherche, API(), CacheReponses(tmp_path / "cache"), " ")


def test_modele_de_relais_nomme(tmp_path):
    t = Transport({"gemini-3.6-flash": [PAR_JOUR], "gemini-3.5-flash-lite": [OK]})
    llm, _ = gemini(t, relais="gemini-3.5-flash-lite")
    x = assistant(llm, tmp_path).poser("Quel taux de germination ?", JETON)
    assert x.etat == "reponse" and x.mentions == [
        "Réponse d'un modèle de relais (gemini-3.5-flash-lite), non évalué sur les 20 questions de référence."]


@pytest.mark.parametrize("question", ["Mon numéro est le 771234567, quel engrais ?",       # D-73
                                      "Écrivez-moi à moussa@exemple.sn pour le semis."])    # D-71
def test_refus_donnees_personnelles_sans_appel(tmp_path, question):
    t = Transport({"gemini-3.6-flash": []})
    llm, compteur = gemini(t)
    x = assistant(llm, tmp_path, compteur=compteur).poser(question, JETON)
    assert x.etat == "refus" and x.mentions == [REFUS["refus-donnees-personnelles"]] and t.modeles == []
    assert "pas une panne" in x.mentions[0] and compteur.appels == 0


def test_refus_donnees_personnelles_question_de_parcelle(tmp_path):
    t = Transport({"gemini-3.6-flash": []})
    llm, _ = gemini(t)
    x = assistant(llm, tmp_path).poser("Rendement de PAR0223 ? Appelez le 77 123 45 67.", JETON)
    assert x.chemin == "agent" and x.etat == "refus" and t.modeles == []


def test_relais_nomme_sur_le_chemin_de_l_agent(tmp_path):
    texte = json.dumps({"reponse": "Indiquez la parcelle et la date."})
    reponse = (200, {"candidates": [{"content": {"parts": [{"text": texte}]}}]})
    t = Transport({"gemini-3.6-flash": [PAR_JOUR], "gemini-3.5-flash-lite": [reponse]})
    llm, _ = gemini(t, relais="gemini-3.5-flash-lite")
    x = assistant(llm, tmp_path).poser("Quel rendement pour mon mil ?", JETON)
    assert x.chemin == "agent" and x.modele == "gemini-3.5-flash-lite"
    assert x.mentions == ["Réponse d'un modèle de relais (gemini-3.5-flash-lite), non évalué sur les 20 questions de référence."]


def test_date_d_origine_inconnue():
    from agroprevision.interface.assistant import _date_lisible
    assert _date_lisible(None) == "date inconnue" and _date_lisible("2026-11-04T19:12:13Z") == "04/11/2026 à 19:12 UTC"


def test_refus_seuil_distinct_d_une_panne(tmp_path):
    x = assistant(FauxLLM([REPONSE_OK]), tmp_path, recherche_=recherche_vide).poser("Prix du mil à Dakar ?", JETON)
    assert x.etat == "refus" and x.mentions == [REFUS["refus-seuil"]] and "Panne" not in x.mentions[0]


def test_refus_du_llm(tmp_path):
    x = assistant(FauxLLM(["Je ne sais pas d'après les documents disponibles."]), tmp_path).poser("Cycle du fonio ?", JETON)
    assert x.etat == "refus" and x.mentions == [REFUS["refus-llm"]]


def test_panne_de_configuration_distincte_d_un_refus(tmp_path):
    t = Transport({"gemini-3.6-flash": [(400, {"error": {"message": f"API key not valid {CLE}"}})]})
    llm, _ = gemini(t)
    a = assistant(llm, tmp_path)
    x = a.poser("Quel taux de germination ?", JETON)
    assert x.etat == "panne" and x.mentions == [PANNE_CONFIGURATION] and "refus" not in x.mentions[0].split(":")[0]
    assert CLE not in tout(a)


def test_panne_autre(tmp_path):
    class Casse:
        nom, externe = "casse", True

        def generer(self, systeme, messages):
            from agroprevision.rag.chaine import ErreurLLM
            raise ErreurLLM("transport")
    assert assistant(Casse(), tmp_path).poser("Quel taux de germination ?", JETON).mentions == [PANNE_AUTRE]


def test_chiffre_de_parcelle_calcule_par_le_gabarit(tmp_path):
    api = API()
    llm = FauxLLM([json.dumps({"outil": "prevoir_rendement", "arguments": {"parcelle_id": "PARCELLE_1", "date": "2024-09-30"}}),
                   json.dumps({"reponse": "Le rendement prévu est de 1,12 t/ha."})])
    x = assistant(llm, tmp_path, api=api).poser("Quel rendement pour PAR0223 au 2024-09-30 ?", JETON)
    assert x.chemin == "agent" and api.recus == [("PAR0223", "2024-09-30", JETON)]      # jeton de l'utilisateur
    assert "Chiffre calculé par le modèle de prévision (gabarit)" in x.mentions[0] and "de 0,81 à 1,47 t/ha" in x.mentions[0]
    assert "PAR0223" in x.texte and "PAR0223" not in json.dumps(llm.recus, ensure_ascii=False)   # alias seulement


def test_parcelle_d_un_autre_producteur_refusee(tmp_path):
    api = API(403, {"detail": "parcelle hors de votre périmètre"})
    llm = FauxLLM([json.dumps({"outil": "prevoir_rendement", "arguments": {"parcelle_id": "PARCELLE_1", "date": "2024-09-30"}}),
                   json.dumps({"reponse": "Je ne peux pas accéder à cette parcelle : elle n'est pas dans votre périmètre."})])
    x = assistant(llm, tmp_path, api=api).poser("Rendement de PAR0001 au 2024-09-30 ?", JETON)
    assert api.recus == [("PAR0001", "2024-09-30", JETON)] and x.etat == "reponse"
    assert not any("gabarit" in m for m in x.mentions) and "t/ha" not in x.texte


def test_secours_force_n_envoie_rien(tmp_path):
    t = Transport({"gemini-3.6-flash": []})
    llm, compteur = gemini(t)
    a = assistant(llm, tmp_path, compteur=compteur)
    x = a.poser("Quel taux de germination ?", JETON, forcer_secours=True)
    assert t.modeles == [] and compteur.appels == 0 and x.mentions == [BANDEAU_FORCE]
    assert not list((tmp_path / "cache").glob("*"))                              # rien en cache non plus


def test_secours_force_question_de_parcelle_gabarit(tmp_path):
    api = API()
    x = assistant(FauxLLM([]), tmp_path, api=api).poser("Rendement de PAR0223 au 2024-09-30 ?", JETON, forcer_secours=True)
    assert x.etat == "secours" and api.recus == [("PAR0223", "2024-09-30", JETON)]
    assert x.mentions[0] == BANDEAU_FORCE and "gabarit" in x.mentions[1] and BANDEAU_SECOURS not in x.mentions


def test_mode_minimal_sans_cle(tmp_path):
    a = assistant(None, tmp_path)
    x = a.poser("Quel taux de germination ?", JETON)
    assert x.etat == "minimal" and x.mentions == [MENTION_MINIMAL] and "aucun appel à Google" in a.etat_quota()
    assert a.poser("Rendement de PAR0223 au 2024-09-30 ?", JETON).etat == "minimal"


def test_aiguillage():
    assert chemin_de("Quel rendement pour mon mil ?") == "agent" and chemin_de("Prévision pour PAR0001") == "agent"
    assert chemin_de("Quand semer l'arachide ?") == "chaine"


def test_question_jamais_ecrite_dans_un_journal(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    a = assistant(FauxLLM([REPONSE_OK]), tmp_path)
    a.poser("Question témoin XYZ-123 sur la germination ?", JETON)
    ecrits = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert all("XYZ-123" not in p.read_text(encoding="utf-8") for p in ecrits)   # cache : empreinte seulement


# --- la page ---------------------------------------------------------------------------------------------

def page(a, role="technicien"):
    at = AppTest.from_file(str(RACINE / "dashboard" / "pages" / "1_Assistant.py"), default_timeout=60)
    at.session_state["session"] = Session("test.technicien", role, JETON)
    at.session_state["assistant"] = a
    return at.run()


def visibles(at):
    morceaux = [str(e.value) for g in ("markdown", "caption", "warning", "error", "info", "text") for e in getattr(at, g)]
    return "\n".join(morceaux)


def test_page_question_reponse_et_sources(tmp_path):
    at = page(assistant(FauxLLM([REPONSE_OK]), tmp_path))
    assert not at.exception and "Places libres du limiteur dans la minute : 4 sur 4" in at.caption[0].value
    at.chat_input[0].set_value("Quel taux de germination ?").run()
    assert not at.exception
    texte = visibles(at)
    assert REPONSE_OK in texte and "Sources :" in texte and "Fiche arachide (S08), pages 1-4" in texte
    assert JETON not in texte and CLE not in texte


def test_page_secours_force_bandeau_visible_en_texte(tmp_path):
    t = Transport({"gemini-3.6-flash": []})
    llm, compteur = gemini(t)
    at = page(assistant(llm, tmp_path, compteur=compteur))
    at.toggle[0].set_value(True).run()
    at.chat_input[0].set_value("Quel taux de germination ?").run()
    assert not at.exception and at.warning[0].value == BANDEAU_FORCE and len(at.warning) == 1
    assert t.modeles == [] and CLE not in visibles(at)


def test_page_panne_sans_cle_dans_la_page(tmp_path):
    t = Transport({"gemini-3.6-flash": [(403, {"error": {"message": f"key {CLE} denied"}})]})
    llm, _ = gemini(t)
    at = page(assistant(llm, tmp_path))
    at.chat_input[0].set_value("Quel taux de germination ?").run()
    assert not at.exception and at.warning[0].value == PANNE_CONFIGURATION and CLE not in visibles(at)


def test_bandeau_force_dit_repetition_et_aucun_envoi(tmp_path):
    """Consigne 29, mode forcé : le bandeau dit FORCÉ et « aucune requête », jamais « momentanément indisponible »."""
    x = assistant(FauxLLM([]), tmp_path).poser("Quel taux de germination ?", JETON, forcer_secours=True)
    texte = " ".join(x.mentions)
    assert "FORCÉ" in BANDEAU_FORCE and "répétition" in BANDEAU_FORCE and "aucune requête n'est envoyée à Google" in BANDEAU_FORCE
    assert x.mentions[0] == BANDEAU_FORCE and "momentanément" not in texte and "panne" not in texte.replace("pas une panne", "")


def test_vraie_panne_garde_le_bandeau_de_d75(tmp_path):
    """Consigne 29, vraie panne (503 puis 503) : texte de D-75 inchangé, pas de mention de répétition."""
    assert BANDEAU_SECOURS == "Mode de secours : le service de génération est momentanément indisponible."
    t = Transport({"gemini-3.6-flash": [INDISPONIBLE, INDISPONIBLE]})
    llm, compteur = gemini(t)
    x = assistant(llm, tmp_path, compteur=compteur).poser("Quel taux de germination ?", JETON)
    assert x.mentions[0] == BANDEAU_SECOURS and BANDEAU_FORCE not in x.mentions
