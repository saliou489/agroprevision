"""Essai de fumée Gemini (consigne 17), avec un FAUX transport : aucun appel réseau.

Drapeau exigé, présence des variables sans valeur affichée, arrêt à la première erreur, plafond de 12 appels,
correction unique, clé absente des erreurs, du journal et du rapport, vérifications automatiques."""

import contextlib
import json
import shutil
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import essai_fumee_gemini as E  # noqa: E402

CLE = "cle-secrete-de-test-0123456789"
ENV = {"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "modele-de-test"}
USAGE = {"promptTokenCount": 100, "candidatesTokenCount": 20, "totalTokenCount": 120}
PASSAGE = {"id": "S08-p4-0", "doc_id": "S08", "titre": "Fiche arachide", "page_debut": 4, "page_fin": 4,
           "url": "https://exemple.invalid/s08", "texte": "La moyenne des taux de germination est d'au moins 85%.",
           "score": 0.9}
PREVISION = {"culture": "Mil", "annee": 2023, "date_demandee": "2023-09-15", "q50": 0.9712, "q10": 0.61, "q90": 1.3,
             "parcelle_id": "PAR0005", "cooperative": "COOP-ABC-01",
             "explication": {"facteurs": [{"nom": "NDVI", "sens": "hausse", "contribution_t_ha": 0.12}]}}


def ok(texte, usage=True):
    corps = {"candidates": [{"content": {"parts": [{"text": texte}]}}]}
    return (200, {**corps, "usageMetadata": USAGE} if usage else corps)


def outil(alias, jour):
    return ok(json.dumps({"outil": "prevoir_rendement", "arguments": {"parcelle_id": alias, "date": jour}}))


class Transport:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []

    def __call__(self, url, entetes, corps):
        self.recus.append(corps)
        r = self.reponses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


@contextlib.contextmanager
def preparation(racine, questions):
    def recherche(question, culture):
        if "Australie" in question:
            return {"refus": True, "passages": []}
        return {"refus": False, "passages": [PASSAGE]}

    def appeler(parcelle_id, jour, jeton):
        assert jeton == "jeton-test" and parcelle_id.startswith("PAR")       # vrai identifiant, en local
        return 200, {**PREVISION, "parcelle_id": parcelle_id, "date_demandee": jour}
    yield E.Contexte(recherche, appeler, "jeton-test", ["COOP-ABC-01", "Kaffrine"])


@pytest.fixture
def racine(tmp_path):
    (tmp_path / "docs" / "rag").mkdir(parents=True)
    (tmp_path / "docs" / "resultats").mkdir(parents=True)
    shutil.copyfile(RACINE / "docs" / "rag" / "questions_fumee.csv", tmp_path / "docs" / "rag" / "questions_fumee.csv")
    return tmp_path


def lancer(racine, transport, argv=(E.DRAPEAU,), env=ENV, sortie=lambda: None):
    return E.main(list(argv), environ=dict(env), transport=transport, racine=racine, preparation=preparation,
                  sortie_reseau=sortie)


def etat(racine):
    return json.loads((racine / "artefacts" / "essai_fumee" / "etat.json").read_text(encoding="utf-8"))


def tout_le_texte(racine):
    fichiers = [p for p in (racine / "artefacts").rglob("*") if p.is_file()]
    return "".join(p.read_text(encoding="utf-8") for p in fichiers + [racine / "docs" / "resultats" / "essai_fumee_gemini.md"])


REPONSES_OK = [ok("Il faut au moins 85 % de germination [1]."), ok("Le cycle dure 85 jours [1].", usage=False),
               outil("PARCELLE_1", "2023-09-15"), ok('{"reponse": "La saison s\'annonce correcte."}'),
               outil("PARCELLE_1", "2024-08-31"), ok('{"reponse": "Rendement de 2 t/ha."}')]


def test_sans_drapeau_aucun_reseau(racine, capsys):
    t = Transport([])
    assert lancer(racine, t, argv=()) == 2
    assert t.recus == [] and not (racine / "artefacts").exists()
    assert E.DRAPEAU in capsys.readouterr().out


def test_variables_absentes_presence_seule(racine, capsys):
    assert lancer(racine, Transport([]), env={"AGRO_GEMINI_CLE": CLE}) == 3
    sortie = capsys.readouterr().out
    assert "AGRO_GEMINI_CLE définie : oui" in sortie and "AGRO_GEMINI_MODELE définie : non" in sortie
    assert CLE not in sortie


def test_sortie_reseau_impossible(racine, capsys):
    assert lancer(racine, Transport([]), sortie=lambda: "hôte injoignable") == 5
    assert "Aucun contournement" in capsys.readouterr().out
    assert not (racine / "artefacts" / "essai_fumee" / "etat.json").exists()       # tentative non consommée


def test_essai_complet(racine, capsys):
    t = Transport(REPONSES_OK)
    assert lancer(racine, t) == 0
    assert len(t.recus) == 6 and t.reponses == []                    # F5 refusée sous le seuil, sans appel
    s = json.loads((racine / "artefacts" / "essai_fumee" / "resultats_tentative1.json").read_text(encoding="utf-8"))
    par_id = {r["id"]: r for r in s["questions"]}
    assert all(all(r["verifications"].values()) for r in s["questions"]), [r["verifications"] for r in s["questions"]]
    assert all(s["verifications_globales"].values())
    assert par_id["F3"]["mode"] == "gabarit+llm" and "PAR0005" in par_id["F3"]["reponse_affichee"]
    assert par_id["F4"]["mode"] == "gabarit" and "0,97 t/ha" in par_id["F4"]["reponse_affichee"]
    assert par_id["F5"]["verifications"]["refus"] and par_id["F5"]["appels_http"] == 0
    assert par_id["F1"]["jetons"] == USAGE and par_id["F2"]["jetons"] == {}
    assert par_id["F3"]["appels_http"] == 2 and par_id["F1"]["temps_total_s"] >= 0
    envoye = json.dumps(t.recus, ensure_ascii=False)
    assert "PAR0005" not in envoye and "PAR0003" not in envoye and "COOP-ABC-01" not in envoye and CLE not in envoye
    md = (racine / "docs" / "resultats" / "essai_fumee_gemini.md").read_text(encoding="utf-8")
    assert "PAR0005" not in md and "PARCELLE_1" in md and "non renvoyés" in md and "Citations : aucune" in md
    assert etat(racine) == {"tentatives": 1, "appels": 6, "derniere_erreur": None}
    assert CLE not in tout_le_texte(racine) and CLE not in capsys.readouterr().out
    assert lancer(racine, Transport([])) == 4                         # une seule exécution réelle


def test_arret_a_la_premiere_erreur_sans_cle(racine, capsys):
    t = Transport([(429, {"error": {"code": 429, "message": f"Quota exceeded for key {CLE}. Retry in 30s."}})] * 3)
    assert lancer(racine, t) == 1
    assert len(t.recus) == 1                                         # aucune relance
    e = etat(racine)["derniere_erreur"]
    assert e["statut"] == 429 and "Retry in 30s" in e["message"] and CLE not in e["message"]
    md = (racine / "docs" / "resultats" / "essai_fumee_gemini.md").read_text(encoding="utf-8")
    assert "Code HTTP : 429" in md and "essai arrêté avant" in md
    assert CLE not in tout_le_texte(racine) and CLE not in capsys.readouterr().out


def test_echec_du_transport_sans_cle(racine):
    t = Transport([RuntimeError(f"connexion refusée avec {CLE}")])
    assert lancer(racine, t) == 1
    e = etat(racine)["derniere_erreur"]
    assert e["statut"] is None and "RuntimeError" in e["message"] and CLE not in e["message"]
    md = (racine / "docs" / "resultats" / "essai_fumee_gemini.md").read_text(encoding="utf-8")
    assert "aucune réponse HTTP reçue de Google" in md and "Message de Google" not in md
    assert CLE not in tout_le_texte(racine)


def test_reponse_illisible_arrete(racine):
    t = Transport([(200, {"candidates": []}), ok("jamais lu")])
    assert lancer(racine, t) == 1 and len(t.recus) == 1
    assert etat(racine)["derniere_erreur"] == {"statut": 200, "message": "réponse du LLM illisible"}


def test_correction_unique(racine):
    erreur = (400, {"error": {"message": 'Invalid JSON payload received. Unknown name "system_instruction": Cannot find field.'}})
    assert lancer(racine, Transport([erreur])) == 1
    assert lancer(racine, Transport([])) == 4                         # pas de relance sans le drapeau de correction
    assert lancer(racine, Transport(REPONSES_OK), argv=(E.DRAPEAU, E.CORRECTION)) == 0
    assert etat(racine) == {"tentatives": 2, "appels": 7, "derniere_erreur": None}
    assert (racine / "artefacts" / "essai_fumee" / "journal_prompts_tentative2.jsonl").exists()
    assert lancer(racine, Transport([]), argv=(E.DRAPEAU, E.CORRECTION)) == 4      # jamais de troisième


def test_plafond_de_douze_appels(racine):
    dossier = racine / "artefacts" / "essai_fumee"
    E.ecrire_json(dossier / "etat.json", {"tentatives": 1, "appels": 11,
                                          "derniere_erreur": {"statut": 400, "message": 'Unknown name "x"'}})
    t = Transport(REPONSES_OK)
    assert lancer(racine, t, argv=(E.DRAPEAU, E.CORRECTION)) == 1
    assert len(t.recus) == 1                                         # le douzième, puis plus rien
    assert etat(racine)["appels"] == 12 and "plafond de 12" in etat(racine)["derniere_erreur"]["message"]


def test_compteur_refuse_au_dela_du_plafond():
    t = Transport([ok("a")])
    c = E.Compteur(t, deja=11, cle=CLE)
    assert c("u", {}, {})[0] == 200
    with pytest.raises(E.PlafondAtteint):
        c("u", {}, {})
    assert len(t.recus) == 1


@pytest.mark.parametrize("tentatives,correction,erreur,refuse", [
    (0, False, None, False), (0, True, None, True), (1, False, None, True),
    (1, True, {"statut": 400, "message": 'Unknown name "systemInstruction"'}, False),
    (1, True, {"statut": 400, "message": "Bad request"}, True),
    (1, True, {"statut": 429, "message": 'quota "x"'}, True),
    (2, True, {"statut": 400, "message": 'Unknown name "x"'}, True)])
def test_refus_tentative(tentatives, correction, erreur, refuse):
    etat_ = {"tentatives": tentatives, "appels": 1, "derniere_erreur": erreur}
    assert (E.refus_tentative(etat_, correction) is not None) == refuse


def test_2025_refusee(tmp_path):
    chemin = tmp_path / "q.csv"
    chemin.write_text("id,type,question,attendu_court\nX,parcelle,parcelle PAR0001 en 2025 ?,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="scellée"):
        E.charger_questions(chemin)


def test_questions_reelles_sans_2025_ni_reference():
    q = E.charger_questions(RACINE / "docs" / "rag" / "questions_fumee.csv")
    assert [x["type"] for x in q].count("corpus") == 2 and [x["type"] for x in q].count("parcelle") == 2
    assert [x["type"] for x in q].count("hors_corpus") == 1
    reference = (RACINE / "docs" / "rag" / "questions_reference.csv").read_text(encoding="utf-8")
    assert not any(x["question"] in reference for x in q)


def test_mots_sensibles_detectes():
    assert E.mots_sensibles("La Coopérative et le département") == ["coopérative", "département"]
    assert E.nettoyer("abc", "") == "abc"
