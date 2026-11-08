"""Audit des exigences P1 « à réaliser » (consigne 32). La matrice est LUE, jamais modifiée.

Usage : python scripts/audit_a_realiser_p1.py  (écrit docs/resultats/audit_a_realiser_P1.csv et .md)
Pour chaque ligne : la preuve qui existe, ce qui manque, l'action, et un état. Les chemins cités sont vérifiés.
États : « preuve complète », « partielle », « aucune », « attend Saliou » (preuve écrite, mais lecture à trancher),
« à vérifier dans Jira » (lignes Scrum et preuves Jira : non jugées ici).
"""

# ruff: noqa: E501  (table de texte de l'audit)
import csv
import re
import sys
from pathlib import Path

RACINE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
MATRICE = RACINE / "docs" / "matrice_conformite.csv"
JIRA = "à vérifier dans Jira par la session vérification"
COMPLETE, PARTIELLE, AUCUNE, ATTEND, A_JIRA = "preuve complète", "partielle", "aucune", "attend Saliou", "à vérifier dans Jira"
ORDRE = {COMPLETE: 0, ATTEND: 1, PARTIELLE: 2, AUCUNE: 3, A_JIRA: 4}
Q2_C31 = "question 2 de la consigne 31 : Saliou dit si le 5 sur 5 vaut pour EVA-04"

# id : (état, preuve existante, ce qui manque, action)
AUDIT = {
    "EF-30": (PARTIELLE, "`docs/resultats/relecture_eval-v1_bilan.md` (13 exactes sur 20)",
              "fidélité ≥ 85 % : 65 % mesurés si « exacte » est lu ainsi ; Saliou a écarté cette lecture", "mesure de fidélité à définir, ou écart écrit dans L6"),
    "EF-31": (PARTIELLE, "`docs/resultats/matrice_propositions_eval.md` ; EVA-03 conforme",
              "100 % de citations à établir sur le chemin de l'agent", "compter les citations de l'agent dans les séries relues"),
    "EF-32": (ATTEND, "`docs/resultats/controles_reels_AGT-01.md` (5 appels corrects sur 5)", Q2_C31, "attendre la réponse de Saliou"),
    "ENF-02": (PARTIELLE, "`docs/resultats/evaluation_reference_eval-v1.md` (médiane 4,505 s)",
               "25 questions, premier jeton, à froid et à chaud", "écrire l'écart dans L6"),
    "ENF-04": (AUCUNE, "`docs/decisions_et_ambiguities.md` (D-79, risque accepté)", "aucun LLM local installé ni mesuré", "à écrire comme non couvert"),
    "REP-03": (PARTIELLE, "`docs/resultats/controle_performance_mlflow.md`", "décompte runs = configurations non fait", "compter les runs par script"),
    "REP-04": (PARTIELLE, "`notebooks/agroprevision_L3.ipynb` ; `docs/livrables/L3_lisez_moi.md`",
               "L4 non écrit ; écart à l'arrondi près, pas nul au sens strict", "comparer au L4 quand il existe"),
    "LLM-01": (PARTIELLE, "`docs/decisions_et_ambiguities.md` (D-02, D-79)", "règle préenregistrée non satisfaite ; choix de Saliou", "écrire l'écart dans L6"),
    "LLM-02": (PARTIELLE, "`docs/rag/champs_envoyes.md` ; `docs/resultats/evaluation_reference_eval-v1.md`", "fiche LLM non écrite, coût non lu", "rédiger L6"),
    "EVA-01": (PARTIELLE, "`docs/resultats/relecture_eval-v1_bilan.md`", "65 % contre 85 % ; fidélité non mesurée en tant que telle", "écrire l'écart dans L6"),
    "EVA-02": (AUCUNE, "`docs/resultats/relecture_eval-v1_bilan.md` (ne juge pas affirmation par affirmation)", "taux d'hallucination", "grille par affirmation, ou écart écrit"),
    "EVA-04": (ATTEND, "`docs/resultats/controles_reels_AGT-01.md` (5 appels corrects sur 5)", Q2_C31, "attendre la réponse de Saliou"),
    "EVA-05": (AUCUNE, "aucune série sans RAG", "série sans contexte (appels réels)", "autorisation d'appels, ou écart écrit"),
    "GF-01": (PARTIELLE, "`src/agroprevision/rag/chaine.py` (consigne système)", "détection et jeu de questions de dose", "écrire le test et le jeu"),
    "STK-08": (COMPLETE, "`src/agroprevision/rag/chaine.py` (ClientGemini) ; `requirements.lock` ; `docs/decisions_et_ambiguities.md` (D-02)", "rien", "aucune"),
    "STK-09": (COMPLETE, "`docs/rag/questions_reference.csv` ; `docs/resultats/evaluation_reference_eval-v1_relecture.csv` ; `scripts/evaluer_questions_reference.py`", "rien", "aucune"),
    "ENV-01": (PARTIELLE, "`docs/demo/controle_demarrage_05-11.md`", "installation sur machine vierge", "essai par Saliou"),
    "ENV-02": (COMPLETE, "`docs/resultats/US18_shap.md` (temps CPU) ; `docs/resultats/US21_api.md`", "rien", "aucune"),
    "L1": (AUCUNE, "aucun fichier L1 dans `docs/livrables`", "note de cadrage de 2 pages", "rédiger à partir de `docs/plan_de_developpement.md`"),
    "L3": (COMPLETE, "`notebooks/agroprevision_L3.ipynb` ; `docs/livrables/agroprevision_L3.html` ; `tests/test_notebook_L3.py`", "rien pour le format demandé", "aucune"),
    "L4": (PARTIELLE, "`docs/livrables/rapport_materiaux.md` ; `docs/resultats/T_resultats.md`", "rapport PDF de 10 pages au plus", "rédiger"),
    "L5": (PARTIELLE, "`docs/rag/registre_sources.csv` ; `docs/rag/questions_reference.csv`", "12 documents sur 30 ; JSON", "écrire l'écart"),
    "L6": (PARTIELLE, "`docs/resultats/relecture_eval-v1_bilan.md` ; `docs/resultats/controles_reels_plan.md`", "fiche et rapport PDF", "rédiger"),
    "L7": (PARTIELLE, "`docker-compose.yml` ; `docs/demo/controle_demarrage_05-11.md`", "fusion dans main ; machine vierge", "PR et essai par Saliou"),
    "L8": (PARTIELLE, "`README.md` ; `docs/technique.md`", "captures (`docs/livrables/L8_captures_a_faire.md`)", "captures par Saliou"),
    "L9": (AUCUNE, "`docs/demo/plan_demonstration.md`", "présentation", "PowerPoint lundi matin"),
    "L10": (A_JIRA, JIRA, JIRA, JIRA),
    "TST-03": (PARTIELLE, "`docs/resultats/T_resultats.md` ; `docs/resultats/US16_gain_reference.csv`", "test pytest « le modèle final bat la référence »", "écrire le test sur les fichiers de résultats"),
    "TST-06": (PARTIELLE, "`scripts/evaluer_questions_reference.py`", "rejeu automatique à chaque prompt (appels réels)", "écrire la limite"),
    "REC-01": (PARTIELLE, "`README.md`", "répétition sur machine vierge", "essai par Saliou"),
    "REC-02": (PARTIELLE, "`docs/livrables/L3_lisez_moi.md`", "L4 à comparer", "après L4"),
    "REC-03": (AUCUNE, "aucun `docs/cahier_de_recette.md`", "cahier d'environ 20 cas", "rédiger"),
    "REC-04": (PARTIELLE, "`docs/demo/plan_demonstration.md`", "répétition avec des questions inédites", "répétition lundi"),
    "REC-05": (AUCUNE, "aucune preuve documentaire possible", "maîtrise orale de Saliou", "répétition lundi"),
    "REC-06": (AUCUNE, "aucune preuve documentaire possible", "règle de rendu, à constater au dépôt", "rendu mardi"),
    "DEC-D02": (PARTIELLE, "`docs/decisions_et_ambiguities.md` (D-02)", "aucun LLM local mesuré ; une seule mesure de latence", "écrire l'écart dans L6"),
}
for sid in ("SCR-01", "SCR-02", "SCR-03", "SCR-04", "SCR-05", "SCR-06", "SCR-08", "SCR-09", "SCR-10", "SCR-11", "SCR-13", "SCR-14"):
    AUDIT[sid] = (A_JIRA, JIRA, JIRA, JIRA)


def chemins_absents(racine: Path) -> list[str]:
    cites = {c for v in AUDIT.values() for champ in v[1:] for c in re.findall(r"`([^`]+\.\w+)`", champ)}
    attendus_absents = {"docs/cahier_de_recette.md"}
    return sorted(c for c in cites - attendus_absents if not (racine / c).exists())


def main() -> None:
    lignes = list(csv.reader(MATRICE.open(encoding="utf-8-sig"), delimiter=";"))
    i = {c: lignes[0].index(c) for c in ("id", "intitule", "priorite", "critere_acceptation", "statut")}
    a_faire = [x for x in lignes[1:] if x[i["priorite"]] == "P1" and x[i["statut"]] == "à réaliser"]
    ids = [x[i["id"]] for x in a_faire]
    assert sorted(ids) == sorted(AUDIT), set(ids) ^ set(AUDIT)
    absents = chemins_absents(RACINE)
    assert not absents, absents
    sortie = [{"id": x[i["id"]], "critere": x[i["critere_acceptation"]], "etat": AUDIT[x[i["id"]]][0],
               "preuve_existante": AUDIT[x[i["id"]]][1], "manque": AUDIT[x[i["id"]]][2], "action": AUDIT[x[i["id"]]][3]}
              for x in a_faire]
    sortie.sort(key=lambda r: (ORDRE[r["etat"]], r["id"]))
    res = RACINE / "docs" / "resultats"
    with (res / "audit_a_realiser_P1.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(sortie[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(sortie)
    compte = {e: sum(r["etat"] == e for r in sortie) for e in ORDRE}
    md = ["# Audit des exigences P1 « à réaliser » (consigne 32)", "",
          "> Généré par `scripts/audit_a_realiser_p1.py`. La matrice est lue, **non modifiée**. Les chemins cités sont vérifiés par le script.",
          "> Les lignes Scrum et les preuves Jira ne sont pas jugées ici.", "",
          f"**{len(sortie)} lignes** : " + " ; ".join(f"{e} {n}" for e, n in compte.items()) + ".", "",
          f"**Preuve existante complète : {compte[COMPLETE]}.** Ce compte ne met rien « conforme » : Saliou décide.", "",
          "| Id | Critère | État | Preuve existante | Manque | Action |", "|---|---|---|---|---|---|"]
    md += ["| " + " | ".join(str(r[k]).replace("|", "/").replace("\n", " ") for k in ("id", "critere", "etat", "preuve_existante", "manque", "action")) + " |"
           for r in sortie]
    (res / "audit_a_realiser_P1.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))
    print(f"{len(sortie)} lignes ; {compte}")


if __name__ == "__main__":
    main()
