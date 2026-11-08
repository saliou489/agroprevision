"""Expiration du cache des réponses (D-92, consigne 25) : horloge simulée, faux LLM, aucun réseau."""

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.rag.cache import DUREE_DEFAUT_JOURS, CacheReponses, duree_validite_jours  # noqa: E402
from agroprevision.rag.chaine import FauxLLM, Journal, repondre  # noqa: E402

PASSAGE = {"id": "S08-001", "doc_id": "S08", "titre": "Fiche arachide", "page_debut": 1, "page_fin": 4,
           "url": "https://exemple.invalid/s08", "texte": "La moyenne des taux de germination est d'au moins 85%.",
           "score": 0.9}
DEBUT = datetime(2026, 11, 1, 8, 0, tzinfo=timezone.utc)


class Horloge:
    def __init__(self):
        self.t = DEBUT

    def __call__(self):
        return self.t


def recherche(question, culture):
    return {"refus": False, "passages": [PASSAGE]}


def poser(cache, llm):
    return repondre("Quel taux de germination ?", recherche, llm, Journal(), cache=cache, empreinte_index="249a3389")


def test_valide_puis_expiree_puis_redemandee(tmp_path):
    h = Horloge()
    cache = CacheReponses(tmp_path / "cache", duree_jours=7, maintenant=h)
    llm = FauxLLM(["Il faut au moins 85 % de germination [1]."])
    assert poser(cache, llm).mode != "cache" and len(llm.recus) == 1
    h.t = DEBUT + timedelta(days=6, hours=23)
    memorisee = poser(cache, llm)
    assert memorisee.mode == "cache" and memorisee.date_origine == "2026-11-01T08:00:00Z" and len(llm.recus) == 1
    h.t = DEBUT + timedelta(days=7, minutes=1)
    redemandee = poser(cache, llm)
    assert redemandee.mode != "cache" and len(llm.recus) == 2                      # expirée : redemandée
    stockee = json.loads(next((tmp_path / "cache").glob("*.json")).read_text(encoding="utf-8"))
    assert stockee["date_utc"] == "2026-11-08T08:01:00Z"                            # réécrite avec la nouvelle date
    assert poser(cache, llm).mode == "cache" and len(llm.recus) == 2


def test_duree_modifiable_par_variable_d_environnement(tmp_path, monkeypatch):
    assert duree_validite_jours({}) == DUREE_DEFAUT_JOURS == 7
    assert duree_validite_jours({"AGRO_CACHE_DUREE_JOURS": "1.5"}) == 1.5
    for invalide in ("", "abc", "0", "-3"):
        assert duree_validite_jours({"AGRO_CACHE_DUREE_JOURS": invalide}) == 7
    monkeypatch.setenv("AGRO_CACHE_DUREE_JOURS", "1")
    h = Horloge()
    cache = CacheReponses(tmp_path / "cache", maintenant=h)
    assert cache.duree_jours == 1
    llm = FauxLLM(["Il faut au moins 85 % de germination [1]."])
    poser(cache, llm)
    h.t = DEBUT + timedelta(days=1, seconds=1)
    assert poser(cache, llm).mode != "cache" and len(llm.recus) == 2


def test_date_illisible_jamais_servie(tmp_path):
    cache = CacheReponses(tmp_path / "cache")
    (tmp_path / "cache").mkdir()
    for nom, contenu in (("a", {"texte": "x", "citations": [], "modele": "m"}),
                         ("b", {"texte": "x", "citations": [], "modele": "m", "date_utc": "hier"})):
        (tmp_path / "cache" / f"{nom}.json").write_text(json.dumps(contenu), encoding="utf-8")
        assert cache.lire(nom) is None
