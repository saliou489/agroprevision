# US14 — LightGBM en quantiles (et Ridge relancé), prévision à la décade 7

> Résultats du 27/10/2026, produits par `python scripts/run_lightgbm_quantiles.py` dans Docker (Python 3.12), au commit `795716b`, avec le manifeste `a01ff80a…2058`. Sources : [US14_metriques.csv](US14_metriques.csv), [US14_rmse_par_culture.csv](US14_rmse_par_culture.csv) et [US14_critere_decade_max.json](US14_critere_decade_max.json). MLflow : 32 runs étiquetés `story = US14` dans l'expérience `agroprevision` (`mlruns/`, non versionné).
> **2025 (protocole T) n'a pas été utilisé.**

**Ce qui change par rapport à US13** (décisions de Saliou du 27/10 et D-45) :
- l'engrais manquant est imputé par la médiane **de sa culture**, apprise sur l'apprentissage du pli ;
- toutes les sorties sont bornées à 0, et les quantiles sont triés (q10 ≤ q50 ≤ q90) ;
- `decade_max_d7` est retirée des modèles (D-45 : part SHAP 0,02 %, RMSE −0,18 % sans elle).

Le jeu d7 compte donc 21 variables en « tout ».

**LightGBM** : trois modèles `objective="quantile"` (0,1 ; 0,5 ; 0,9), avec une graine fixe (42) et un calcul déterministe. Les hyperparamètres sont réglés dans chaque pli par validation croisée interne sur la pinball moyenne des 3 quantiles (D-44). Grille de 18 combinaisons : `num_leaves` {4, 8, 16} × `min_child_samples` {10, 20, 40} × (taux, arbres) {(0,1 ; 150), (0,03 ; 400)}. **Pourquoi cette grille** : avec 700 à 900 lignes d'apprentissage par pli, des arbres peu profonds et des feuilles d'au moins 10 à 40 observations limitent l'apprentissage du bruit ; les deux couples (taux, nombre d'arbres) représentent un effort comparable. Pas d'arrêt anticipé. Les paramètres retenus pour chaque pli figurent dans la colonne `parametres` du CSV.

**La couverture est BRUTE** (avant la calibration conforme d'US17), et la cible est de 80 %. La colonne « RMSE US13 » rappelle le score du même modèle en US13, avant la nouvelle imputation, le bornage et D-45.

| Protocole | Modèle | Configuration | RMSE q50 (t/ha) | MAE | R² | Pinball q10 / q50 / q90 | Couverture [q10 ; q90] | Largeur (t/ha) | RMSE US13 |
|---|---|---|---|---|---|---|---|---|---|
| S | reference_globale | aucune | 0.550 ± 0.060 | 0.384 | -0.008 | — | — | — | 0.550 |
| S | reference_culture | aucune | 0.366 ± 0.022 | 0.258 | 0.534 | — | — | — | 0.366 |
| S | ridge | ndvi_seul | 0.285 ± 0.022 | 0.194 | 0.722 | — | — | — | 0.272 |
| S | ridge | climat_pratiques | 0.336 ± 0.020 | 0.238 | 0.612 | — | — | — | 0.336 |
| S | ridge | tout | 0.259 ± 0.025 | 0.182 | 0.772 | — | — | — | 0.248 |
| S | lightgbm_quantile | ndvi_seul | 0.259 ± 0.022 | 0.173 | 0.771 | 0.035 / 0.087 / 0.049 | 74,0% ± 3,2% | 0.491 | — |
| S | lightgbm_quantile | climat_pratiques | 0.343 ± 0.022 | 0.240 | 0.598 | 0.056 / 0.120 / 0.060 | 75,9% ± 1,6% | 0.696 | — |
| S | lightgbm_quantile | tout | 0.254 ± 0.031 | 0.169 | 0.781 | 0.036 / 0.084 / 0.047 | 72,2% ± 4,7% | 0.482 | — |
| R | reference_globale | aucune | 0.552 ± 0.033 | 0.384 | -0.004 | — | — | — | 0.552 |
| R | reference_culture | aucune | 0.364 ± 0.021 | 0.258 | 0.560 | — | — | — | 0.364 |
| R | ridge | ndvi_seul | 0.283 ± 0.026 | 0.193 | 0.734 | — | — | — | 0.269 |
| R | ridge | climat_pratiques | 0.336 ± 0.014 | 0.237 | 0.625 | — | — | — | 0.336 |
| R | ridge | tout | 0.258 ± 0.025 | 0.183 | 0.779 | — | — | — | 0.248 |
| R | lightgbm_quantile | ndvi_seul | 0.255 ± 0.022 | 0.171 | 0.783 | 0.035 / 0.086 / 0.048 | 73,9% ± 3,6% | 0.496 | — |
| R | lightgbm_quantile | climat_pratiques | 0.346 ± 0.019 | 0.240 | 0.603 | 0.058 / 0.120 / 0.058 | 76,6% ± 5,2% | 0.702 | — |
| R | lightgbm_quantile | tout | 0.250 ± 0.021 | 0.166 | 0.792 | 0.036 / 0.083 / 0.046 | 70,2% ± 4,5% | 0.464 | — |
| ST | reference_globale | aucune | 0.666 ± 0.144 | 0.429 | -0.123 | — | — | — | 0.666 |
| ST | reference_culture | aucune | 0.453 ± 0.052 | 0.317 | 0.436 | — | — | — | 0.453 |
| ST | ridge | ndvi_seul | 0.362 ± 0.056 | 0.240 | 0.654 | — | — | — | 0.342 |
| ST | ridge | climat_pratiques | 0.424 ± 0.048 | 0.306 | 0.504 | — | — | — | 0.425 |
| ST | ridge | tout | 0.333 ± 0.061 | 0.222 | 0.710 | — | — | — | 0.318 |
| ST | lightgbm_quantile | ndvi_seul | 0.354 ± 0.057 | 0.233 | 0.665 | 0.047 / 0.117 / 0.079 | 63,6% ± 3,9% | 0.480 | — |
| ST | lightgbm_quantile | climat_pratiques | 0.451 ± 0.060 | 0.322 | 0.448 | 0.070 / 0.161 / 0.096 | 57,7% ± 5,7% | 0.607 | — |
| ST | lightgbm_quantile | tout | 0.368 ± 0.060 | 0.240 | 0.643 | 0.049 / 0.120 / 0.080 | 57,7% ± 5,1% | 0.472 | — |
| D | reference_globale | aucune | 0.495 | 0.414 | -0.320 | — | — | — | 0.495 |
| D | reference_culture | aucune | 0.382 | 0.292 | 0.212 | — | — | — | 0.382 |
| D | ridge | ndvi_seul | 0.243 | 0.179 | 0.682 | — | — | — | 0.235 |
| D | ridge | climat_pratiques | 0.363 | 0.268 | 0.291 | — | — | — | 0.362 |
| D | ridge | tout | 0.266 | 0.198 | 0.618 | — | — | — | 0.257 |
| D | lightgbm_quantile | ndvi_seul | 0.182 | 0.141 | 0.822 | 0.028 / 0.070 / 0.036 | 79,4% | 0.483 | — |
| D | lightgbm_quantile | climat_pratiques | 0.366 | 0.272 | 0.277 | 0.064 / 0.136 / 0.058 | 68,2% | 0.697 | — |
| D | lightgbm_quantile | tout | 0.194 | 0.144 | 0.797 | 0.031 / 0.072 / 0.038 | 77,0% | 0.535 | — |

**RMSE par culture (t/ha)**, sur l'ensemble des prédictions hors pli :

| Protocole | Modèle | Arachide | Maïs | Mil | Niébé | Sorgho |
|---|---|---|---|---|---|---|
| S | reference_culture | 0.316 | 0.696 | 0.261 | 0.172 | 0.296 |
| S | ridge tout | 0.212 | 0.508 | 0.184 | 0.154 | 0.198 |
| S | lightgbm tout | 0.217 | 0.508 | 0.162 | 0.122 | 0.199 |
| ST | reference_culture | 0.380 | 0.885 | 0.308 | 0.211 | 0.332 |
| ST | ridge tout | 0.257 | 0.711 | 0.182 | 0.141 | 0.232 |
| ST | lightgbm tout | 0.282 | 0.792 | 0.213 | 0.153 | 0.218 |
| D | reference_culture | 0.317 | 0.737 | 0.300 | 0.176 | 0.289 |
| D | ridge tout | 0.196 | 0.540 | 0.194 | 0.182 | 0.205 |
| D | lightgbm ndvi_seul | 0.170 | 0.304 | 0.152 | 0.109 | 0.145 |
| D | lightgbm tout | 0.166 | 0.342 | 0.158 | 0.128 | 0.173 |

**Interprétation** (descriptive : 2025 reste scellé, aucune conclusion sur le test final) :
1. **LightGBM contre Ridge** : un léger gain sur S (« tout » 0,254 contre 0,259) et un gain net sur l'année sèche (D « ndvi_seul » 0,182 contre 0,243). En revanche, LightGBM est **moins bon** sur ST, quand la zone et l'année sont nouvelles toutes les deux (« tout » 0,368 contre 0,333). Les arbres généralisent moins bien que le modèle linéaire dans ce cas : à surveiller avant de choisir le modèle de production (D-29).
2. **S contre R** : R n'est que légèrement meilleur que S pour LightGBM (« tout » 0,250 contre 0,254, soit −1,6 % ; « ndvi_seul » 0,255 contre 0,259). Il n'y a pas de signe net de fuite spatiale, mais l'écart est un peu plus marqué qu'avec Ridge (0,258 contre 0,259).
3. **La couverture brute de l'intervalle à 80 % est trop faible** : 70 à 77 % sur S et R, **58 à 64 % sur ST**, 68 à 79 % sur D. Les intervalles sont trop étroits, surtout pour une zone et une année nouvelles. Le seul cas proche de la cible est D « ndvi_seul » (79,4 %). Rien n'est corrigé ici : c'est le rôle de la calibration conforme (US17).
4. **Effets des changements sur Ridge** : l'imputation de l'engrais par culture ne change rien de visible (« climat_pratiques » 0,336 avant et après). En revanche, le retrait de `decade_max_d7` **dégrade Ridge** (S « ndvi_seul » 0,272 → 0,285 ; D 0,235 → 0,243), alors qu'il ne change rien pour LightGBM. Le critère D-45 a été mesuré, comme préenregistré, sur LightGBM q50, qui n'utilisait pas cette variable ; le modèle linéaire, lui, en tirait un peu d'information. **La règle préenregistrée est néanmoins conservée pour tous les modèles** (décision de Saliou du 27/10) : le retrait de `decade_max_d7` coûte environ 5 % de RMSE à Ridge (S « ndvi_seul » : 0,272 → 0,285). Le bornage à 0 supprime les 3 prédictions négatives d'US13.
5. **Niébé** : LightGBM bat la référence par culture pour le Niébé dans tous les protocoles (0,109 à 0,154 contre 0,172 à 0,211). Ridge relancé reste moins bon que cette référence sur D « tout » (0,182 contre 0,176). C'est consigné ici seulement, comme demandé, et pas dans un document de cadrage.
