"""Modèles de relais (D-85) et quota par jour (D-86) : faux transport, aucun appel réseau."""

import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.rag.chaine import (  # noqa: E402
    ClientGemini,
    ConfigurationLLM,
    ErreurConfiguration,
    ErreurDisponibilite,
    Journal,
    Limiteur,
    quota_par_jour,
    repondre,
)

CLE = "CLE-SECRETE-RELAIS-0123456789"
PASSAGE = {"id": "S08-001", "doc_id": "S08", "titre": "Fiche arachide", "page_debut": 1, "page_fin": 4,
           "url": "https://exemple.invalid/s08", "texte": "La moyenne des taux de germination est d'au moins 85%.",
           "score": 0.9}
OK = (200, {"candidates": [{"content": {"parts": [{"text": "Il faut au moins 85 % de germination [1]."}]}}]})
PAR_JOUR = (429, {"error": {"code": 429, "message": f"limit: 20 per day {CLE}", "status": "RESOURCE_EXHAUSTED",
                            "details": [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]},
                                        {"retryDelay": "70000s"}]}})
INDISPONIBLE = (503, {"error": {"message": "high demand"}})


class Transport:
    """Réponse selon le modèle de l'URL ; garde l'ordre des modèles appelés."""

    def __init__(self, reponses):
        self.reponses, self.modeles, self.pauses = {m: list(r) for m, r in reponses.items()}, [], []

    def __call__(self, url, entetes, corps):
        modele = url.rsplit("/", 1)[1].split(":")[0]
        self.modeles.append(modele)
        return self.reponses[modele].pop(0)


def client(t, relais="relais-a,relais-b", **options):
    env = {"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "principal", "AGRO_GEMINI_MODELES_RELAIS": relais}
    return ClientGemini(env, transport=t, attendre=t.pauses.append, **options)


def recherche(question, culture):
    return {"refus": False, "passages": [PASSAGE]}


def test_sans_relais_comportement_inchange():
    t = Transport({"principal": [INDISPONIBLE, INDISPONIBLE]})
    r = repondre("Germination ?", recherche, client(t, relais=""), Journal())
    assert r.mode == "sans_llm" and t.modeles == ["principal", "principal"] and not r.relais


def test_quota_par_jour_sur_le_principal_puis_relais():
    t = Transport({"principal": [PAR_JOUR], "relais-a": [OK]})
    r = repondre("Germination ?", recherche, client(t), Journal())
    assert t.modeles == ["principal", "relais-a"] and t.pauses == []                  # ni relance ni attente (D-86)
    assert r.mode == "gemini" and r.modele == "relais-a" and r.relais


def test_ordre_et_chaque_relais_une_fois_puis_secours():
    t = Transport({"principal": [INDISPONIBLE, INDISPONIBLE], "relais-a": [INDISPONIBLE], "relais-b": [PAR_JOUR]})
    r = repondre("Germination ?", recherche, client(t), Journal())
    assert t.modeles == ["principal", "principal", "relais-a", "relais-b"] and t.pauses == [8.0]
    assert r.mode == "sans_llm" and r.raison == "indisponibilite_llm" and r.modele is None


def test_quota_par_jour_partout_mode_sans_llm():
    t = Transport({"principal": [PAR_JOUR], "relais-a": [PAR_JOUR], "relais-b": [PAR_JOUR]})
    r = repondre("Germination ?", recherche, client(t), Journal())
    assert t.modeles == ["principal", "relais-a", "relais-b"] and r.mode == "sans_llm" and CLE not in r.texte


def test_principal_repond_pas_de_relais():
    t = Transport({"principal": [OK]})
    r = repondre("Germination ?", recherche, client(t), Journal())
    assert t.modeles == ["principal"] and r.modele == "principal" and not r.relais


@pytest.mark.parametrize("statut", [400, 401, 403, 404])
def test_erreur_de_configuration_d_un_relais_non_masquee(statut):
    t = Transport({"principal": [PAR_JOUR], "relais-a": [(statut, {"error": {"message": f"model not found {CLE}"}})]})
    with pytest.raises(ErreurConfiguration) as e:
        repondre("Germination ?", recherche, client(t), Journal())
    assert t.modeles == ["principal", "relais-a"] and CLE not in str(e.value)


def test_relance_desactivee_ni_relais():
    t = Transport({"principal": [PAR_JOUR]})
    with pytest.raises(ErreurDisponibilite) as e:
        client(t, relance=False).generer("s", [{"role": "utilisateur", "contenu": "q"}])
    assert t.modeles == ["principal"] and e.value.par_jour and CLE not in str(e.value)


def test_limiteur_par_modele():
    class Compte(Limiteur):
        def __init__(self):
            super().__init__(limite=10**9)
            self.modeles = []

        def reserver(self, modele):
            self.modeles.append(modele)
            return super().reserver(modele)
    lim = Compte()
    t = Transport({"principal": [PAR_JOUR], "relais-a": [OK]})
    client(t, limiteur=lim).generer("s", [{"role": "utilisateur", "contenu": "q"}])
    assert lim.modeles == ["principal", "relais-a"]


def test_quota_par_jour_detecte_et_nom_invalide_refuse():
    assert quota_par_jour(PAR_JOUR[1]) and not quota_par_jour({"error": {"message": "PerMinute"}})
    assert quota_par_jour({"error": {"message": "Generate content requests per day limit exceeded"}})
    with pytest.raises(ConfigurationLLM, match="relais invalide"):
        client(Transport({}), relais="gemini-3.5-flash-lite, Mauvais/../nom")


def test_agent_porte_le_modele_du_relais():
    from agroprevision.rag.agent import executer
    texte = '{"reponse": "Bonjour, je peux vous aider pour vos cultures."}'
    reponse = (200, {"candidates": [{"content": {"parts": [{"text": texte}]}}]})
    t = Transport({"principal": [PAR_JOUR], "relais-a": [reponse]})
    r = executer("Bonjour", client(t), "jeton", lambda p, j, k: (500, {}), recherche, Journal())
    assert r.mode == "llm" and r.modele == "relais-a" and r.relais and t.modeles == ["principal", "relais-a"]
