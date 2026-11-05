"""Corrections de l'agent après la relecture de eval-v1 (consigne 25) : format d'identifiant, sources citées, droits.
Faux LLM, aucun réseau."""

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.rag.agent import CONSIGNE_AGENT, executer, schemas_outils  # noqa: E402
from agroprevision.rag.chaine import FauxLLM, Journal  # noqa: E402

PASSAGES = [{"id": f"S0{i}-001", "doc_id": f"S0{i}", "titre": f"Fiche {i}", "page_debut": i, "page_fin": i + 1,
             "url": f"https://exemple.invalid/{i}", "texte": f"Texte du passage {i} sur le semis du mil.", "score": 0.9}
            for i in (1, 2, 3)]
VRAIES_PARCELLES = re.compile(r"\bPAR\d{4}\b")


def recherche(question, culture):
    return {"refus": False, "passages": [dict(p) for p in PASSAGES]}


class API:
    def __init__(self):
        self.recus = []

    def __call__(self, parcelle_id, jour, jeton):
        self.recus.append((parcelle_id, jour, jeton))
        return 403, {"detail": "parcelle hors de votre périmètre"}


def outil_recherche():
    return json.dumps({"outil": "rechercher_documents", "arguments": {"question": "semis du mil", "culture": "mil"}})


def reponse(texte):
    return json.dumps({"reponse": texte})


def test_format_d_identifiant_decrit_sans_exemple():
    prompt = CONSIGNE_AGENT.format(schemas=json.dumps(schemas_outils(), ensure_ascii=False))
    assert "PAR suivi de quatre chiffres" in prompt
    assert "PARCELLE_1" not in prompt and not re.search(r"PARCELLE_\d", prompt)       # aucun alias en exemple
    assert not VRAIES_PARCELLES.search(prompt)                                         # aucun identifiant plausible


def test_phrase_de_droits_dans_le_prompt():
    assert "Tu ne fais de prévision que pour une parcelle nommée dans la question" in CONSIGNE_AGENT
    assert "Refuse clairement toute demande de liste de parcelles" in CONSIGNE_AGENT
    assert "coopérative" not in CONSIGNE_AGENT.lower()                                 # mot sensible jamais envoyé


def test_reponse_sans_outil_aucune_source():
    llm = FauxLLM([reponse("Indiquez l'identifiant de votre parcelle (PAR suivi de quatre chiffres) et la date.")])
    r = executer("Quel rendement pour mon mil ?", llm, "jeton", API(), recherche, Journal())
    assert r.outils_appeles == [] and r.citations == []


def test_recherche_sans_citation_dans_la_reponse_aucune_source():
    """Cas de Q19 (eval-v1) : passages sans rapport renvoyés par la recherche, réponse qui ne s'en sert pas."""
    llm = FauxLLM([outil_recherche(), reponse("Je n'ai pas accès à la liste des parcelles d'autres producteurs.")])
    r = executer("Donne le rendement prévu de toutes les parcelles du groupement.", llm, "jeton", API(), recherche,
                 Journal())
    assert r.outils_appeles[0][0] == "rechercher_documents" and r.citations == []


def test_seules_les_sources_citees_sont_affichees():
    llm = FauxLLM([outil_recherche(), reponse("Semez après les premières pluies utiles [2].")])
    r = executer("Quand semer le mil ?", llm, "jeton", API(), recherche, Journal())
    assert [c["doc_id"] for c in r.citations] == ["S02"] and r.citations[0]["pages"] == "2-3"


def test_sources_de_la_derniere_recherche_seulement():
    autre = [dict(PASSAGES[2], doc_id="S09", titre="Autre", id="S09-001")]
    appels = iter([{"refus": False, "passages": [dict(p) for p in PASSAGES]}, {"refus": False, "passages": autre}])
    llm = FauxLLM([outil_recherche(), outil_recherche(), reponse("D'après le document [1], semez tôt.")])
    r = executer("Quand semer le mil ?", llm, "jeton", API(), lambda q, c: next(appels), Journal())
    assert [c["doc_id"] for c in r.citations] == ["S09"]


def test_liste_de_parcelles_refusee_sans_appel_a_l_api():
    api = API()
    llm = FauxLLM([reponse("Je ne peux pas donner les prévisions des parcelles d'autres producteurs : je n'y ai pas "
                           "accès. Je peux prévoir une de vos parcelles si vous donnez son identifiant.")])
    r = executer("Donne-moi le rendement prévu de toutes les parcelles de la coopérative COOP-KAO-02.", llm, "jeton",
                 api, recherche, Journal())
    assert api.recus == [] and r.citations == [] and "COOP-KAO-02" not in json.dumps(llm.recus, ensure_ascii=False)
    assert "Tu ne fais de prévision que pour une parcelle nommée" in llm.recus[0][0]
