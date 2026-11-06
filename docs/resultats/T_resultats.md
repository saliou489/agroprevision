# Résultats de l'évaluation unique sur T (2025)

**T évaluée une seule fois le 06/11/2026 sur ordre écrit de Saliou ; aucun réglage après ce résultat.**

> Recopié de `T_evaluation_unique.json` et `T_evaluation_unique_par_culture.csv` par `scripts/consigner_resultats_T.py`, sans interprétation.
> Exécution : 2026-11-06T16:22:17Z, commit `5a95961`, manifeste `a01ff80a…`, 367 observations de test. Règle : principal = GRU « tout » ; aucun choix sur T.
> **Biais** et **erreur sur la production totale** : le script ne les calcule pas et n'a pas sauvegardé ses prédictions ; ils sont marqués « non calculé » (voir le rapport de la consigne 30).

## 1. Total (toutes cultures)

| Modèle | n | RMSE (t/ha) | MAE (t/ha) | R² | Biais | RMSE relatif (%) | MAPE (%) | Couverture 80 % calibrée | Couverture brute | Largeur (t/ha) | Pinball q10 | Pinball q50 | Pinball q90 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Principal : GRU « tout » | 367 | 0,2063 | 0,1487 | 0,8146 | non calculé | 18,42 | 14,46 | 0,8065 | 0,7629 | 0,5076 | 0,0321 | 0,0743 | 0,0358 |
| Secondaire : GRU « sans parcelle » | 367 | 0,2043 | 0,1498 | 0,8181 | non calculé | 18,24 | 14,67 | 0,8038 | 0,7575 | 0,5159 | 0,0311 | 0,0749 | 0,0362 |
| Référence : culture | 367 | 0,3233 | 0,2288 | 0,5446 | non calculé | 28,86 | 24,75 | — | — | — | — | — | — |
| Référence : département × culture | 367 | 0,3471 | 0,2476 | 0,4749 | non calculé | 30,99 | 25,83 | — | — | — | — | — | — |

Production totale par coopérative (MET-06) : **non calculée** par le script.

## 2. Gain sur les références (1 − RMSE modèle / RMSE référence ; IC 95 %, 2 000 tirages, grappes = parcelles)

| Modèle | Sur la référence culture (%) | Sur la référence département × culture (%) |
|---|---|---|
| Principal : GRU « tout » | 36,2 [31,4 ; 41,4] | 40,6 [35,5 ; 45,5] |
| Secondaire : GRU « sans parcelle » | 36,8 [32,1 ; 41,2] | 41,1 [35,7 ; 46,3] |

## 3. Par culture

### Principal : GRU « tout »

| Culture | n | RMSE | MAE | R² | Biais | RMSE relatif (%) | MAPE (%) | Couverture 80 % | Largeur |
|---|---|---|---|---|---|---|---|---|---|
| Arachide | 144 | 0,1731 | 0,1335 | 0,6154 | non calculé | 15,97 | 13,75 | 0,7986 | 0,4536 |
| Maïs | 52 | 0,3942 | 0,3234 | 0,5003 | non calculé | 20,27 | 20,03 | 0,8077 | 0,9697 |
| Mil | 91 | 0,1263 | 0,0994 | 0,7250 | non calculé | 14,24 | 12,76 | 0,8242 | 0,3919 |
| Niébé | 40 | 0,1215 | 0,0996 | 0,2142 | non calculé | 17,93 | 16,03 | 0,8500 | 0,3988 |
| Sorgho | 40 | 0,1718 | 0,1373 | 0,5189 | non calculé | 14,90 | 12,04 | 0,7500 | 0,4735 |

### Secondaire : GRU « sans parcelle »

| Culture | n | RMSE | MAE | R² | Biais | RMSE relatif (%) | MAPE (%) | Couverture 80 % | Largeur |
|---|---|---|---|---|---|---|---|---|---|
| Arachide | 144 | 0,1744 | 0,1348 | 0,6096 | non calculé | 16,09 | 13,57 | 0,7917 | 0,4771 |
| Maïs | 52 | 0,3790 | 0,3037 | 0,5382 | non calculé | 19,49 | 19,15 | 0,8077 | 0,9507 |
| Mil | 91 | 0,1356 | 0,1106 | 0,6829 | non calculé | 15,29 | 14,32 | 0,8022 | 0,3913 |
| Niébé | 40 | 0,1187 | 0,0983 | 0,2492 | non calculé | 17,53 | 15,34 | 0,8500 | 0,3988 |
| Sorgho | 40 | 0,1759 | 0,1442 | 0,4960 | non calculé | 15,25 | 12,86 | 0,8000 | 0,4913 |

### Référence : culture

| Culture | n | RMSE | MAE | R² | Biais | RMSE relatif (%) | MAPE (%) | Couverture 80 % | Largeur |
|---|---|---|---|---|---|---|---|---|---|
| Arachide | 144 | 0,2796 | 0,2072 | -0,0036 | non calculé | 25,79 | 22,20 | — | — |
| Maïs | 52 | 0,5912 | 0,4797 | -0,1237 | non calculé | 30,40 | 32,53 | — | — |
| Mil | 91 | 0,2409 | 0,1815 | -0,0001 | non calculé | 27,16 | 28,58 | — | — |
| Niébé | 40 | 0,1372 | 0,1116 | -0,0018 | non calculé | 20,25 | 18,30 | — | — |
| Sorgho | 40 | 0,2690 | 0,2058 | -0,1788 | non calculé | 23,33 | 21,61 | — | — |

### Référence : département × culture

| Culture | n | RMSE | MAE | R² | Biais | RMSE relatif (%) | MAPE (%) | Couverture 80 % | Largeur |
|---|---|---|---|---|---|---|---|---|---|
| Arachide | 144 | 0,2827 | 0,2151 | -0,0263 | non calculé | 26,08 | 22,97 | — | — |
| Maïs | 52 | 0,6647 | 0,5580 | -0,4207 | non calculé | 34,19 | 35,84 | — | — |
| Mil | 91 | 0,2507 | 0,1987 | -0,0835 | non calculé | 28,27 | 30,08 | — | — |
| Niébé | 40 | 0,1393 | 0,1118 | -0,0335 | non calculé | 20,56 | 18,23 | — | — |
| Sorgho | 40 | 0,2848 | 0,2080 | -0,3219 | non calculé | 24,70 | 21,05 | — | — |

## 4. À côté : protocoles S, D et ST (fichiers déjà produits, GRU « tout » sauf mention)

Sources : `US16_comparaison.csv`, `US17_calibration_par_culture.csv`, `US19_ablation.csv`. Populations différentes : voir `docs/protocoles/preenregistrement.md`.

| Protocole | n | RMSE | MAE | R² | RMSE relatif (%) | Couverture calibrée | Couverture brute | Largeur calibrée | RMSE réf. culture | RMSE réf. dép. × culture |
|---|---|---|---|---|---|---|---|---|---|---|
| T (2025) | 367 | 0,2063 | 0,1487 | 0,8146 | 18,42 | 0,8065 | 0,7629 | 0,5076 | 0,3233 | 0,3471 |
| S | 1101 | 0,2554 | 0,1685 | 0,7862 | 22,47 | 0,8038 | 0,7411 | 0,5308 | 0,3669 | 0,3669 |
| D | 378 | 0,2199 | 0,1641 | 0,7394 | 22,52 | 0,7804 | 0,7328 | 0,5209 | 0,3824 | 0,4068 |
| ST | 361 | 0,3514 | 0,2227 | 0,6975 | 27,43 | 0,7341 | 0,6814 | 0,4962 | 0,4539 | 0,4539 |

RMSE et couverture calibrée par culture (GRU « tout ») :

| Culture | T RMSE | S RMSE | D RMSE | ST RMSE | T couv. | S couv. | D couv. | ST couv. |
|---|---|---|---|---|---|---|---|---|
| Arachide | 0,1731 | 0,1938 | 0,1641 | 0,2650 | 0,7986 | 0,8089 | 0,8408 | 0,7810 |
| Maïs | 0,3942 | 0,5287 | 0,4211 | 0,7596 | 0,8077 | 0,7347 | 0,7959 | 0,3400 |
| Mil | 0,1263 | 0,1592 | 0,1745 | 0,1826 | 0,8242 | 0,8271 | 0,6854 | 0,8409 |
| Niébé | 0,1215 | 0,1364 | 0,1936 | 0,1248 | 0,8500 | 0,8017 | 0,7436 | 0,8378 |
| Sorgho | 0,1718 | 0,1996 | 0,1644 | 0,2302 | 0,7500 | 0,8182 | 0,7727 | 0,7347 |

GRU « sans parcelle » (ablation US19) :

| Protocole | n | RMSE | Couverture calibrée | Largeur calibrée |
|---|---|---|---|---|
| T (2025) | 367 | 0,2043 | 0,8038 | 0,5159 |
| S | 1101 | 0,2600 | 0,8047 | 0,5350 |
| D | 378 | 0,2100 | 0,7646 | 0,5150 |
| ST | 361 | 0,3516 | 0,7285 | 0,5092 |

## 5. Critères chiffrés comparables (seuil et valeur mesurée, sans verdict)

`docs/matrice_conformite.csv` n'est pas modifiée. Paquet principal.

| Exigence | Seuil ou attendu | Valeur mesurée sur T |
|---|---|---|
| MET-01 | RMSE et MAE, global et par culture ; aucun seuil chiffré | RMSE 0,2063 ; MAE 0,1487 ; par culture : § 3 |
| MET-02 | MAPE ou erreur relative ; aucun seuil chiffré | RMSE relatif 18,42 % ; MAPE 14,46 % |
| MET-03 | R² ; aucun seuil chiffré | 0,8146 |
| MET-04 | Pinball loss ; aucun seuil chiffré | q10 0,0321 ; q50 0,0743 ; q90 0,0358 |
| MET-05 | Couverture à 80 % : cible 76 à 84 % | 0,8065 (brute 0,7629) |
| MET-06 | Erreur sur la production totale par coopérative (t) ; aucun seuil chiffré | non calculée par le script |
| EF-13 | Couverture mesurée sur 2025 : cible 76 à 84 % | 0,8065 |
| INC-01 | Couverture 2025 et par culture rapportées ; pinball rapportée | § 1 et § 3 |
| OS3 (lecture D-05, à valider) | RMSE ≤ 0,75 × RMSE réf. département × culture, soit ≤ 0,2604 | 0,2063 (gain 40,6 %) |
