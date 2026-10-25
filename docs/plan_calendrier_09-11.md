# Calendrier réel — rendu et présentation le 09/11/2026

> Proposition du 25/10/2026, **à valider par Saliou**. Elle remplace les dates du CdC (sprints du 16/11 au 04/12) pour l'organisation du travail.
> Hypothèses : 3 à 5 h par jour ; **gel du code le 06/11/2026** ; rapport les 07 et 08/11 ; PowerPoint le 08/11 ; rendu et présentation le **09/11/2026**.
> Périmètre : toutes les P1 d'abord ; les P2/P3 seulement si tout fonctionne. Le GRU (US15) ne doit bloquer aucune autre tâche.

| Date | Travail prévu | Stories | Sortie attendue |
|---|---|---|---|
| sam. 25/10 | Corrections de la consigne 01 | — | Rapport `docs/consignes/rapport_consigne_01.md` |
| dim. 26/10 | Variables NDVI d1-7 (série tronquée), liste blanche par date | US10, US11 | `features.py`, `config/variables_par_date.yaml` |
| lun. 27/10 | Jeux de modélisation d1-7 / complet, tests de fuite | US11 | `dataset.py`, `tests/test_fuite.py` |
| mar. 28/10 | Référence naïve + Ridge, MLflow | US13 | Runs MLflow, premières métriques |
| mer. 29/10 | LightGBM quantiles 10/50/90 | US14 | Modèles + réglage sur les plis S (sans 2023 pour D) |
| jeu. 30/10 | Tableau comparatif T, D, S, R, ST | US16 | Tableau des métriques |
| ven. 31/10 | Calibration conforme, couverture par culture | US17 | Couverture mesurée (jamais forcée) |
| sam. 01/11 | SHAP, 3 facteurs ; ablation | US18, US19 | Importances, tableau d'ablation |
| dim. 02/11 | GRU sur Colab (sans bloquer la suite) ; chargement PostgreSQL | US15, US09 | Modèle séquentiel ; tables chargées |
| lun. 03/11 | API FastAPI + JWT + rôles | US21 | Swagger, tests d'API, latence |
| mar. 04/11 | Tableau de bord Streamlit ; corpus RAG et questions | US22, US20 | 3 pages ; inventaire de 30 documents |
| mer. 05/11 | Index, RAG avec citations et refus, agent à 2 outils, interface | US23 à US26 | Assistant fonctionnel |
| jeu. 06/11 | **Gel du code** : évaluation de l'assistant, garde-fous, une commande Docker Compose, couverture ≥ 50 % | US27 à US29 | `docker compose up` complet, matrice à jour |
| ven. 07/11 | Rapport scientifique (≤ 10 pages), fiche LLM | US30 | Brouillon L4 et L6 |
| sam. 08/11 | Fin du rapport, PowerPoint, répétition de la démonstration | US30, US31 | L4, L6, L9 |
| dim. 09/11 | **Rendu et présentation** | — | Dépôt final |

Points à arbitrer par Saliou (voir le rapport de la consigne 01) : la correspondance entre ce calendrier et les trois sprints Jira imposés par le CdC (§11.4) ; et la place du corpus RAG (US20), prévu au sprint 1 par le CdC mais placé ici le 04/11.
