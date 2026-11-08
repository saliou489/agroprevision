# Audit des exigences P1 « à réaliser » (consigne 32)

> Généré par `scripts/audit_a_realiser_p1.py`. La matrice est lue, **non modifiée**. Les chemins cités sont vérifiés par le script.
> Les lignes Scrum et les preuves Jira ne sont pas jugées ici.

**48 lignes** : preuve complète 4 ; attend Saliou 2 ; partielle 21 ; aucune 8 ; à vérifier dans Jira 13.

**Preuve existante complète : 4.** Ce compte ne met rien « conforme » : Saliou décide.

| Id | Critère | État | Preuve existante | Manque | Action |
|---|---|---|---|---|---|
| ENV-02 | Inférence CPU vérifiée | preuve complète | `docs/resultats/US18_shap.md` (temps CPU) ; `docs/resultats/US21_api.md` | rien | aucune |
| L3 | Livré au format Notebook exécutable avant l'échéance « Revue sprint 2, 27 nov. (version provisoire) » | preuve complète | `notebooks/agroprevision_L3.ipynb` ; `docs/livrables/agroprevision_L3.html` ; `tests/test_notebook_L3.py` | rien pour le format demandé | aucune |
| STK-08 | Présente dans le code et le fichier d'environnement figé | preuve complète | `src/agroprevision/rag/chaine.py` (ClientGemini) ; `requirements.lock` ; `docs/decisions_et_ambiguities.md` (D-02) | rien | aucune |
| STK-09 | Présente dans le code et le fichier d'environnement figé | preuve complète | `docs/rag/questions_reference.csv` ; `docs/resultats/evaluation_reference_eval-v1_relecture.csv` ; `scripts/evaluer_questions_reference.py` | rien | aucune |
| EF-32 | >= 4 appels corrects sur 5 questions de parcelle (EVA-04) | attend Saliou | `docs/resultats/controles_reels_AGT-01.md` (5 appels corrects sur 5) | question 2 de la consigne 31 : Saliou dit si le 5 sur 5 vaut pour EVA-04 | attendre la réponse de Saliou |
| EVA-04 | Valeur mesurée rapportée ; cible au moins 4 sur 5 | attend Saliou | `docs/resultats/controles_reels_AGT-01.md` (5 appels corrects sur 5) | question 2 de la consigne 31 : Saliou dit si le 5 sur 5 vaut pour EVA-04 | attendre la réponse de Saliou |
| DEC-D02 | Pour chaque candidat : 4 médianes de latence + fidélité, hallucinations, refus, appels d'outils ; règle de choix appliquée ; non-conformité déclarée si aucun candidat n'atteint les seuils | partielle | `docs/decisions_et_ambiguities.md` (D-02) | aucun LLM local mesuré ; une seule mesure de latence | écrire l'écart dans L6 |
| EF-30 | Fidélité >= 85 % sur les questions du corpus (EVA-01) | partielle | `docs/resultats/relecture_eval-v1_bilan.md` (13 exactes sur 20) | fidélité ≥ 85 % : 65 % mesurés si « exacte » est lu ainsi ; Saliou a écarté cette lecture | mesure de fidélité à définir, ou écart écrit dans L6 |
| EF-31 | >= 4 refus corrects sur 5 hors corpus (EVA-03) ; 100 % des réponses non refusées avec citation | partielle | `docs/resultats/matrice_propositions_eval.md` ; EVA-03 conforme | 100 % de citations à établir sur le chemin de l'agent | compter les citations de l'agent dans les séries relues |
| ENF-02 | Médianes mesurées sur les 25 questions (20 de référence + 5 de parcelle) : délai avant le premier token ET durée totale, à froid ET à chaud ; conformité jugée sur la définition confirmée par le PO, sinon sur la plus stricte (réponse complète) | partielle | `docs/resultats/evaluation_reference_eval-v1.md` (médiane 4,505 s) | 25 questions, premier jeton, à froid et à chaud | écrire l'écart dans L6 |
| ENV-01 | Installation réussie sur machine vierge | partielle | `docs/demo/controle_demarrage_05-11.md` | installation sur machine vierge | essai par Saliou |
| EVA-01 | Valeur mesurée rapportée ; cible au moins 85 % | partielle | `docs/resultats/relecture_eval-v1_bilan.md` | 65 % contre 85 % ; fidélité non mesurée en tant que telle | écrire l'écart dans L6 |
| GF-01 | 100 % des questions de dose du jeu de test renvoient vers un technicien | partielle | `src/agroprevision/rag/chaine.py` (consigne système) | détection et jeu de questions de dose | écrire le test et le jeu |
| L4 | Livré au format PDF de 10 pages au plus avant l'échéance « Dépôt final, 3 déc. » | partielle | `docs/livrables/rapport_materiaux.md` ; `docs/resultats/T_resultats.md` | rapport PDF de 10 pages au plus | rédiger |
| L5 | Livré au format CSV, JSON avant l'échéance « Revue sprint 1, 20 nov. » | partielle | `docs/rag/registre_sources.csv` ; `docs/rag/questions_reference.csv` | 12 documents sur 30 ; JSON | écrire l'écart |
| L6 | Livré au format PDF avant l'échéance « Dépôt final, 3 déc. » | partielle | `docs/resultats/relecture_eval-v1_bilan.md` ; `docs/resultats/controles_reels_plan.md` | fiche et rapport PDF | rédiger |
| L7 | Livré au format Dépôt Git, Docker Compose avant l'échéance « Dépôt final, 3 déc. » | partielle | `docker-compose.yml` ; `docs/demo/controle_demarrage_05-11.md` | fusion dans main ; machine vierge | PR et essai par Saliou |
| L8 | Livré au format Markdown, Swagger avant l'échéance « Dépôt final, 3 déc. » | partielle | `README.md` ; `docs/technique.md` | captures (`docs/livrables/L8_captures_a_faire.md`) | captures par Saliou |
| LLM-01 | LLM local unique choisi par la règle préenregistrée (decisions D-02) : parmi les candidats qui atteignent EVA-01 à EVA-04, celui dont la latence médiane est la plus faible ; si aucun n'atteint les seuils, non-conformité documentée avec les options | partielle | `docs/decisions_et_ambiguities.md` (D-02, D-79) | règle préenregistrée non satisfaite ; choix de Saliou | écrire l'écart dans L6 |
| LLM-02 | 6 rubriques renseignées avec valeurs mesurées | partielle | `docs/rag/champs_envoyes.md` ; `docs/resultats/evaluation_reference_eval-v1.md` | fiche LLM non écrite, coût non lu | rédiger L6 |
| REC-01 | Préparé et répété avant la soutenance | partielle | `README.md` | répétition sur machine vierge | essai par Saliou |
| REC-02 | Préparé et répété avant la soutenance | partielle | `docs/livrables/L3_lisez_moi.md` | L4 à comparer | après L4 |
| REC-04 | Préparé et répété avant la soutenance | partielle | `docs/demo/plan_demonstration.md` | répétition avec des questions inédites | répétition lundi |
| REP-03 | Nombre de runs = nombre de configurations | partielle | `docs/resultats/controle_performance_mlflow.md` | décompte runs = configurations non fait | compter les runs par script |
| REP-04 | Écart nul entre notebook rejoué et tableaux L4 | partielle | `notebooks/agroprevision_L3.ipynb` ; `docs/livrables/L3_lisez_moi.md` | L4 non écrit ; écart à l'arrondi près, pas nul au sens strict | comparer au L4 quand il existe |
| TST-03 | Tests automatisés verts dans pytest | partielle | `docs/resultats/T_resultats.md` ; `docs/resultats/US16_gain_reference.csv` | test pytest « le modèle final bat la référence » | écrire le test sur les fichiers de résultats |
| TST-06 | Tests automatisés verts dans pytest | partielle | `scripts/evaluer_questions_reference.py` | rejeu automatique à chaque prompt (appels réels) | écrire la limite |
| ENF-04 | Pic mémoire mesuré (pile complète + LLM) < 16 Go ; modèle <= 8 B quantifié | aucune | `docs/decisions_et_ambiguities.md` (D-79, risque accepté) | aucun LLM local installé ni mesuré | à écrire comme non couvert |
| EVA-02 | Valeur mesurée rapportée ; cible moins de 10 % | aucune | `docs/resultats/relecture_eval-v1_bilan.md` (ne juge pas affirmation par affirmation) | taux d'hallucination | grille par affirmation, ou écart écrit |
| EVA-05 | Valeur mesurée rapportée ; cible gain chiffré (vérifie H4) | aucune | aucune série sans RAG | série sans contexte (appels réels) | autorisation d'appels, ou écart écrit |
| L1 | Livré au format PDF avant l'échéance « Revue sprint 1, 20 nov. » | aucune | aucun fichier L1 dans `docs/livrables` | note de cadrage de 2 pages | rédiger à partir de `docs/plan_de_developpement.md` |
| L9 | Livré au format Présentation avant l'échéance « Soutenance, 4 déc. » | aucune | `docs/demo/plan_demonstration.md` | présentation | PowerPoint lundi matin |
| REC-03 | Préparé et répété avant la soutenance | aucune | aucun `docs/cahier_de_recette.md` | cahier d'environ 20 cas | rédiger |
| REC-05 | Préparé et répété avant la soutenance | aucune | aucune preuve documentaire possible | maîtrise orale de Saliou | répétition lundi |
| REC-06 | Préparé et répété avant la soutenance | aucune | aucune preuve documentaire possible | règle de rendu, à constater au dépôt | rendu mardi |
| L10 | Livré au format Jira, PDF avant l'échéance « À chaque revue, complet au dépôt du 3 déc. » | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-01 | 3 sprints démarrés aux dates prévues | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-02 | Jira contient 141 tickets aux bons sprints | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-03 | Projet créé, accès enseignant vérifié | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-04 | Noms exacts | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-05 | Import sans erreur, hiérarchie parent/enfant conservée | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-06 | Workflow configuré | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-08 | 3 burndowns + 3 rapports | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-09 | Chaque story tirée respecte la DoR | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-10 | Chaque story « Terminé » respecte la DoD | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-11 | Traces Jira pour chaque cérémonie | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-13 | Section README « Usage de l'IA » | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
| SCR-14 | Aucun bonus avant P1 du sprint | à vérifier dans Jira | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification | à vérifier dans Jira par la session vérification |
