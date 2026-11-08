# US15 — GRU compact en quantiles (MOD-04), protocoles S et D

> Résultats du 27/10/2026, produits par `python scripts/run_gru.py` dans Docker (Python 3.12, PyTorch CPU 2.14.1, déjà présent dans l'image), au commit `3432833`, avec le manifeste `a01ff80a…2058`. Durée totale : **615 s** (S : 334 s pour le GRU), sous la limite d'environ 40 minutes, donc la grille n'a pas été réduite. Sources : [US15_metriques.csv](US15_metriques.csv), [US15_rmse_par_culture.csv](US15_rmse_par_culture.csv) et [US15_predictions_hors_pli.csv](US15_predictions_hors_pli.csv). MLflow : 2 runs étiquetés `story = US15`.
> **Protocoles S et D seulement** (décision de Saliou, pour tenir sur un PC portable sans GPU). **2025 n'a pas été utilisé.**

**Modèle.**
- Entrées : la séquence NDVI des décades 1 à 7 (`features.sequences_ndvi_d7`, tronquée à d7 avant interpolation ; 3 canaux par décade : NDVI comblé, indicateur de valeur manquante, nuages / 100) et les 21 variables statiques « tout », sans `ndvi_max_d7` ni `decade_max_d7` (D-45).
- Architecture : GRU de 1 ou 2 couches ; son dernier état est concaténé aux variables statiques, puis une couche linéaire produit q10, q50 et q90 (perte pinball). Les sorties sont bornées à 0 et triées.
- Apprentissage : graine 42, algorithmes déterministes ; engrais imputé par la médiane de sa culture ; imputation, encodage et standardisation (variables, canaux, cible) appris sur l'apprentissage seul. Arrêt anticipé sur 15 % de l'apprentissage (patience 20, au plus 300 époques). Grille de 8 combinaisons (taille cachée {8, 16} × couches {1, 2} × taux {0,003 ; 0,01}), réglée sur la pinball interne (D-44).
- Ridge et LightGBM « tout » sont recalculés sur **les mêmes lignes de test** ; leurs scores sont identiques à US14.

| Protocole | Modèle | RMSE q50 (t/ha) | MAE | R² | Pinball q10 / q50 / q90 | Couverture brute [q10 ; q90] | Largeur (t/ha) |
|---|---|---|---|---|---|---|---|
| S | ridge | 0.259 ± 0.024 | 0.182 | 0.772 | — | — | — |
| S | lightgbm_quantile | 0.254 ± 0.031 | 0.169 | 0.781 | 0.036 / 0.084 / 0.047 | 72,2 % | 0.482 |
| S | **gru** | **0.253 ± 0.030** | 0.168 | 0.784 | 0.033 / 0.084 / 0.046 | 74,1 % | 0.473 |
| D | ridge | 0.266 | 0.198 | 0.618 | — | — | — |
| D | lightgbm_quantile | **0.194** | 0.144 | 0.797 | 0.031 / 0.072 / 0.038 | 77,0 % | 0.535 |
| D | **gru** | 0.220 | 0.164 | 0.739 | 0.031 / 0.082 / 0.045 | 73,3 % | 0.463 |

**RMSE par culture (t/ha)** :

| Protocole | Modèle | Arachide | Maïs | Mil | Niébé | Sorgho |
|---|---|---|---|---|---|---|
| S | ridge | 0.212 | 0.508 | 0.184 | 0.154 | 0.198 |
| S | lightgbm_quantile | 0.217 | 0.508 | 0.162 | 0.122 | 0.199 |
| S | gru | 0.194 | 0.529 | 0.159 | 0.136 | 0.200 |
| D | ridge | 0.196 | 0.540 | 0.194 | 0.182 | 0.205 |
| D | lightgbm_quantile | 0.166 | 0.342 | 0.158 | 0.128 | 0.173 |
| D | gru | 0.164 | 0.421 | 0.174 | 0.194 | 0.164 |

**Interprétation** (descriptive ; aucune conclusion sur 2025) :
1. **Sur S, le GRU est au niveau de LightGBM et de Ridge** (0,253 contre 0,254 et 0,259), avec des écarts bien inférieurs à l'écart-type entre plis (± 0,03). Rien ne permet de dire qu'il fait mieux.
2. **Sur l'année sèche (D), le GRU ne bat pas LightGBM** (0,220 contre 0,194), mais il fait mieux que Ridge (0,266). L'hypothèse H3 (« le séquentiel fait mieux que le gradient boosting ») **n'est pas confirmée** sur ces deux protocoles.
3. La **couverture brute** du GRU est trop faible, comme celle de LightGBM (74 % sur S, 73 % sur D, pour une cible de 80 %). La calibration conforme (US17) est préenregistrée et ne se règle pas sur le test.
4. **Limite de la grille** : le taux retenu est **0,01 dans tous les plis**, c'est-à-dire la borne haute de la grille. Un taux plus élevé aurait peut-être aidé, mais la grille n'a **pas** été élargie après avoir vu ces résultats, pour ne pas régler sur le test ; c'est noté comme limite.
5. **Par culture**, le GRU est le meilleur des trois sur l'arachide et le mil en S, mais **le moins bon sur le Niébé en D** (0,194, au-dessus de la référence par culture d'US14 à 0,176 et de LightGBM à 0,128). Il n'est pas évalué sur R ni ST (décision de Saliou).
