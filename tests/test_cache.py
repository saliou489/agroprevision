"""Cache local des réponses (D-84, consigne 23) : faux LLM et faux transport, aucun appel réseau."""

import json
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

from agroprevision.rag.cache import CacheReponses, cle_cache, normaliser, version_prompt  # noqa: E402
from agroprevision.rag.chaine import (  # noqa: E402
    CONSIGNE_SYSTEME,
    ClientGemini,
    FauxLLM,
    Journal,
    ModeMinimal,
    repondre,
)

CLE = "CLE-SECRETE-CACHE-0123456789"
EMPREINTE = "249a3389"
PASSAGE = {"id": "S08-001", "doc_id": "S08", "titre": "Fiche arachide", "page_debut": 1, "page_fin": 4,
           "url": "https://exemple.invalid/s08", "texte": "La moyenne des taux de germination est d'au moins 85%.",
           "score": 0.9}


def recherche(question, culture):
    return {"refus": False, "passages": [PASSAGE]}


def base(**changes):
    args = {"question_alias": "Quel taux de germination ?", "culture": "arachide", "passages": ["S08-001"],
            "version": version_prompt(CONSIGNE_SYSTEME), "modele": "gemini-3.6-flash", "empreinte_index": EMPREINTE}
    args.update(changes)
    return cle_cache(**args)


def test_cle_stable_et_normalisee():
    assert base() == base() == base(question_alias="  quel TAUX de   germination ? ")
    assert normaliser("  A  b\tC ") == "a b c" and len(base()) == 64


@pytest.mark.parametrize("change", [{"empreinte_index": "autre"}, {"modele": "gemini-3.5-flash-lite"},
                                    {"version": version_prompt(CONSIGNE_SYSTEME + " ")}, {"culture": "mil"},
                                    {"passages": ["S08-002"]}, {"question_alias": "Autre question ?"}])
def test_un_changement_change_la_cle(change):
    assert base(**change) != base()


def test_un_faux_llm_n_est_pas_appele_deux_fois(tmp_path):
    cache = CacheReponses(tmp_path / "cache")
    llm = FauxLLM(["Il faut au moins 85 % de germination [1]."])
    r1 = repondre("Quel taux de germination ?", recherche, llm, Journal(), culture="arachide", cache=cache,
                  empreinte_index=EMPREINTE)
    r2 = repondre("quel   taux de germination ?", recherche, llm, Journal(), culture="arachide", cache=cache,
                  empreinte_index=EMPREINTE)
    assert r1.mode == "faux-llm" and r2.mode == "cache" and len(llm.recus) == 1
    assert r2.texte == r1.texte and r2.citations == r1.citations and r2.modele == "faux-llm"
    fichiers = list((tmp_path / "cache").glob("*.json"))
    assert len(fichiers) == 1 and set(json.loads(fichiers[0].read_text(encoding="utf-8"))) == {
        "texte", "citations", "modele", "date_utc"}
    r3 = repondre("Quel taux de germination ?", recherche, llm, Journal(), culture="arachide", cache=cache,
                  empreinte_index="index-reconstruit")
    assert r3.mode == "faux-llm" and len(llm.recus) == 2                  # index changé : le cache ne répond pas


@pytest.mark.parametrize("llm,question", [
    (FauxLLM(["Je ne sais pas d'après les documents disponibles."]), "Quel taux de germination ?"),   # refus du LLM
    (FauxLLM(["Réponse sans citation."]), "Quel taux de germination ?"),                             # refus de forme
    (ModeMinimal(), "Quel taux de germination ?"),                                                   # sans LLM
])
def test_entrees_interdites_jamais_ecrites(tmp_path, llm, question):
    cache = CacheReponses(tmp_path / "cache")
    repondre(question, recherche, llm, Journal(), cache=cache, empreinte_index=EMPREINTE)
    assert not (tmp_path / "cache").exists() or not list((tmp_path / "cache").glob("*.json"))


def scenario(*etapes):
    reste = list(etapes)
    return lambda u, e, c: reste.pop(0)


def test_secours_et_donnees_personnelles_jamais_en_cache(tmp_path):
    cache = CacheReponses(tmp_path / "cache")
    indisponible = (503, {"error": {"message": "high demand"}})
    client = ClientGemini({"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "m"}, transport=scenario(indisponible, indisponible),
                          attendre=lambda s: None)
    r = repondre("Quel taux de germination ?", recherche, client, Journal(), cache=cache, empreinte_index=EMPREINTE)
    assert r.mode == "sans_llm"
    client = ClientGemini({"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "m"}, transport=scenario())
    r = repondre("Germination ? Appelez le 33 821 45 67", recherche, client, Journal(), cache=cache,
                 empreinte_index=EMPREINTE)
    assert r.mode == "refus-donnees-personnelles"
    assert not (tmp_path / "cache").exists() or not list((tmp_path / "cache").glob("*.json"))


def test_alias_seulement_et_cle_absente(tmp_path):
    cache = CacheReponses(tmp_path / "cache")
    ok = (200, {"candidates": [{"content": {"parts": [{"text": "Pour PARCELLE_1, 85 % de germination [1]."}]}}]})
    client = ClientGemini({"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "gemini-3.6-flash"}, transport=scenario(ok))
    r = repondre("Germination pour PAR0223 ?", recherche, client, Journal(), cache=cache, empreinte_index=EMPREINTE)
    assert r.mode == "gemini" and r.modele == "gemini-3.6-flash"
    texte = "".join(p.read_text(encoding="utf-8") for p in (tmp_path / "cache").glob("*.json"))
    assert "PAR0223" not in texte and "PARCELLE_1" in texte and CLE not in texte


def test_sans_cache_par_defaut(tmp_path):
    llm = FauxLLM(["Il faut au moins 85 % de germination [1]."])
    for _ in range(2):
        repondre("Quel taux de germination ?", recherche, llm, Journal())
    assert len(llm.recus) == 2


def test_scripts_de_mesure_sans_cache():
    import diagnostic_gemini
    import essai_fumee_gemini
    import evaluer_questions_reference
    for module in (diagnostic_gemini, essai_fumee_gemini, evaluer_questions_reference):
        source = Path(module.__file__).read_text(encoding="utf-8")
        assert "CacheReponses" not in source and "cache=" not in source, module.__name__
        assert "--avec-cache" not in source, module.__name__                # aucune option pour l'activer


@pytest.mark.parametrize("empreinte", ["", "   "])
def test_empreinte_obligatoire_avec_un_cache(tmp_path, empreinte):
    llm = FauxLLM(["Il faut au moins 85 % de germination [1]."])
    cache = CacheReponses(tmp_path / "cache")
    with pytest.raises(ValueError, match="empreinte de l'index"):
        repondre("Quel taux de germination ?", recherche, llm, Journal(), cache=cache, empreinte_index=empreinte)
    assert llm.recus == [] and not list((tmp_path / "cache").glob("*"))         # ni appel ni écriture
    r = repondre("Quel taux de germination ?", recherche, llm, Journal(), empreinte_index="")   # sans cache : permis
    assert r.mode != "cache" and len(llm.recus) == 1


def test_reponse_memorisee_porte_sa_date_d_origine(tmp_path):
    llm = FauxLLM(["Il faut au moins 85 % de germination [1]."])
    cache = CacheReponses(tmp_path / "cache")
    premiere = repondre("Quel taux de germination ?", recherche, llm, Journal(), cache=cache, empreinte_index=EMPREINTE)
    seconde = repondre("Quel taux de germination ?", recherche, llm, Journal(), cache=cache, empreinte_index=EMPREINTE)
    stockee = json.loads(next((tmp_path / "cache").glob("*.json")).read_text(encoding="utf-8"))
    assert premiere.date_origine is None and seconde.mode == "cache" and seconde.date_origine == stockee["date_utc"]
