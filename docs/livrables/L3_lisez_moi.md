# L3 — notebook reproductible : lisez-moi

Notebook : `notebooks/agroprevision_L3.ipynb` (commité **sans sorties**, pour un diff lisible). Copie exécutée : `docs/livrables/agroprevision_L3.html`.

## Rejouer (dans l'image Docker du projet, sans réseau)

Depuis la racine du dépôt :

```bash
docker compose --profile dev run --rm --no-deps dev jupyter nbconvert --to html --execute notebooks/agroprevision_L3.ipynb --output-dir /tmp
```

Pour garantir l'absence de réseau :

```bash
docker run --rm --network none -v "$PWD:/app" -w /app agroprevision-dev:py312 jupyter nbconvert --to html --execute notebooks/agroprevision_L3.ipynb --output-dir /tmp
```

Mesure du 05/11/2026, dans Docker, sur le poste de développement :
- le notebook calcule pendant **6 à 8 s** (cellule de bilan : 7,6 s pour la copie HTML) ;
- l'exécution complète par `nbconvert`, démarrage du noyau compris, prend **22 à 31 s** (31 s pour la copie HTML, avec `--network none`) ;
- le plafond fixé par la consigne est de 10 minutes.

Le contrôle Docker du projet l'exécute aussi : `tests/test_notebook_L3.py`.

## Ce qu'il fait

1. Il compte les données propres **sans jamais charger la colonne cible** `rendement_t_ha`, 2025 compris : 1 500 observations, 500 parcelles, 12 départements, 4 régions, 18 000 lignes NDVI.
2. Il relit le manifeste préenregistré et vérifie son empreinte (`a01ff80a…2058`) ainsi que les effectifs des protocoles. T n'est que **compté** : il n'a aucune prédiction ici.
3. Il relit les **prédictions hors pli** écrites par les scripts : `US16_predictions_hors_pli.csv`, `US17_predictions_calibrees.csv`, `US19_predictions_hors_pli.csv` et `US18_contributions.csv`. Il refuse tout fichier contenant une observation de 2025.
4. Il **recalcule** les métriques avec les fonctions du projet (`metriques`, `rmse`) et les **compare** aux tableaux de `docs/resultats/`. Une cellule de contrôle par tableau affiche l'écart maximal et arrête l'exécution s'il dépasse la tolérance :
   - US14 et US15 : RMSE moyen des plis ;
   - US16 : RMSE, MAE, R², RMSE relatif, couverture et largeur brutes, pinball q50, gain ponctuel sur la référence ;
   - US17 : couverture brute et calibrée par pli, largeur, RMSE, et règle de choix (rangs 1,33 contre 1,67 → GRU) ;
   - US19 : RMSE, couverture calibrée et Δ de l'ablation ;
   - US18 : parts SHAP de LightGBM (TreeSHAP) et du GRU (permutations) ;
   - lignes servies par l'API `/performance` (page « Performance ») ;
   - verdicts relus de eval-v1 : 13 exactes, 2 partielles, 5 non.

## Tolérances (écrites dans le notebook, pas ajustées après coup)

- **Tableaux** arrondis à 4 décimales : 5e-5.
- **Prédictions relues**, elles aussi arrondies à 4 décimales alors que les scripts ont calculé sur des valeurs exactes : 1e-4.
- **R² et RMSE relatif** : une borne par ligne, qui propage l'arrondi des prédictions. Pour R², par exemple : (2 Σ|e| δ + n δ²) / SST + 5e-5.
- **Gain en %** : 0,005 point (arrondi du fichier), plus la propagation de l'arrondi sur le rapport des RMSE.

Écart maximal observé : par exemple 6,0e-4 sur R² pour la référence par culture, D, Niébé (39 observations), sous sa borne de 9,2e-4. Le tableau final du notebook donne les 22 écarts maximaux.

## Ce qu'il prouve

- Les chiffres des tableaux US14 à US19 (sauf les exceptions ci-dessous) **retombent exactement**, à l'arrondi près, sur les prédictions hors pli versionnées, avec le code du dépôt.
- La règle de choix préenregistrée désigne bien le GRU à partir de ces prédictions.
- Ni le notebook ni les fichiers qu'il relit ne contiennent d'étiquette de 2025. Ce point est vérifié par un test.

## Ce qu'il ne prouve pas

- **Il ne ré-entraîne pas les modèles** : il ne prouve pas que les scripts redonnent les mêmes prédictions. Ce point s'appuie sur les graines fixes et sur les contrôles déjà faits (US16 retrouve US14 ; US19 retrouve US17 ; `docs/resultats/controle_performance_mlflow.md`). Pour ré-entraîner : commandes listées en tête du notebook (plusieurs heures).
- **Non recalculés**, faute de prédictions sauvegardées :
  - la référence globale et les configurations `ndvi_seul` et `climat_pratiques` d'US13 et US14 ;
  - le contrôle par permutations sur LightGBM (US18) ;
  - les intervalles bootstrap des gains et de l'ablation : ils sont relus, pas recalculés.
- **L'assistant** : les réponses viennent d'un LLM par API, non rejouable sans réseau ni clé. Le notebook recompte seulement les verdicts de la relecture de Saliou.
- **Rien sur T (2025)** : l'évaluation finale unique n'est pas faite.
