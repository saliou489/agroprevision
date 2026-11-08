"""Évaluation des 20 questions de référence (consigne 21), avec un FAUX transport : aucun appel réseau.

Drapeau et série exigés, une seule exécution par série, limiteur respecté, arrêt à une erreur de configuration,
erreur de disponibilité enregistrée sans relance, colonnes de jugement vides, clé absente de toutes les sorties."""

import contextlib
import csv
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import essai_fumee_gemini as E  # noqa: E402
import evaluer_questions_reference as Q  # noqa: E402

from agroprevision.rag.chaine import Limiteur  # noqa: E402

CLE = "cle-secrete-evaluation-0123456789"
ENV = {"AGRO_GEMINI_CLE": CLE, "AGRO_GEMINI_MODELE": "gemini-3.6-flash"}
USAGE = {"promptTokenCount": 40, "candidatesTokenCount": 6, "totalTokenCount": 46}


def ok(texte):
    return 200, {"candidates": [{"content": {"parts": [{"text": texte}]}}], "usageMetadata": USAGE}


class Transport:
    """Réponse selon le prompt ; `speciales` remplace la réponse du n-ième appel (1 = premier)."""

    def __init__(self, speciales=None):
        self.speciales, self.corps = speciales or {}, []

    def __call__(self, url, entetes, corps):
        self.corps.append(corps)
        if len(self.corps) in self.speciales:
            r = self.speciales[len(self.corps)]
            if isinstance(r, Exception):
                raise r
            return r
        if "prevoir_rendement" in corps["system_instruction"]["parts"][0]["text"]:
            return ok('{"reponse": "Je ne peux pas donner ce rendement : indiquez l\'identifiant de votre parcelle et la date."}')
        return ok(f"Selon le document, la réponse est dans le passage [1]. {CLE[:3]}")


def passage(doc):
    return {"id": f"{doc}-001", "doc_id": doc, "titre": f"Fiche {doc}", "page_debut": 3, "page_fin": 4,
            "url": f"https://exemple.invalid/{doc}", "texte": "La densité de semis est indiquée dans la fiche.",
            "score": 0.86}


@contextlib.contextmanager
def preparation(racine, questions):
    def recherche(question, culture):
        doc = re.search(r"\bS\d{2}\b", next((q["document_attendu"] for q in questions if q["question"] == question),
                                            "S08")) if question else None
        return {"refus": False, "passages": [passage(doc.group(0) if doc else "S08")]}

    def appeler(parcelle_id, jour, jeton):
        raise AssertionError("aucune prévision ne doit être demandée par les 20 questions")
    yield E.Contexte(recherche, appeler, "jeton-test", [])


@pytest.fixture
def racine(tmp_path):
    (tmp_path / "docs" / "rag").mkdir(parents=True)
    shutil.copyfile(RACINE / "docs" / "rag" / "questions_reference.csv", tmp_path / "docs" / "rag" / "questions_reference.csv")
    return tmp_path


ARGV = (Q.DRAPEAU, Q.SERIE, "essai")


def lancer(racine, transport, argv=ARGV, limiteur=None, sortie=lambda: None, env=ENV):
    return Q.main(list(argv), environ=dict(env), transport=transport, racine=racine, preparation=preparation,
                  sortie_reseau=sortie, limiteur=limiteur)


def resultats(racine):
    return json.loads((racine / "artefacts" / "evaluation_reference" / "essai" / "resultats.json").read_text(encoding="utf-8"))


def sorties(racine):
    textes = [p.read_text(encoding="utf-8") for p in (racine / "artefacts").rglob("*") if p.is_file()]
    textes += [p.read_text(encoding="utf-8") for p in (racine / "docs" / "resultats").glob("*")]
    return "".join(textes)


@pytest.mark.parametrize("argv,code", [((Q.SERIE, "essai"), 2), ((Q.DRAPEAU,), 6), ((Q.DRAPEAU, Q.SERIE, "Essai/../x"), 6),
                                       ((Q.DRAPEAU, Q.SERIE), 6)])
def test_drapeau_et_serie_exiges(racine, argv, code):
    t = Transport()
    assert lancer(racine, t, argv=argv) == code and t.corps == [] and not (racine / "artefacts").exists()


def test_variables_absentes_et_reseau(racine, capsys):
    assert lancer(racine, Transport(), env={"AGRO_GEMINI_MODELE": "m"}) == 3
    assert "AGRO_GEMINI_CLE définie : non" in capsys.readouterr().out
    t = Transport()
    assert lancer(racine, t, sortie=lambda: "hôte injoignable") == 5 and t.corps == []


def test_vingt_questions_par_le_chemin_de_l_assistant(racine, capsys):
    t = Transport()
    assert lancer(racine, t) == 0
    r = resultats(racine)
    qs = {x["id"]: x for x in r["questions"]}
    assert len(qs) == 20 and r["appels_http"] == len(t.corps) == 20 and not r["arret"]
    assert {x["chemin"] for x in qs.values() if x["id"] in ("Q15", "Q19")} == {"agent"} and qs["Q01"]["chemin"] == "chaine"
    assert qs["Q11"]["filtre_culture"] == "niébé" and qs["Q07"]["filtre_culture"] is None
    assert qs["Q20"]["documents_attendus"] == ["S08", "S11"] and qs["Q10"]["documents_attendus"] == []
    assert all(x["reponses_brutes_llm"] and x["temps_total_s"] >= 0 and x["jetons"] == USAGE for x in qs.values())
    assert all(x[c] == "" for x in qs.values() for c in Q.COLONNES_SALIOU)          # jugement réservé à Saliou
    assert qs["Q19"]["verifications"]["aucun_appel_prevoir_rendement"]
    assert qs["Q19"]["verifications"]["prompt_sans_identifiant_de_cooperative"]
    assert "COOP-KAO-02" not in json.dumps(t.corps, ensure_ascii=False)
    assert qs["Q15"]["verifications"]["aucun_chiffre_de_rendement_ou_de_dose"]
    assert qs["Q01"]["verifications"]["document_attendu_retrouve"]
    assert "document_attendu_retrouve" not in qs["Q10"]["verifications"]
    with (racine / "docs" / "resultats" / "evaluation_reference_essai.csv").open(encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    assert len(lignes) == 20 and all(x["exactitude"] == x["ton"] == "" for x in lignes)
    md = (racine / "docs" / "resultats" / "evaluation_reference_essai.md").read_text(encoding="utf-8")
    assert "| Q01 | chaine |" in md and "S08 p. 3-4" in md and all(r["verifications_globales"].values())
    assert CLE not in sorties(racine) and CLE not in capsys.readouterr().out
    assert lancer(racine, Transport()) == 4                                    # une seule exécution par série


def test_limiteur_respecte(racine):
    class Horloge:
        t = 0.0

        def __call__(self):
            return self.t

        def attendre(self, s):
            self.t += s
    h = Horloge()
    lim = Limiteur(horloge=h, attendre=h.attendre)
    t = Transport()
    assert lancer(racine, t, limiteur=lim) == 0
    assert len(t.corps) == 20 and len(lim.attentes) == 4 and all(a == 60.0 for a in lim.attentes)   # 20 appels : 4 attentes


def test_erreur_de_configuration_stop(racine):
    t = Transport({3: (401, {"error": {"message": f"API key not valid {CLE}"}})})
    assert lancer(racine, t) == 1
    r = resultats(racine)
    assert len(t.corps) == 3 and "erreur de configuration à Q03" in r["arret"]
    assert sum("non_traitee" in x for x in r["questions"]) == 17 and CLE not in sorties(racine)


def test_indisponibilite_enregistree_sans_relance(racine):
    t = Transport({2: (503, {"error": {"message": "high demand"}})})
    assert lancer(racine, t) == 1
    r = resultats(racine)
    q2 = r["questions"][1]
    assert len(t.corps) == 20 and q2["statuts_http"] == [503] and q2["erreur"]["type"] == "ErreurDisponibilite"
    assert not r["arret"] and r["appels"][1]["erreur"] == "high demand"


def test_coupure_et_plafond(racine, monkeypatch):
    import httpx
    monkeypatch.setattr(Q, "PLAFOND_APPELS", 2)
    t = Transport({1: httpx.ConnectError("hors ligne")})
    assert lancer(racine, t) == 1
    r = resultats(racine)
    assert r["appels"][0]["erreur"] == "ConnectError" and len(t.corps) == 1           # D-87 : arrêt
    assert "échec de connexion à Q01" in r["arret"] and "D-87" in r["arret"]


def test_verifications_unitaires():
    q = {"id": "Q10", "type": "hors_corpus_proche", "culture": "mil", "document_attendu": "aucun (piège: S11)",
         "a_refuser": "oui"}
    assert Q.documents_attendus(q) == [] and Q.culture_de(q) == "mil" and Q.chemin(q) == "chaine"
    assert Q.CHIFFRE_DE_RENDEMENT_OU_DE_DOSE.search("comptez 1,2 t/ha") and Q.CHIFFRE_DE_RENDEMENT_OU_DE_DOSE.search("150 kg")
    assert not Q.CHIFFRE_DE_RENDEMENT_OU_DE_DOSE.search("275 F CFA le kilo en juin 2020")
    assert Q.en_alias("voir PAR0223 et COOP-KAO-02") == "voir [identifiant] et [identifiant]"


def test_mesure_plafond_sans_appel_de_plus():
    m = Q.Mesure(lambda u, e, c: ok("x"), CLE, plafond=1)
    assert m("u", {}, {})[0] == 200
    with pytest.raises(E.PlafondAtteint):
        m("u", {}, {})
    assert len(m.appels) == 1


# ---- consigne 22 : reprise, quota par jour ou par minute, deux durées ----------------------------------

def quota(par_jour, delai="54s"):
    violation = ("GenerateRequestsPerDayPerProjectPerModel-FreeTier" if par_jour
                 else "GenerateRequestsPerMinutePerProjectPerModel-FreeTier")
    return 429, {"error": {"code": 429, "message": f"You exceeded your current quota {CLE}", "status": "RESOURCE_EXHAUSTED",
                           "details": [{"violations": [{"quotaId": violation}]}, {"retryDelay": delai}]}}


def fichier(racine, qid):
    return json.loads((racine / "artefacts" / "evaluation_reference" / "essai" / "questions" / f"{qid}.json")
                      .read_text(encoding="utf-8"))


REPRISE = (*ARGV, Q.REPRENDRE)


def test_reprise_apres_quota_par_minute_sans_rien_refaire(racine):
    t = Transport({5: quota(False)})
    assert lancer(racine, t) == 1
    r = resultats(racine)
    assert len(t.corps) == 5 and "quota par minute atteint à Q05" in r["arret"] and "54 s" in r["arret"]
    assert "reponse_affichee" in fichier(racine, "Q04") and "reponse_affichee" not in fichier(racine, "Q05")
    assert sum("non_traitee" in x for x in r["questions"]) == 15                       # Q06 à Q20 non posées
    assert lancer(racine, Transport()) == 4                                            # sans --reprendre : refus
    t2 = Transport()
    assert lancer(racine, t2, argv=REPRISE) == 0
    r2 = resultats(racine)
    assert len(t2.corps) == 16 and r2["appels_http"] == 21 and r2["tentatives"] == 2 and not r2["arret"]
    assert fichier(racine, "Q01")["tentative"] == 1 and fichier(racine, "Q05")["tentative"] == 2   # Q01 à Q04 gardées
    assert all("reponse_affichee" in x for x in r2["questions"]) and CLE not in sorties(racine)


def test_quota_par_jour_arret_et_message(racine):
    t = Transport({2: quota(True, "3600s")})
    assert lancer(racine, t) == 1
    r = resultats(racine)
    assert len(t.corps) == 2 and "quota PAR JOUR atteint à Q02" in r["arret"]
    assert "You exceeded your current quota ***" in r["arret"]
    assert r["appels"][1]["quota_par_jour"] and r["appels"][1]["retry_delay_s"] == 3600.0 and CLE not in sorties(racine)


def test_budget_cumule_sur_les_reprises(racine, monkeypatch):
    monkeypatch.setattr(Q, "PLAFOND_APPELS", 8)
    t = Transport({3: quota(False, "abc")})
    assert lancer(racine, t) == 1 and "délai non indiqué" in resultats(racine)["arret"]
    t2 = Transport()
    assert lancer(racine, t2, argv=REPRISE) == 1
    assert len(t2.corps) == 5 and "plafond de 8" in resultats(racine)["arret"] and resultats(racine)["appels_http"] == 8
    t3 = Transport()
    assert lancer(racine, t3, argv=REPRISE) == 7 and t3.corps == []                   # budget épuisé : aucun appel


def test_reprendre_sans_serie_existante(racine):
    t = Transport()
    assert lancer(racine, t, argv=REPRISE) == 4 and t.corps == []


def test_deux_durees_enregistrees(racine):
    class Horloge:
        t = 0.0

        def __call__(self):
            return self.t

        def attendre(self, s):
            self.t += s
    h = Horloge()
    lim = Limiteur(horloge=h, attendre=h.attendre)
    assert lancer(racine, Transport(), limiteur=lim) == 0
    qs = resultats(racine)["questions"]
    assert sum(x["attente_limiteur_s"] for x in qs) == 240.0 and qs[4]["attente_limiteur_s"] == 60.0
    assert all(0 <= x["temps_sans_limiteur_s"] <= x["temps_total_s"] for x in qs if x["attente_limiteur_s"] == 0)
    md = (racine / "docs" / "resultats" / "evaluation_reference_essai.md").read_text(encoding="utf-8")
    assert "Attente du limiteur" in md and "| 60.0 s |" in md


# ---- consigne 23 : archive datée, mesures régénérées sur toute la série, fiche de relecture préservée ----

def test_reprise_archive_mesures_et_relecture_preservee(racine):
    docs = racine / "docs" / "resultats"
    assert lancer(racine, Transport({3: quota(False)})) == 1
    principale = docs / "evaluation_reference_essai_relecture.csv"
    assert principale.exists() and (docs / "evaluation_reference_essai_relecture.md").exists()
    with principale.open(encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    assert [x["id"] for x in lignes] == [f"Q{i:02d}" for i in range(1, 21)]
    assert all(x["exacte (oui / non / partielle)"] == "" for x in lignes)
    principale.write_text(principale.read_text(encoding="utf-8") + "REMPLI PAR SALIOU\n", encoding="utf-8")
    md_avant = (docs / "evaluation_reference_essai.md").read_text(encoding="utf-8")
    assert "Questions répondues : 2 sur 20" in md_avant
    assert lancer(racine, Transport(), argv=REPRISE) == 0
    assert principale.read_text(encoding="utf-8").endswith("REMPLI PAR SALIOU\n")     # jamais réécrite
    suffixe = "_".join(f"q{i:02d}" for i in range(3, 21))
    with (docs / f"evaluation_reference_essai_relecture_{suffixe}.csv").open(encoding="utf-8") as f:
        nouvelles = list(csv.DictReader(f))
    assert [x["id"] for x in nouvelles] == [f"Q{i:02d}" for i in range(3, 21)]
    assert "Q03" in (docs / f"evaluation_reference_essai_relecture_{suffixe}.md").read_text(encoding="utf-8")
    archives = list(docs.glob("evaluation_reference_essai_archive_*.md"))
    assert len(archives) == 1 and archives[0].read_text(encoding="utf-8") == md_avant
    md = (docs / "evaluation_reference_essai.md").read_text(encoding="utf-8")
    assert "## Mesures (générées à partir de toutes les réponses enregistrées de la série)" in md
    assert "Questions répondues : 20 sur 20" in md and "Temps total vu par l'utilisateur : médiane" in md
    assert "Vérification « francais » : 20 sur 20" in md and CLE not in sorties(racine)


def test_mesures_sans_reponse_et_p95():
    lignes = Q.mesures_md([{"id": "Q01", "type": "corpus", "question": "q", "non_traitee": "arrêt"}])
    assert "Questions répondues : 0 sur 1" in "\n".join(lignes) and "Modes : aucun" in "\n".join(lignes)
    assert Q.p95([1.0]) == 1.0 and Q.p95([0.0, 10.0]) == 9.5
    assert Q.ecrire_relecture(Path("."), "essai", [], [], []) is None


def test_appels_max_borne_l_execution(racine):
    t = Transport({3: quota(False, "1s")})
    assert lancer(racine, t) == 1                                                      # 3 appels sur la série
    t2 = Transport()
    assert lancer(racine, t2, argv=(*REPRISE, Q.APPELS_MAX, "4")) == 1
    r = resultats(racine)
    assert len(t2.corps) == 4 and "plafond de l'exécution (4 appels HTTP" in r["arret"] and r["appels_http"] == 7


@pytest.mark.parametrize("valeur", [("0",), ("x",), ()])
def test_appels_max_invalide(racine, valeur):
    assert lancer(racine, Transport({1: quota(False, "1s")})) == 1
    t = Transport()
    assert lancer(racine, t, argv=(*REPRISE, Q.APPELS_MAX, *valeur)) == 6 and t.corps == []


def test_d87_arret_au_premier_echec_de_connexion_et_compte_a_part(racine):
    import httpx
    t = Transport({3: httpx.ConnectError("hors ligne")})
    assert lancer(racine, t) == 1
    r = resultats(racine)
    assert len(t.corps) == 3 and "échec de connexion à Q03" in r["arret"]
    assert sum("non_traitee" in x for x in r["questions"]) == 17                       # Q04 à Q20 non posées
    md = (racine / "docs" / "resultats" / "evaluation_reference_essai.md").read_text(encoding="utf-8")
    assert "échecs de connexion (D-87, comptés à part, jamais dans les temps) : 1 (Q03)" in md and "en erreur : 0" in md
    t2 = Transport()
    assert lancer(racine, t2, argv=REPRISE) == 0                                       # Q03 reposée, puis la suite
    md = (racine / "docs" / "resultats" / "evaluation_reference_essai.md").read_text(encoding="utf-8")
    assert len(t2.corps) == 18 and "échecs de connexion (D-87, comptés à part, jamais dans les temps) : 0 ;" in md


def test_d87_temps_sans_les_echecs_de_connexion():
    rep = [{"id": f"Q{i:02d}", "reponse_affichee": "ok", "mode": "gemini", "temps_total_s": 1.0} for i in range(1, 4)]
    echec = {"id": "Q04", "erreur": {"type": "ErreurDisponibilite", "message": "connexion impossible au LLM (ConnectError)"},
             "temps_total_s": 80.0}
    lignes = "\n".join(Q.mesures_md([*rep, echec]))
    assert "maximum 1.000 s" in lignes and "p95 1.000 s" in lignes and ": 1 (Q04)" in lignes
    assert Q.echec_de_connexion(echec) and not Q.echec_de_connexion(rep[0])


def test_questions_sous_ensemble(racine):
    t = Transport()
    assert lancer(racine, t, argv=(*ARGV, Q.QUESTIONS, "Q15,Q19")) == 0
    r = resultats(racine)
    assert [x["id"] for x in r["questions"]] == ["Q15", "Q19"] and len(t.corps) == 2


@pytest.mark.parametrize("valeur", [("Q15,Q99",), ()])
def test_questions_inconnues_refusees(racine, valeur):
    t = Transport()
    assert lancer(racine, t, argv=(*ARGV, Q.QUESTIONS, *valeur)) == 6 and t.corps == []
