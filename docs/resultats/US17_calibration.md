# US17 — Calibration conforme (CQR) et application de la règle de choix

> Produit le 27/10/2026 par `python scripts/run_calibration.py` (Docker, branche `AGRO-31-US17-calibration`, manifeste `a01ff80a…2058` IDENTIQUE).
> - Méthode appliquée **exactement** selon `docs/protocoles/preenregistrement_calibration.md` (SHA `0d837e12…`).
> - Règle de choix appliquée mécaniquement selon `docs/protocoles/preenregistrement_choix_modele.md` (SHA `fdefa309…fa77`), commitée (`ea698d5`) **avant** tout code et tout résultat de calibration.
> - **2025 (T) n'est ni utilisée, ni regardée.**
>
> Fichiers : `US17_calibration_par_pli.csv`, `US17_calibration_par_culture.csv`, `US17_predictions_calibrees.csv`, `US17_choix_modele.json`. Runs MLflow : tag `story = US17`, Q par pli en artefact `calibration.json`.

## Méthode (rappel)

- **Score** : max(q10 − y, y − q90).
- **Q** : la ⌈(n+1)·0,8⌉-ième plus petite des n valeurs.
- **Intervalle** : [q10 − Q ; q90 + Q], puis bornage à 0 ; q50 est inchangée.
- **Calibration** : sur l'union des validations internes (`plis_de_reglage`, restreints à l'apprentissage du pli évalué ; sans 2023 pour D). Le modèle est réajusté sur chaque apprentissage interne avec les hyperparamètres du pli évalué.
- **Garde-fous du code** : le test évalué et 2025 sont refusés dans l'ensemble de calibration (`evaluation.py`). Un test vérifie que Q ne change pas quand on brouille les rendements du test (`tests/test_calibration.py`).
- **Reproductibilité** : les modèles sont ré-entraînés à l'identique. Les RMSE et les couvertures brutes retrouvent US14, US15 et US16 : LightGBM S 0,2568 et 0,722 ; GRU S 0,2554 et 0,741.
- **GRU sur ST** : exécuté pour savoir s'il est candidat à la règle (consigne 10), en 242 s, sous la limite de 40 minutes. Ses RMSE sur ST sont nouveaux.

## Couverture de [q10 ; q90] avant et après calibration (cible 80 %, tolérance 76 à 84 %)

Moyenne ± écart-type des plis, et nombre total de lignes de calibration (n_cal) :

| Modèle | Protocole | Couverture brute | Couverture calibrée | Q moyen (t/ha) | n_cal (tous plis) | Écart à 0,80 |
|---|---|---|---|---|---|---|
| LightGBM | R | 0,702 ± 0,049 | **0,806** ± 0,040 | 0,047 | 5 505 | +0,006 |
| LightGBM | S | 0,722 ± 0,051 | **0,813** ± 0,041 | 0,043 | 5 505 | +0,013 |
| LightGBM | ST | 0,577 ± 0,056 | **0,675** ± 0,038 | 0,044 | 3 700 | **−0,125** |
| LightGBM | D | 0,770 | **0,862** | 0,040 | 723 | **+0,062** |
| GRU | S | 0,741 ± 0,045 | **0,804** ± 0,037 | 0,029 | 5 505 | +0,004 |
| GRU | D | 0,733 | **0,780** | 0,029 | 723 | −0,020 |
| GRU | ST | 0,682 ± 0,075 | **0,734** ± 0,064 | 0,034 | 3 700 | **−0,066** |

- Lignes de calibration par pli (sortie réelle) : R 917 à 918 ; S 907 à 924 ; ST 611 à 620 ; D 723. Le détail par pli est dans `US17_calibration_par_pli.csv`.
- La calibration élargit l'intervalle d'environ 0,06 à 0,09 t/ha. Par exemple, sur S, LightGBM passe de 0,482 à 0,567 de largeur et le GRU de 0,473 à 0,531. Aucun réglage n'a été fait sur le test : les écarts sont rapportés tels quels.

## Par culture (prédictions regroupées, couverture brute → calibrée)

| Protocole | Modèle | Arachide | Maïs | Mil | Niébé | Sorgho |
|---|---|---|---|---|---|---|
| S | LightGBM | 0,725 → 0,797 | 0,769 → 0,810 | 0,711 → 0,823 | 0,664 → 0,828 | 0,734 → 0,825 |
| S | GRU | 0,753 → 0,809 | 0,714 → **0,735** | 0,744 → 0,827 | 0,707 → 0,802 | 0,755 → 0,818 |
| D | LightGBM | 0,809 → 0,924 | 0,857 → 0,898 | 0,652 → **0,742** | 0,846 → 0,949 | 0,705 → 0,773 |
| D | GRU | 0,790 → 0,841 | 0,776 → 0,796 | 0,640 → **0,685** | 0,718 → 0,744 | 0,682 → 0,773 |
| ST | LightGBM | 0,584 → 0,664 | 0,380 → **0,420** | 0,602 → 0,773 | 0,703 → 0,811 | 0,633 → 0,694 |
| ST | GRU | 0,723 → 0,781 | 0,320 → **0,340** | 0,773 → 0,841 | 0,730 → 0,838 | 0,735 → 0,735 |
| R | LightGBM | 0,683 → 0,802 | 0,769 → 0,782 | 0,722 → 0,835 | 0,681 → 0,836 | 0,671 → 0,769 |

Les largeurs par culture sont dans `US17_calibration_par_culture.csv`. Le Maïs est la culture la moins bien couverte dès qu'on change de zone : 34 à 42 % sur ST. La calibration est marginale (point 2 du préenregistrement) : elle ne corrige pas les écarts entre cultures.

## Application de la règle de choix préenregistrée (`US17_choix_modele.json`)

1. **Candidats** : LightGBM et GRU, tous deux évalués sur S, D et ST, avec un intervalle calibré. Ridge n'a pas d'intervalle calibré : il n'est **pas candidat pour l'assistant**, mais il reste la référence de comparaison.
2. **Éligibilité** (couverture calibrée sur S ≥ 0,75) : LightGBM 0,812 et GRU 0,804 sont **éligibles** tous les deux.
3. **Rang moyen du RMSE regroupé** sur S, D et ST, entre éligibles :

| | S | D | ST | Rang moyen |
|---|---|---|---|---|
| LightGBM | 0,2568 (2) | **0,1942** (1) | 0,3701 (2) | 1,67 |
| GRU | **0,2554** (1) | 0,2199 (2) | **0,3514** (1) | **1,33** |
| Ridge (information, non candidat) | 0,2601 | 0,2663 | **0,3355** | 2,33 (classement des trois) |

**Résultat mécanique de la règle : le GRU.** Il est consigné **avant** toute évaluation sur T, et la décision finale revient à Saliou. Ce résultat appelle deux réserves, détaillées dans le rapport de la consigne 10 :
- sur S, l'écart entre le GRU et LightGBM (0,0014 t/ha) est bien plus petit que l'incertitude, mais le rang ne tient pas compte des écarts ;
- Ridge est le meilleur sur ST, mais la règle l'écarte faute d'intervalle.

## Interprétation (5 lignes)

1. La CQR atteint la cible quand le test ressemble à la calibration : R, S (0,804 à 0,813), et D pour le GRU (0,780), avec un élargissement modéré de l'intervalle.
2. Sur l'année sèche D, LightGBM est **sur-couvert** (0,862 > 0,84) : son intervalle calibré est plus large que nécessaire pour cette année.
3. Sur ST (zone et année inconnues), la calibration ne suffit pas (0,675 et 0,734) : les scores de calibration, tirés de départements et d'années déjà vus, sous-estiment l'erreur hors domaine. C'est le biais annoncé au point 1 du préenregistrement, aggravé par le changement de zone.
4. Par culture, la calibration marginale laisse le Maïs sous-couvert hors zone (≈ 0,34 à 0,42) : une calibration par culture (Mondrian) serait à discuter, mais elle n'est pas préenregistrée et elle n'a donc pas été faite.
5. La règle préenregistrée désigne le GRU, avec une marge faible sur S. L'évaluation unique sur T reste prévue après US18 et l'essai à blanc.
