# US21 — Essai à blanc de la chaîne de prévision (2022-2023 → 2024) : **ce n'est pas une évaluation**

> Produit le 28/10/2026 par `python scripts/essai_a_blanc.py artefacts/gru-tout-jusqua2024-8334c7d` (Docker, commit `8334c7d`, arbre propre).
> - Le paquet a été entraîné par `python scripts/entrainer_final.py --jusqu-a-annee 2024` : 740 lignes de 2022-2023, hyperparamètres choisis par réglage interne (8 neurones cachés, 2 couches, taux 0,01), Q = 0,0277 sur 740 lignes.
> - **2025 n'est ni lue ni regardée** : les lignes de 2025 sont écartées dès la lecture, et le script ne lit que 2024.
>
> Sorties brutes : `US21_essai_a_blanc.json` et `US21_essai_a_blanc_cooperatives.csv`. Métadonnées du paquet : `docs/modeles/gru-tout-jusqua2024-8334c7d.json`.

## Objet

Vérifier que la chaîne complète fonctionne de bout en bout, des fichiers nettoyés jusqu'aux sorties : entrée validée par schéma, troncature à d7, variables, modèle, calibration, explication regroupée et agrégat par coopérative. Ce n'est **pas** une mesure de performance sur T.

## Invariants (sorties réelles)

| Invariant | Résultat |
|---|---|
| Parcelles de 2024 acceptées par le schéma et la règle « série exploitable » | 367 acceptées, **0 refusée** |
| q10 ≤ q50 ≤ q90 et q10 ≥ 0 (intervalle calibré) | **vrai** pour les 367 |
| Additivité de l'explication (base + contributions regroupées = q50 brut du modèle) | écart max **9,5·10⁻⁹** |
| Variables interdites dans les entrées ou les facteurs | **aucune** |
| Même q50 par la chaîne (entrée d'API) que par `jeu_d7.csv` (entraînement) | écart max **0,0**, sur 367 lignes |
| Paquet rechargé (empreinte vérifiée) → mêmes prédictions | écart max **0,0** |
| Deux entraînements indépendants (commits `3f8e5bd` et `8334c7d`) → mêmes prédictions | écart max **0,0** sur 1 123 lignes, pour les 4 paquets |

## Temps (une parcelle, 100 appels, CPU, Docker, ce poste)

| | Médiane | 90e centile |
|---|---|---|
| Prévision seule (validation, variables, modèle, calibration) | **0,051 s** | 0,065 s |
| Prévision + explication (100 permutations) | **0,117 s** | 0,150 s |

Ces temps ne concernent que la chaîne de prévision locale. **Ils ne mesurent pas l'assistant** (Gemini) : ENF-02 reste non mesurée.

## Facteur en tête des explications (367 prévisions)

« Culture et variété » 199 fois ; « Verdure à la décade 7 (NDVI de fin de période) » 105 ; « Nombre de décades nuageuses » 37 ; « Dose d'engrais » 7 ; « Verdure à la décade 4 » 6.

## Agrégat par coopérative

59 coopératives en 2024, avec deux estimateurs : la somme des médianes et l'estimateur de type moyenne, (q10 + q50 + q90) / 3 × surface sur les quantiles bruts. Chaque ligne porte la mention « la somme des médianes n'est pas la médiane de la somme » (`US21_essai_a_blanc_cooperatives.csv`).

## Chiffres indicatifs — **essai à blanc, 2022-2023 → 2024, pas une évaluation**

RMSE = 0,332 t/ha et couverture calibrée = 0,723, sur 361 lignes à rendement exploitable. **Aucune conclusion n'en est tirée.** Le modèle n'a vu que deux années, et 2024 a servi au réglage et à la calibration des modèles de développement (protocoles S et ST).

## Paquets finaux entraînés sur 2022-2024 (pour l'évaluation unique future, non lancée)

| Paquet | Hyperparamètres (réglage interne) | Q | Lignes de calibration |
|---|---|---|---|
| `gru-tout-2022-2024-8334c7d` (principal, D-52) | 16 neurones cachés, 1 couche, taux 0,01 | 0,0201 | 1 101 |
| `gru-sans_parcelle-2022-2024-8334c7d` (secondaire, D-55) | 8 neurones cachés, 1 couche, taux 0,01 | 0,0178 | 1 101 |
| `lightgbm_quantile-tout-2022-2024-8334c7d` (explication exacte, INC-02) | 8 feuilles, 40 lignes au moins par feuille, taux 0,03, 400 arbres | 0,0488 | 1 101 |
