"""Tri des exigences P1 « partiellement conformes » (consigne 29). La matrice n'est PAS modifiée.

Usage : python scripts/tri_partielles_p1.py  (écrit docs/resultats/tri_partielles_P1.csv et .md)
"""

import csv
import sys
from pathlib import Path

RACINE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
MATRICE = RACINE / "docs" / "matrice_conformite.csv"
ORDRE = {"petit": 0, "moyen": 1, "grand": 2, "décision de Saliou": 3}

# id : (déjà prouvé, ce qui manque, effort, jugement de Saliou nécessaire, action proposée)
T = "ordre écrit de l'évaluation T (2025)"
TRI = {
    "EF-01": ("tests/test_schemas.py (schéma propre, chaque anomalie) ; data/clean/rapport_qualite.md",
              "tests « colonne manquante → erreur » et « type invalide → erreur » sur le schéma brut",
              "petit", "non", "écrire les 2 tests sur src/agroprevision/schemas.py"),
    "EF-04": ("data/clean/rapport_qualite.md (N01 à N03 : interpolation + Savitzky-Golay)",
              "comparaison de 2 méthodes de comblement sur trous simulés", "moyen", "non",
              "script de trous simulés + tableau d'erreur (plusieurs heures)"),
    "EF-11": ("docs/resultats/US16_comparaison.md ; US17_calibration.md ; runs MLflow", "résultats sur T", "décision de Saliou",
              "oui", T),
    "EF-13": ("tests/test_api.py (q10/q50/q90 servis, triés, ≥ 0)", "couverture mesurée sur 2025", "décision de Saliou",
              "oui", T),
    "EF-14": ("tests/test_prevision.py (3 facteurs servis) ; docs/resultats/US18_shap.md (importance globale)",
              "importance globale servie par l'API", "moyen", "oui",
              "nouveau point d'accès : nouvelle fonctionnalité après le gel du 06/11, à autoriser"),
    "EF-23": ("notebooks/agroprevision_L3.ipynb (valeurs de la page = fichier US16, recalculées depuis les prédictions) ; "
              "docs/resultats/controle_performance_mlflow.md", "découpage « par année » ; 16 valeurs sans équivalent MLflow",
              "décision de Saliou", "oui", "dire si le protocole D (année sèche) vaut « par année »"),
    "EF-34": ("tests/test_assistant_interface.py ; docs/demo/controle_demarrage_05-11.md",
              "captures L8 ; outils appelés non affichés",
              "décision de Saliou", "oui", "captures à faire par Saliou (docs/livrables/L8_captures_a_faire.md)"),
    "ENF-01": ("docs/resultats/US21_api.md (p95 204 à 273 ms)", "« poste cible » défini et mesure dessus", "décision de Saliou",
               "oui", "désigner le poste cible"),
    "ENF-07": (".env.example ; docs/scrum/fusion_dans_main.md § 4 (recherche de motifs de clé dans tout l'historique : 0)",
               "scan par un outil dédié (gitleaks) absent", "petit", "oui",
               "faire valoir la recherche de la consigne 28 comme « scan », ou installer gitleaks (dépendance)"),
    "ENF-08": ("docs/rag/champs_envoyes.md ; vérification automatique des 20 prompts", "noms propres non détectables (limite)",
               "décision de Saliou", "oui", "accepter la limite écrite"),
    "ENF-09": ("tests/test_api.py (version du paquet, commit, SHA des données dans chaque réponse)",
               "prévisions servies non enregistrées dans une table", "décision de Saliou", "oui",
               "dire si « enregistre » veut dire « porte » (fait) ou « stocke » (à faire)"),
    "ENF-10": ("l'API charge le paquet désigné avec vérification d'empreinte (tests/test_api.py)", "registre de modèles MLflow",
               "moyen", "non", "enregistrer le paquet dans le registre MLflow ; nouvelle fonctionnalité après le gel"),
    "ENF-13": ("docs/demo/controle_demarrage_05-11.md (up -d avec profils, santé)",
               "une seule commande ; essai sur machine vierge (US29)",
               "moyen", "oui", "essai sur machine vierge à faire par Saliou"),
    "MOD-01": ("docs/resultats/US13_reference_departement_culture.csv ; tests/test_modeles.py", "calcul sur T",
               "décision de Saliou", "oui", T),
    "MOD-04": ("tests/test_gru.py ; docs/resultats/US17_calibration.md (S, D, ST)", "GRU non évalué sur R (D-49)",
               "décision de Saliou", "oui", "dire si D-49 suffit pour « même protocole »"),
    "VAL-01": ("docs/protocoles/partitions.csv ; tests/test_partitions.py ; verifier_sans_2025", "test 2025 exécuté une fois",
               "décision de Saliou", "oui", T),
    "VAL-05": ("docs/resultats/US16_val05_d7_contre_complet.csv (Ridge, LightGBM)", "GRU sur la série complète (rétrospectif)",
               "moyen", "non", "entraîner le GRU rétrospectif (calcul de plusieurs dizaines de minutes)"),
    "MET-05": ("docs/resultats/US17_calibration.md (S 0,804 GRU)", "couverture sur 2025", "décision de Saliou", "oui", T),
    "MET-06": ("docs/resultats/US16_agregats_production.csv (S, D)", "R, ST, T ; choix de l'estimateur",
               "décision de Saliou", "oui", "choisir l'estimateur (question ouverte depuis US16)"),
    "INC-01": ("docs/resultats/US17_calibration.md ; tests/test_calibration.py", "couverture 2025 ; ST sous-couvert",
               "décision de Saliou", "oui", T),
    "REP-02": ("requirements.lock ; image Docker reconstruite (D-18)", "installation sur machine vierge",
               "décision de Saliou", "oui", "essai sur machine vierge par Saliou"),
    "LLM-00": ("tests (D-70, D-72) ; série 3 réelle : F3", "jeu de test complet de questions de parcelle avec un vrai LLM",
               "décision de Saliou", "oui", "autoriser des appels réels"),
    "RAG-01": ("docs/resultats/US23_ingestion.md ; docs/rag/registre_sources.csv", "date de publication de S05, S08, S09, S10",
               "petit", "oui", "relever la date dans les 4 PDF SI elle y figure ; sinon Saliou décide"),
    "RAG-06": ("docs/resultats/relecture_eval-v1_bilan.md (13 / 2 / 5)", "fidélité EVA-01 (lecture de « exacte »)",
               "décision de Saliou", "oui", "dire si « exacte » vaut « fidèle aux sources »"),
    "AGT-01": ("tests/test_agent.py::test_bon_outil_et_bons_parametres (faux LLM)", "EVA-04 sur 5 questions de parcelle réelles",
               "décision de Saliou", "oui", "autoriser des appels réels"),
    "AGT-04": ("docs/rag/conception.md (boucle à la main justifiée)", "justification reprise dans L1/L8", "petit", "non",
               "copier le paragraphe dans le README (L8)"),
    "GF-02": ("tests/test_chaine.py (D-71, D-73)", "noms propres non détectables (limite)", "décision de Saliou", "oui",
              "accepter la limite écrite"),
    "GF-03": ("tests/test_agent.py::test_injection_document_et_question_pieges (faux LLM)", "mesure avec un vrai LLM",
              "décision de Saliou", "oui", "autoriser des appels réels"),
    "GF-04": ("prompts dans le code, identifiables par commit (critère littéral tenu)", "dossier prompts/ séparé",
              "décision de Saliou", "oui", "dire si le critère littéral suffit"),
    "GF-05": ("journal local des prompts envoyés (JSON, sans clé)", "une entrée par échange avec réponse, sources et outils",
              "moyen", "non", "nouvelle écriture de journal ; après le gel"),
    "COR-01": ("docs/rag/registre_sources.csv (12 lignes, 11 documents admis)", "au moins 30 documents publics réels",
               "grand", "oui", "trouver, vérifier et indexer environ 19 documents"),
    "COR-02": ("docs/rag/registre_sources.csv", "URL de S01, S02 manquant, éditeur de S05", "décision de Saliou", "oui",
               "documents fournis par Saliou"),
    "COR-03": ("docs/rag/questions_reference.csv ; tests/test_questions_reference.py", "format JSON ; 5 « hors corpus » ; D-33",
               "décision de Saliou", "oui", "export JSON facile, mais la composition des 5 hors corpus est à trancher"),
    "ROL-01": ("tests/test_api.py (test_roles_x_endpoints, test_tableau_de_bord_codes, test_perimetre) ; tests/test_agent.py",
               "un test rôle × chaque point d'accès (7 points ; /performance seulement sans jeton)", "petit", "non",
               "un test paramétré 5 rôles × 7 points d'accès"),
    "ROL-02": ("idem ROL-01", "idem ROL-01", "petit", "non", "même test que ROL-01"),
    "ROL-03": ("tests/test_api.py::test_producteur_limite_a_ses_parcelles ; tests/test_agent.py", "idem ROL-01", "petit", "non",
               "même test que ROL-01"),
    "ROL-04": ("idem ROL-01", "idem ROL-01", "petit", "non", "même test que ROL-01"),
    "ROL-05": ("idem ROL-01 (administrateur absent des tests de l'agent)", "idem ROL-01 + agent pour l'administrateur", "petit",
               "non", "même test que ROL-01 + un cas d'agent"),
    "STK-02": ("pandas, Pandera dans le code ; GeoPandas figé", "GeoPandas absent du code (D-17)", "décision de Saliou", "oui",
               "trancher D-17"),
    "STK-03": ("PostgreSQL 15.8 + PostGIS démarrés par compose", "schéma et chargement (US09)", "grand", "non",
               "US09 entière ; nouvelle fonctionnalité après le gel"),
    "STK-04": ("scikit-learn, LightGBM, PyTorch, SHAP dans le code ; calibration écrite à la main", "MAPIE absent du code",
               "décision de Saliou", "oui", "dire si « MAPIE ou implémentation » (INC-01) vaut aussi ici"),
    "STK-05": ("runs MLflow US13 à US21", "registre de modèles", "moyen", "non", "voir ENF-10"),
    "ARC-01": ("D-88 ; interface sans modèle ; agent par l'API", "revue d'architecture écrite", "petit", "non",
               "une page + un test : seul src/agroprevision/api charge un paquet"),
    "SCR-12": ("git log (commits quotidiens depuis le 25/10)", "commits réguliers sur 3 semaines", "décision de Saliou", "oui",
               "le calendrier réel (rendu le 10/11) ne compte pas 3 semaines"),
    "L2": ("data/clean/*.csv ; data/clean/rapport_qualite.html", "comparaison des méthodes NDVI (comme EF-04)", "moyen", "non",
           "voir EF-04"),
    "TST-04": ("tests/test_partitions.py (S et ST sans fuite)", "règle littérale sous T (D-03)", "décision de Saliou", "oui",
               "accepter la limite écrite de D-03"),
    "DEC-D01": ("tests/test_fuite.py ; US16_comparaison.md", "étiquette « RÉTROSPECTIF » dans US16_val05_d7_contre_complet.csv",
                "petit", "non", "ajouter une colonne d'étiquette par script, sans ré-entraîner"),
    "DEC-D03": ("manifeste a01ff80a…2058 ; 12 tests", "vérification de l'empreinte à l'évaluation finale", "décision de Saliou",
                "oui", T),
}


def main() -> None:
    lignes = list(csv.reader(MATRICE.open(encoding="utf-8-sig"), delimiter=";"))
    entete, corps = lignes[0], lignes[1:]
    i = {c: entete.index(c) for c in ("id", "intitule", "priorite", "critere_acceptation", "statut")}
    partielles = [x for x in corps if x[i["priorite"]] == "P1" and x[i["statut"]] == "partiellement conforme"]
    ids = [x[i["id"]] for x in partielles]
    assert sorted(ids) == sorted(TRI), (set(ids) ^ set(TRI))
    sortie = []
    for x in partielles:
        prouve, manque, effort, jugement, action = TRI[x[i["id"]]]
        sortie.append({"id": x[i["id"]], "intitule": x[i["intitule"]], "critere": x[i["critere_acceptation"]],
                       "deja_prouve": prouve, "manque": manque, "effort": effort, "jugement_saliou": jugement,
                       "action": action})
    sortie.sort(key=lambda r: (ORDRE[r["effort"]], r["jugement_saliou"], r["id"]))
    res = RACINE / "docs" / "resultats"
    with (res / "tri_partielles_P1.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(sortie[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(sortie)
    conformes = sum(1 for x in corps if x[i["priorite"]] == "P1" and x[i["statut"]] == "conforme")
    total = sum(1 for x in corps if x[i["priorite"]] == "P1")
    petits = [r for r in sortie if r["effort"] == "petit"]
    petits_sans = [r for r in petits if r["jugement_saliou"] == "non"]
    compte = {e: sum(r["effort"] == e for r in sortie) for e in ORDRE}
    md = ["# Tri des exigences P1 « partiellement conformes » (consigne 29)", "",
          "> Généré par `scripts/tri_partielles_p1.py` à partir de `docs/matrice_conformite.csv` (lu, **non modifié**).",
          "> Rien n'est mis « conforme » ici :",
          "> chaque ligne dit ce que les fichiers prouvent déjà, ce qui manque, et l'effort estimé pour la rendre conforme.",
          "> Effort : **petit** = une preuve, un test ou un paragraphe, moins d'une heure ; **moyen** ; **grand** ;",
          "> **décision de Saliou** = rien à faire tant que Saliou n'a pas tranché (ordre de T, lecture d'un critère, appels",
          "> réels, documents à fournir). La colonne « jugement » signale une action qui, même petite, attend son avis.", "",
          "## Comptes (calculés par le script)", "",
          f"- P1 dans la matrice : **{total}** ; conformes aujourd'hui : **{conformes}** ; partielles : **{len(sortie)}**.",
          "- Par effort : " + " ; ".join(f"{e} {n}" for e, n in compte.items()) + ".",
          f"- Si toutes les actions « petit » aboutissent : **{conformes + len(petits)}** P1 conformes sur {total} "
          f"(dont {len(petits) - len(petits_sans)} qui attendent aussi un jugement de Saliou ; "
          f"sans elles : **{conformes + len(petits_sans)}**).",
          "- Aucune conclusion n'est tirée ici sur le seuil de 70 % : la lecture de « couvertes » attend l'enseignant.", "",
          "## Tableau (trié par effort, puis jugement, puis identifiant)", "",
          "| Id | Critère chiffré | Déjà prouvé (fichier) | Manque | Effort | Jugement de Saliou | Action proposée |",
          "|---|---|---|---|---|---|---|"]
    for r in sortie:
        cellules = [r["id"], r["critere"], r["deja_prouve"], r["manque"], f"**{r['effort']}**", r["jugement_saliou"], r["action"]]
        md.append("| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cellules) + " |")
    (res / "tri_partielles_P1.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))
    print(f"P1 {total} ; conformes {conformes} ; partielles {len(sortie)} ; {compte} ; "
          f"avec les « petit » : {conformes + len(petits)} ; petits sans jugement : {conformes + len(petits_sans)}")


if __name__ == "__main__":
    main()
