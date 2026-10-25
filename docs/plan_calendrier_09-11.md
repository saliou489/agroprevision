# Calendrier réel — rendu et présentation le 09/11/2026

> Proposition du 25/10/2026, **à valider par Saliou**. Elle remplace les dates du CdC (sprints du 16/11 au 04/12) pour l'organisation du travail.
> Hypothèses : 3 à 4 h par jour, 5 à 6 h les 07 et 08/11 (révisé le 25/10) ; **gel du code le 06/11/2026** ; rapport les 07 et 08/11 ; PowerPoint le 08/11 ; rendu et présentation le **09/11/2026**.
> Périmètre : toutes les P1 d'abord ; les P2/P3 seulement si tout fonctionne. Le GRU (US15) ne doit bloquer aucune autre tâche.
> Décisions de Saliou du 25/10/2026 : LLM **local** avec Ollama (D-02) ; **pas de Colab** (le GRU compact s'entraîne sur CPU) ; une seule session de code jusqu'au 30/10, puis une 2e session pour le flux B ; travail de Saliou : 3 à 4 h par jour, 5 à 6 h les 07 et 08/11.
> Tableau révisé le 25/10 (consigne 02), **proposition à valider par Saliou**.

| Date | Flux A (modèles, session 1) | Flux B (application et IA, session 2 à partir du 30/10) | Saliou (manuel) |
|---|---|---|---|
| dim. 25/10 | consigne 01 faite | — | créer PUBLICATION_AUTORISEE |
| lun. 26/10 | B0, B1, B2 | — | valider la consigne 02 ; importer le backlog dans Jira (20 min) |
| mar. 27/10 | B3, B4, B5 | — | — |
| mer. 28/10 | US13 référence naïve + Ridge, MLflow | — | — |
| jeu. 29/10 | US14 LightGBM quantiles, réglage via `ensembles_de_reglage` ; critère préenregistré pour `decade_max_d7` : « retirée des modèles si, sur les plis S, son importance SHAP moyenne est inférieure à 2 % du total ET que sa suppression ne dégrade pas le RMSE sur S de plus de 1 % ; sinon conservée. La décision n'utilise jamais 2025. » | — | — |
| ven. 30/10 | US16 tableau T, D, S, R, ST (sans GRU pour l'instant) | US20 corpus RAG + 20 questions de référence ; banc Ollama (`scripts/bench_llm.py`, D-02) | — |
| sam. 31/10 | US17 calibration conforme | banc Ollama (mesures à froid et à chaud, fiche LLM) | — |
| dim. 01/11 | US18 SHAP ; US19 ablation, avec sensibilité avec / sans pratiques (D-43, question restante pour l'enseignant) | US23 index vectoriel | note de cadrage L1 (2 pages), relue avec Claude |
| lun. 02/11 | US15 GRU sur CPU ; mise à jour du tableau US16 | US24 RAG avec citations et refus | — |
| mar. 03/11 | US09 PostgreSQL ; US21 API FastAPI + JWT | US25 agent à 2 outils (appelle l'API) | — |
| mer. 04/11 | US22 tableau de bord Streamlit | US26 interface assistant ; US28 garde-fous | — |
| jeu. 05/11 | intégration, correction des défauts | US27 évaluation du LLM (20 questions) | — |
| ven. 06/11 | **gel du code** : `docker compose up`, couverture ≥ 50 %, matrice de conformité | idem | — |
| sam. 07/11 | rapport scientifique L4 | fiche LLM L6 | 5-6 h |
| dim. 08/11 | fin du rapport, PowerPoint L9, répétition | — | 5-6 h |
| lun. 09/11 | rendu et présentation | | |

Si une ligne du flux A glisse, le GRU (US15) et l'ablation (US19) sont les premières à sacrifier ; les P1 passent avant les P2/P3.
