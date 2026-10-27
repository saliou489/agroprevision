# US13 — Références naïves et Ridge (prévision à la décade 7)

> Résultats du 26/10/2026, produits par `python scripts/run_reference_ridge.py` dans Docker (Python 3.12), au commit `d45a46d`, avec le manifeste préenregistré `a01ff80a…2058`. Sources : [US13_metriques.csv](US13_metriques.csv) et [US13_rmse_par_culture.csv](US13_rmse_par_culture.csv). MLflow : expérience `agroprevision`, 20 runs dans `mlruns/` (non versionné).
> **2025 (protocole T) n'a pas été utilisé** : ni pour régler, ni pour choisir, ni pour regarder un score.

**Données.**
- Jeu `data/features/jeu_d7.csv` : variables connues à d7, sans `ndvi_max_d7` (décision US11) et sans climat de saison.
- 32 lignes sans rendement exploitable, exclues partout (8 en 2022, 8 en 2023, 6 en 2024, 10 en 2025).
- Taille des tests : S et R = 1 101 observations (2022-2024, 6 plis) ; ST = 361 (2024, départements tenus à l'écart) ; D = 378 (2023).

**Réglage d'`alpha`** (D-44) : validation croisée interne sur les plis renvoyés par `ensembles_de_reglage`, **restreints à l'apprentissage du pli évalué**. Le test évalué n'est jamais vu, et 2023 est exclue pour D. La grille va de 0,01 à 100 en 9 pas logarithmiques : avec des variables standardisées, l'alpha utile est proche de 1, et quatre ordres de grandeur couvrent tous les niveaux de régularisation raisonnables. Les RMSE sont des moyennes sur les plis, ± écart-type ; D n'a qu'un découpage.

| Protocole | Modèle | Configuration | RMSE (t/ha) | MAE | R² | alpha retenu | préd. < 0 |
|---|---|---|---|---|---|---|---|
| S | reference_globale | aucune | 0.550 ± 0.060 | 0.384 | -0.008 | — | 0 |
| S | reference_culture | aucune | 0.366 ± 0.022 | 0.258 | 0.534 | — | 0 |
| S | ridge | ndvi_seul | 0.272 ± 0.026 | 0.186 | 0.748 | 0.1, 0.316 | 0 |
| S | ridge | climat_pratiques | 0.336 ± 0.020 | 0.238 | 0.612 | 1 | 0 |
| S | ridge | tout | 0.248 ± 0.027 | 0.177 | 0.791 | 0.316 | 0 |
| R | reference_globale | aucune | 0.552 ± 0.033 | 0.384 | -0.004 | — | 0 |
| R | reference_culture | aucune | 0.364 ± 0.021 | 0.258 | 0.560 | — | 0 |
| R | ridge | ndvi_seul | 0.269 ± 0.026 | 0.185 | 0.758 | 0.01, 0.032 | 0 |
| R | ridge | climat_pratiques | 0.336 ± 0.014 | 0.237 | 0.626 | 0.316, 1 | 0 |
| R | ridge | tout | 0.248 ± 0.025 | 0.178 | 0.796 | 0.032, 0.1, 0.316 | 0 |
| ST | reference_globale | aucune | 0.666 ± 0.144 | 0.429 | -0.123 | — | 0 |
| ST | reference_culture | aucune | 0.453 ± 0.052 | 0.317 | 0.436 | — | 0 |
| ST | ridge | ndvi_seul | 0.342 ± 0.056 | 0.229 | 0.692 | 0.1, 0.316 | 0 |
| ST | ridge | climat_pratiques | 0.425 ± 0.048 | 0.306 | 0.504 | 1, 3.162 | 0 |
| ST | ridge | tout | 0.318 ± 0.058 | 0.214 | 0.736 | 1, 3.162 | 0 |
| D | reference_globale | aucune | 0.495 | 0.414 | -0.320 | — | 0 |
| D | reference_culture | aucune | 0.382 | 0.292 | 0.212 | — | 0 |
| D | ridge | ndvi_seul | 0.235 | 0.177 | 0.703 | 0.1 | 3 |
| D | ridge | climat_pratiques | 0.362 | 0.268 | 0.292 | 0.316 | 0 |
| D | ridge | tout | 0.257 | 0.195 | 0.644 | 0.1 | 0 |

**RMSE par culture (t/ha)**, sur l'ensemble des prédictions hors pli :

| Protocole | Modèle | Arachide | Maïs | Mil | Niébé | Sorgho |
|---|---|---|---|---|---|---|
| S | reference_culture | 0.316 | 0.696 | 0.261 | 0.172 | 0.296 |
| S | ridge tout | 0.200 | 0.484 | 0.179 | 0.154 | 0.200 |
| S | ridge climat_pratiques | 0.290 | 0.635 | 0.230 | **0.187** | 0.280 |
| ST | reference_culture | 0.380 | 0.885 | 0.308 | 0.211 | 0.332 |
| ST | ridge tout | 0.245 | 0.675 | 0.182 | 0.142 | 0.228 |
| D | reference_culture | 0.317 | 0.737 | 0.300 | 0.176 | 0.289 |
| D | ridge ndvi_seul | 0.188 | 0.446 | 0.187 | **0.184** | 0.161 |
| D | ridge tout | 0.191 | 0.496 | 0.207 | **0.197** | 0.206 |

**Interprétation** (descriptive : aucune conclusion sur 2025, qui reste scellé) :
1. Sur tous les protocoles, Ridge « tout » et « ndvi_seul » battent nettement la référence par culture. Sur S : RMSE 0,248 contre 0,366, soit −32 %, et R² 0,79 contre 0,53. La configuration « climat_pratiques », sans NDVI, ne fait que légèrement mieux que la référence (0,336). Le NDVI à d7 porte l'essentiel du signal, ce qui va dans le sens de H1 ; l'ablation formelle viendra en US19.
2. S et R donnent des scores pratiquement identiques (0,248 contre 0,248 en « tout » ; 0,272 contre 0,269 en « ndvi_seul »). Pour ce modèle linéaire, la validation aléatoire n'est **pas** nettement plus optimiste : rien n'indique de fuite spatiale ici. Ce constat devra être revérifié avec LightGBM (US14), plus capable de mémoriser les zones.
3. ST, où l'année et la zone ne sont jamais vues, est le protocole le plus difficile : 0,318 ± 0,058 en « tout ». L'écart entre plis y est deux fois plus grand qu'en S. La généralisation dans le temps et l'espace coûte environ 0,07 t/ha de RMSE.
4. Sur l'année sèche 2023 (D), « ndvi_seul » (0,235) fait **mieux** que « tout » (0,257). Les variables de parcelle et de pratiques, apprises en années normales, ne se transposent pas bien à une année sèche. Ce résultat porte sur un seul découpage : il est à confirmer, pas à généraliser. Ridge « ndvi_seul » donne aussi 3 prédictions négatives sur D, non corrigées ici, car TST-02 s'appliquera au modèle final.
5. Le Niébé, culture aux rendements les plus faibles et les plus homogènes, n'est pas toujours mieux prévu que par sa moyenne. En S, « climat_pratiques » fait 0,187 contre 0,172 pour la référence ; en D, « ndvi_seul » fait 0,184 et « tout » 0,197, contre 0,176. Ridge ne bat donc pas la référence par culture pour toutes les cultures.

## Correctif du 27/10 (consigne 09) — référence département × culture (MOD-01)

La référence évaluée plus haut était la moyenne **par culture**. Le CdC (§7.1) demande la « moyenne historique par département × culture ». Elle est désormais implémentée (`ReferenceDepartementCulture`, `src/agroprevision/models/references.py`) : moyenne d'apprentissage du couple, repli sur la moyenne de la culture si le couple est absent de l'apprentissage, puis sur la moyenne globale. Le repli est compté. Script : `scripts/run_reference_departement_culture.py` ; détail par pli : `docs/resultats/US13_reference_departement_culture.csv`.

| Protocole | Réf. culture (RMSE) | Réf. département × culture (RMSE) | Lignes de test en repli |
|---|---|---|---|
| R | 0,3638 | 0,3625 | 0 / 1 101 (0 %) |
| D | 0,3824 | 0,4068 | 0 / 378 (0 %) |
| S | 0,3659 | 0,3659 | 1 101 / 1 101 (100 %) |
| ST | 0,4527 | 0,4527 | 361 / 361 (100 %) |

- **S et ST : ce score n'est pas informatif.** Le département testé est absent de l'apprentissage par construction (GroupKFold par département) : le repli est total et la référence département × culture y est **identique** à la référence par culture.
- R : gain minime du couple sur la culture seule (0,3625 contre 0,3638).
- D (2023, année sèche) : la moyenne du couple, apprise sur 2022 et 2024, est **moins bonne** que la moyenne de la culture (0,407 contre 0,382). Un historique local d'années normales transpose mal à une année sèche.
