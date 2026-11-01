"""Diagnostic Gemini par paliers (consigne 18), avec un FAUX transport : aucun appel réseau.

Drapeau exigé, paliers enchaînés seulement après une réussite, niveaux et délais transmis, arrêt à la première
erreur, plafond de 12 appels, palier 4 seulement sous 30 s, une seule exécution, clé absente partout."""

import contextlib
import json
import re
import shutil
import sys
import time
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import diagnostic_gemini as D  # noqa: E402
import essai_fumee_gemini as E  # noqa: E402

CLE = "cle-secrete-de-test-9876543210"
ENV = {"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "modele-de-test"}
USAGE = {"promptTokenCount": 50, "candidatesTokenCount": 5, "thoughtsTokenCount": 30, "totalTokenCount": 85}
PASSAGE = {"id": "S08-p4-0", "doc_id": "S08", "titre": "Fiche arachide", "page_debut": 4, "page_fin": 4,
           "url": "https://exemple.invalid/s08", "texte": "La moyenne des taux de germination est d'au moins 85%.",
           "score": 0.9}
PREVISION = {"culture": "Mil", "annee": 2023, "q50": 0.9712, "q10": 0.61, "q90": 1.3,
             "explication": {"facteurs": [{"nom": "NDVI", "sens": "hausse", "contribution_t_ha": 0.12}]}}


def ok(texte):
    return 200, {"candidates": [{"content": {"parts": [{"text": texte}]}}], "usageMetadata": USAGE}


class Fabrique:
    """Faux transports : réponse selon le contenu ; `speciales` remplace la réponse du n-ième appel (1 = premier)."""

    def __init__(self, speciales=None, agent_boucle=False):
        self.speciales, self.agent_boucle = speciales or {}, agent_boucle
        self.appels, self.delais = [], []

    def __call__(self, delai):
        self.delais.append(delai)

        def transport(url, entetes, corps):
            self.appels.append((delai, corps))
            if len(self.appels) in self.speciales:
                r = self.speciales[len(self.appels)]
                if isinstance(r, Exception):
                    raise r
                return r
            systeme, contenus = corps["system_instruction"]["parts"][0]["text"], corps["contents"]
            if "prevoir_rendement" in systeme:
                if len(contenus) == 1 or self.agent_boucle:
                    jour = re.search(r"\d{4}-\d{2}-\d{2}", contenus[0]["parts"][0]["text"]).group(0)
                    arguments = {"parcelle_id": "PARCELLE_1", "date": jour}
                    return ok(json.dumps({"outil": "prevoir_rendement", "arguments": arguments}))
                return ok('{"reponse": "La saison s\'annonce correcte."}')
            if D.DEMANDE_TRIVIALE in contenus[0]["parts"][0]["text"]:
                return ok("Bleu.")
            return ok("Il faut au moins 85 % de germination [1].")
        return transport


@contextlib.contextmanager
def preparation(racine, questions):
    def recherche(question, culture):
        return {"refus": True, "passages": []} if "Australie" in question else {"refus": False, "passages": [PASSAGE]}

    def appeler(parcelle_id, jour, jeton):
        return 200, {**PREVISION, "parcelle_id": parcelle_id, "date_demandee": jour}
    yield E.Contexte(recherche, appeler, "jeton-test", ["COOP-ABC-01"])


@contextlib.contextmanager
def preparation_interdite(racine, questions):
    raise AssertionError("aucune préparation après l'échec du palier 1")
    yield


@pytest.fixture
def racine(tmp_path):
    (tmp_path / "docs" / "rag").mkdir(parents=True)
    (tmp_path / "docs" / "resultats").mkdir(parents=True)
    shutil.copyfile(RACINE / "docs" / "rag" / "questions_fumee.csv", tmp_path / "docs" / "rag" / "questions_fumee.csv")
    return tmp_path


def lancer(racine, fabrique, argv=(D.DRAPEAU,), env=ENV, prep=preparation, sortie=lambda: None):
    return D.main(list(argv), environ=dict(env), fabrique=fabrique, racine=racine, preparation=prep, sortie_reseau=sortie)


def resultats(racine):
    return json.loads((racine / "artefacts" / "diagnostic_gemini" / "resultats.json").read_text(encoding="utf-8"))


def md(racine):
    return (racine / "docs" / "resultats" / "diagnostic_gemini.md").read_text(encoding="utf-8")


def tout_le_texte(racine):
    fichiers = [p for p in (racine / "artefacts").rglob("*") if p.is_file()]
    return "".join(p.read_text(encoding="utf-8") for p in fichiers) + md(racine)


def test_sans_drapeau_aucun_reseau(racine, capsys):
    f = Fabrique()
    assert lancer(racine, f, argv=(E.DRAPEAU,)) == 2                # le drapeau de la fumée ne suffit pas
    assert f.appels == [] and not (racine / "artefacts").exists() and D.DRAPEAU in capsys.readouterr().out


def test_variables_absentes_et_reseau_impossible(racine, capsys):
    assert lancer(racine, Fabrique(), env={"AGRO_GEMINI_MODELE": "m"}) == 3
    assert "AGRO_GEMINI_CLE définie : non" in capsys.readouterr().out
    assert lancer(racine, Fabrique(), sortie=lambda: "hôte injoignable") == 5
    assert not (racine / "artefacts" / "diagnostic_gemini" / "etat.json").exists()


def test_tous_les_paliers(racine, capsys):
    f = Fabrique()
    assert lancer(racine, f) == 0
    niveaux = [c["generationConfig"]["thinkingConfig"]["thinkingLevel"] for _, c in f.appels]
    assert niveaux == ["low", "low", "medium"] + ["low"] * 6 and len(f.appels) == 9   # F5 refusée sans appel
    assert [d for d, _ in f.appels] == [60.0, 90.0, 90.0] + [90.0] * 6
    s = resultats(racine)
    p = s["paliers"]
    assert all(p[n]["reussi"] for n in "1234") and p["1"]["reponse"] == "Bleu." and p["1"]["statut_http"] == 200
    assert p["1"]["jetons"] == USAGE and p["2"]["jetons"] == USAGE and p["4"]["appels_http"] == 6
    assert p["4"]["jetons"]["totalTokenCount"] == 6 * 85
    assert all(all(q["verifications"].values()) for q in p["4"]["questions"])
    assert all(s["verifications_globales"].values())
    m = md(racine)
    assert "| 1 | appel minimal" in m and "| 4 | essai de fumée" in m and "### F3 (parcelle)" in m
    assert "PAR0005" not in m and "PARCELLE_1" in m and "PAS des médianes" in m
    envoye = json.dumps([c for _, c in f.appels], ensure_ascii=False)
    assert "PAR0005" not in envoye and CLE not in envoye
    assert CLE not in tout_le_texte(racine) and CLE not in capsys.readouterr().out
    assert lancer(racine, Fabrique()) == 4                            # une seule exécution


def test_palier_1_en_echec_stop(racine):
    import httpx
    f = Fabrique({1: httpx.ReadTimeout(f"The read operation timed out {CLE}")})
    assert lancer(racine, f, prep=preparation_interdite) == 1
    assert len(f.appels) == 1
    m = md(racine)
    assert "non lancé : palier 1 en échec (STOP)" in m and "Google AI Studio" in m and "Erreur locale" in m
    assert CLE not in tout_le_texte(racine)


def test_palier_1_reponse_illisible(racine):
    f = Fabrique({1: (200, {"candidates": []})})
    assert lancer(racine, f, prep=preparation_interdite) == 1
    p1 = resultats(racine)["paliers"]["1"]
    assert not p1["reussi"] and p1["reponse"] is None and p1["erreur"]["message"] == "réponse du LLM illisible"


def test_palier_2_refuse_par_google(racine):
    f = Fabrique({2: (429, {"error": {"message": f"Quota exceeded {CLE}. Retry in 41s."}})})
    assert lancer(racine, f) == 1
    assert len(f.appels) == 2
    m = md(racine)
    assert "Code HTTP : 429 ; message de Google" in m and "Retry in 41s" in m and "non lancé : palier 2 en échec" in m
    assert CLE not in tout_le_texte(racine)


def test_palier_3_en_echec(racine):
    f = Fabrique({3: (503, {"error": {"message": "overloaded"}})})
    assert lancer(racine, f) == 1
    assert len(f.appels) == 3 and "arrêt sur erreur au palier 3" in md(racine)


def test_palier_4_seulement_sous_30_s(racine, monkeypatch):
    horloge = iter(range(0, 10_000, 40))
    monkeypatch.setattr(time, "monotonic", lambda: next(horloge))
    f = Fabrique()
    assert lancer(racine, f) == 0
    assert len(f.appels) == 3 and resultats(racine)["paliers"]["1"]["temps_total_s"] >= 30
    assert "non lancé : palier 1 ou 2 à 30 s ou plus" in md(racine)


def test_plafond_de_douze_appels(racine):
    f = Fabrique(agent_boucle=True)                                  # l'agent redemande l'outil à chaque tour
    assert lancer(racine, f) == 1
    assert len(f.appels) == 12
    s = resultats(racine)
    assert "plafond de 12" in s["erreur"]["message"] and s["appels_http"] == 12
    assert "essai arrêté avant" in md(racine)                        # F5 jamais posée


# ---- Série 2 (consigne 19) : --serie, état séparé, paliers 2 bis et 3, puis essai de fumée sous 30 s ----

SERIE2 = (D.DRAPEAU, D.SERIE, "consigne19")


def md2(racine):
    return (racine / "docs" / "resultats" / "diagnostic_gemini_serie2.md").read_text(encoding="utf-8")


def fumee2(racine):
    return racine / "docs" / "resultats" / "essai_fumee_gemini_serie2.md"


def artefacts(racine):
    return "".join(p.read_text(encoding="utf-8") for p in (racine / "artefacts").rglob("*") if p.is_file())


def resultats2(racine):
    return json.loads((racine / "artefacts" / "diagnostic_gemini" / "consigne19" / "resultats.json")
                      .read_text(encoding="utf-8"))


@pytest.mark.parametrize("argv", [(D.DRAPEAU, D.SERIE), (D.DRAPEAU, D.SERIE, "consigne18"), (D.SERIE, "consigne19")])
def test_serie_absente_inconnue_ou_sans_drapeau(racine, argv, capsys):
    f = Fabrique()
    assert lancer(racine, f, argv=argv) in (2, 6)
    assert f.appels == [] and not (racine / "artefacts").exists()


def test_serie2_complete(racine, capsys):
    assert lancer(racine, Fabrique()) == 0                            # série 1 déjà faite : ne bloque pas la série 2
    f = Fabrique()
    assert lancer(racine, f, argv=SERIE2) == 0
    assert "Série : consigne19" in capsys.readouterr().out
    assert len(f.appels) == 8                                         # 2 bis, 3, puis 6 appels de fumée (F5 refusée)
    assert [c["generationConfig"] for _, c in f.appels] == (
        [{"thinkingConfig": {"thinkingLevel": "low"}}, {"thinkingConfig": {"thinkingLevel": "medium"}}]
        + [{"thinkingConfig": {"thinkingLevel": "low"}}] * 6)
    assert all("temperature" not in json.dumps(c) for _, c in f.appels) and f.delais == [90.0] * 4
    s = resultats2(racine)
    assert s["serie"] == "consigne19" and s["appels_http"] == 8 and len(s["envois"]) == 8
    assert all(e["octets_corps"] > 0 and not e["temperature_envoyee"] for e in s["envois"])
    assert all(s["verifications_globales"].values()) and s["paliers"]["2bis"]["jetons"] == USAGE
    assert all(all(q["verifications"].values()) for q in s["paliers"]["fumee"]["questions"])
    m = md2(racine)
    assert "| 2 bis | question F1" in m and "| fumée | essai de fumée" in m and "3.5 s" in m and "PAS des médianes" in m
    assert "Pistes restantes" not in m and "| F5 |" in m
    f2 = fumee2(racine).read_text(encoding="utf-8")
    assert f2.startswith("# Essai de fumée Gemini, série 2 (consigne 19, série `consigne19`)")
    assert "--serie consigne19" in f2 and "cumul de la série" in f2 and "aucune_temperature_envoyee | oui" in f2
    assert "PAR0005" not in m + f2 and CLE not in tout_le_texte(racine) + artefacts(racine) + m + f2
    assert lancer(racine, Fabrique(), argv=SERIE2) == 4               # une seule exécution par série


def test_serie2_palier_2bis_en_echec_stop(racine):
    import httpx
    f = Fabrique({1: httpx.ReadTimeout(f"The read operation timed out {CLE}")})
    assert lancer(racine, f, argv=SERIE2) == 1
    assert len(f.appels) == 1 and not fumee2(racine).exists()
    m = md2(racine)
    assert "Pistes restantes" in m and "hors Docker" in m and "non lancé : palier 2 bis en échec (STOP)" in m
    assert "Erreur locale" in m and CLE not in m + artefacts(racine)


def test_serie2_palier_3_en_echec(racine):
    f = Fabrique({2: (503, {"error": {"message": "overloaded"}})})
    assert lancer(racine, f, argv=SERIE2) == 1
    assert len(f.appels) == 2 and "arrêt sur erreur au palier 3" in md2(racine) and not fumee2(racine).exists()


def test_serie2_fumee_seulement_sous_30_s(racine, monkeypatch):
    horloge = iter(range(0, 10_000, 40))
    monkeypatch.setattr(time, "monotonic", lambda: next(horloge))
    f = Fabrique()
    assert lancer(racine, f, argv=SERIE2) == 0
    assert len(f.appels) == 2 and "palier 2 bis à 30 s ou plus" in md2(racine) and not fumee2(racine).exists()


def test_serie2_erreur_pendant_la_fumee(racine):
    f = Fabrique({5: (429, {"error": {"message": f"Quota exceeded {CLE}"}})})   # 1er appel de F3 (agent)
    assert lancer(racine, f, argv=SERIE2) == 1
    assert len(f.appels) == 5
    m, f2 = md2(racine), fumee2(racine).read_text(encoding="utf-8")
    assert "| F3 | non traitée" in m and "| F2 | `gemini`" in m
    assert "Code HTTP : 429" in f2 and "essai arrêté avant" in f2 and CLE not in m + f2


def test_serie2_reseau_impossible(racine, capsys):
    f = Fabrique()
    assert lancer(racine, f, argv=SERIE2, sortie=lambda: "hôte injoignable") == 5
    assert f.appels == [] and not (racine / "artefacts" / "diagnostic_gemini" / "consigne19" / "etat.json").exists()
