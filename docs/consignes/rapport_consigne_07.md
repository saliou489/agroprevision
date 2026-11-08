# Rapport — consigne 07 (push de US13, puis US14 : LightGBM en quantiles)

> Session qui code, 27/10/2026. Sorties réelles.
> **Seule la branche US13 a été poussée**, comme autorisé ; pas de push de US14 et aucune pull request.
> Chaque commit a été fait seulement après le contrôle Docker complet, sans tube. Pas de `--force`, pas de `--no-verify`, aucun commit amendé.
> Le manifeste est resté IDENTIQUE (`a01ff80a…2058`) à chaque contrôle. **2025 (protocole T) n'a jamais été utilisé.**

## 1. Étape A — push de US13 : fait

`git status -sb` affichait `## US13-reference-naive-ridge` et `?? docs/consignes/consigne_07_US14_lightgbm_quantiles.md`, ce fichier n'étant pas commité dans US13. Push :

```
git push -u origin US13-reference-naive-ridge
remote: Create a pull request for 'US13-reference-naive-ridge' on GitHub by visiting:
remote:      https://github.com/saliou489/agroprevision/pull/new/US13-reference-naive-ridge
To https://github.com/saliou489/agroprevision.git
 * [new branch]      US13-reference-naive-ridge -> US13-reference-naive-ridge
branch 'US13-reference-naive-ridge' set up to track 'origin/US13-reference-naive-ridge'.
CODE PUSH=0
```

Ensuite, `git fetch origin` (code 0) et `git log origin/US13-reference-naive-ridge..HEAD --oneline` → **vide**. `origin/US13-reference-naive-ridge` = HEAD = `ac1807f` ; `origin/main` = `3e5acce`. Une commande `git rev-parse --short` à plusieurs arguments a affiché `fatal: Needed a single revision`. Ce n'était qu'une erreur d'affichage de ma part, rien n'a échoué ; je l'ai relancée argument par argument.

## 2. Étape B — branche US14 : faite

`git checkout -b US14-lightgbm-quantiles` à partir de US13. J'ai relu `models/{evaluation,references,ridge}.py` et `run_reference_ridge.py`. Les éléments existants sont réutilisés : `evaluer`, `plis_de_reglage` (donc `ensembles_de_reglage`), `verifier_sans_2025`, les métriques et la journalisation MLflow en SQLite.

## 3. Décisions de Saliou appliquées

| Décision | Mise en œuvre | Preuve |
|---|---|---|
| Engrais : médiane par culture, apprise sur l'apprentissage seul, avec repli global | `models/preparation.py::ImputeurParCulture`, première étape des pipelines Ridge et LightGBM | `test_mediane_par_culture_et_repli_global`, `test_mediane_n_apprend_pas_sur_le_test`, `test_ridge_contient_l_imputeur_par_culture` |
| Sorties bornées à 0, quantiles triés | `borner_et_ordonner`, appliqué aux références, à Ridge et à LightGBM dans `evaluer` | `test_bornage_et_tri_des_quantiles`, `test_quantiles_lgbm_ordonnes_et_positifs`, `test_ridge_et_references_bornes_a_zero` |
| Ridge relancé à armes égales | Mêmes protocoles et configurations, dans le même script | `US14_metriques.csv` (colonne « RMSE US13 » dans le fichier de résultats) |
| `ndvi_max_d7` hors des modèles ; ni `departement`, `region`, `cooperative`, ni climat de saison | Inchangé (liste blanche) | tests de `test_fuite.py` |
| Niébé | Consigné **uniquement** dans `docs/resultats/US14_lightgbm_quantiles.md` | — |

## 4. Travail réalisé

**LightGBM quantiles** (`models/lightgbm_quantile.py`) :
- 3 modèles (α = 0,1 ; 0,5 ; 0,9), graine 42, `deterministic=True`, un thread par modèle ;
- grille de 18 combinaisons évaluées en parallèle avec joblib (l'ordre est conservé, donc le choix est identique au calcul séquentiel : vérifié sur D, mêmes paramètres et même RMSE de 0,194) ;
- réglage interne sur la pinball moyenne des 3 quantiles (D-44) ; pas d'arrêt anticipé.

**Pourquoi cette grille** : avec 700 à 900 lignes d'apprentissage par pli, des arbres peu profonds (4 à 16 feuilles) et des feuilles d'au moins 10 à 40 observations limitent l'apprentissage du bruit ; les deux couples (0,1 ; 150) et (0,03 ; 400) représentent un effort comparable.

**Métriques** (`evaluation.metriques_quantiles`) : RMSE, MAE et R² sur q50 ; pinball q10, q50 et q90 ; couverture brute de [q10 ; q90] ; largeur moyenne. Plus le RMSE par culture.

### Critère D-45 — calculé une fois, puis appliqué
Commande : `python scripts/run_lightgbm_quantiles.py --critere`, au commit `076ea97` (arbre propre), en 204 s.

```
{
  "part_shap_moyenne": 0.0002040771942797472,
  "rmse_avec": 0.2825156578858428,
  "rmse_sans": 0.2820201140769455,
  "degradation_relative": -0.0017540401569443682,
  "retirer": true,
  ...
}
```

Par pli : la part SHAP vaut 0 dans les plis 1 à 5 et 0,0012 dans le pli 6. Les effectifs de test sont 122, 126, 122, 120, 116 et 117, soit **S sans 2023** ; ce point est vérifié par `test_calcul_du_critere_sans_2023_ni_2025`.

**Décision : `decade_max_d7` retirée des modèles pour tous les protocoles** (part 0,02 % < 2 % ; dégradation −0,18 % ≤ 1 %). Elle passe dans `documentaire_hors_modele` et reste dans `jeu_d7.csv`. La décision est journalisée dans `docs/decisions_et_ambiguities.md` (**D-45**), avec les deux nombres.

Conséquence assumée : le test (c) de la consigne 04 (« `decade_max_d7` reste dans tout ») est remplacé par `test_ndvi_d7_dans_tout_et_decade_max_d7_retiree_par_d45`. Le premier contrôle après ce changement a d'ailleurs **échoué**, ce qui a empêché le commit, parce que le test du critère utilisait la configuration « tout » sans la variable. Je l'ai corrigé pour qu'il passe les variables telles qu'au moment de la décision.

### Évaluation complète
Commande : `python scripts/run_lightgbm_quantiles.py`, au commit `795716b` (arbre propre), code 0. Sortie réelle (durées par ligne retirées) :

```
 S ridge              ndvi_seul        RMSE 0.285 ± 0.022  MAE 0.194  R² 0.722
 S ridge              tout             RMSE 0.259 ± 0.025  MAE 0.182  R² 0.773
 S lightgbm_quantile  ndvi_seul        RMSE 0.259 ± 0.022  MAE 0.173  R² 0.771  couv80 0.740
 S lightgbm_quantile  tout             RMSE 0.254 ± 0.031  MAE 0.169  R² 0.781  couv80 0.722
 R ridge              tout             RMSE 0.258 ± 0.025  MAE 0.183  R² 0.779
 R lightgbm_quantile  ndvi_seul        RMSE 0.255 ± 0.022  MAE 0.171  R² 0.783  couv80 0.739
 R lightgbm_quantile  tout             RMSE 0.250 ± 0.021  MAE 0.166  R² 0.792  couv80 0.702
ST ridge              tout             RMSE 0.333 ± 0.061  MAE 0.222  R² 0.710
ST lightgbm_quantile  ndvi_seul        RMSE 0.354 ± 0.057  MAE 0.233  R² 0.665  couv80 0.636
ST lightgbm_quantile  tout             RMSE 0.368 ± 0.060  MAE 0.240  R² 0.643  couv80 0.577
 D ridge              ndvi_seul        RMSE 0.243 ± 0.000  MAE 0.179  R² 0.682
 D lightgbm_quantile  ndvi_seul        RMSE 0.182 ± 0.000  MAE 0.140  R² 0.822  couv80 0.794
 D lightgbm_quantile  tout             RMSE 0.194 ± 0.000  MAE 0.144  R² 0.797  couv80 0.770
```

Extrait seulement : les 32 lignes complètes, avec les pinballs et les largeurs, sont dans `US14_metriques.csv` et dans le tableau de `docs/resultats/US14_lightgbm_quantiles.md`. L'interprétation tient en 5 lignes dans ce même fichier. L'essentiel :
- LightGBM bat légèrement Ridge sur S et nettement sur D, mais **fait moins bien sur ST** ;
- S et R sont proches (R −1,6 %) : pas de fuite spatiale nette ;
- **la couverture brute est trop faible** (58 à 79 % pour une cible de 80 %, à calibrer en US17) ;
- **le retrait de `decade_max_d7` dégrade Ridge** (S « ndvi_seul » 0,272 → 0,285), alors qu'il ne change rien pour LightGBM.

### MLflow
- 32 runs étiquetés `story = US14`, tous avec `commit_git = 795716bd…` et `sha_manifeste = a01ff80a…`. L'expérience `agroprevision` compte désormais 52 runs (20 d'US13 et 32 d'US14).
- Chaque run contient : les paramètres (modèle, configuration, protocole, nombre de variables) ; les tags `engrais = mediane_par_culture` et `sorties = bornees_a_0` ; l'artefact `variables_et_parametres.json` (variables exactes et paramètres retenus par pli) ; les métriques par pli (`*_pli`) et leurs moyennes et écarts-types.
- Ridge relancé : 12 runs.

## 5. Tests et couverture
- Contrôle complet avant chaque commit : jusqu'à `134 passed` (117 + 15 dans `test_lightgbm.py` + 2 pour le critère), `All checks passed!`, `Success: no issues found in 14 source files`, `Manifeste IDENTIQUE…`.
- Couverture : **TOTAL 97 %**, inchangée. `lightgbm_quantile.py` est à 86 % : la fonction de pinball interne s'exécute dans les processus parallèles de joblib, que la mesure de couverture ne suit pas. Elle est pourtant exécutée par `test_lgbm_reproductible_et_metriques` et par le critère.
- Les tests exigés sont présents : médiane par culture (culture absente, apprise sur l'apprentissage seul), bornage, non-croisement, pinball et couverture calculées à la main, réglage dans l'apprentissage (4 protocoles), refus de 2025, reproductibilité.

## 6. Commits (`git log --oneline -12`, avant le commit de ce rapport)

```
4b024f1 US14: résultats LightGBM quantiles et Ridge relancé, avec interprétation
9363e8e US14: métriques LightGBM quantiles, Ridge relancé et références (S, R, ST, D)
795716b US14: critère D-45 calculé et appliqué - decade_max_d7 retirée des modèles
076ea97 US14: script d'évaluation (LightGBM, Ridge relancé, références) et journalisation MLflow
a3d1929 US14: critère préenregistré decade_max_d7 (SHAP et RMSE sur S sans 2023) et ses tests
bcd67bb US14: tests (médiane par culture, bornage, non-croisement, pinball, couverture, reproductibilité)
5f515a6 US14: LightGBM quantiles 10/50/90, réglage interne sur la pinball, métriques de quantiles
bdae867 US14: engrais imputé par la médiane de sa culture (apprentissage seul) et bornage à 0 des sorties
ac1807f US01: fins de ligne
69265a3 US13: consigne 06 et rapport d'exécution
e84e29c US13: décision D-44 (réglage interne d'alpha, imputation, MLflow SQLite)
1cb9e20 US13: résultats des références naïves et de Ridge sur S, R, ST et D
```

Fins de ligne : une copie de travail du fichier de résultats contenait des CRLF, écrits par Python sous Windows. Je l'ai reconvertie en LF. Seul le manifeste garde ses CR, comme voulu.

## 7. Observations et questions (esprit critique, 5 points, du plus grave au moins grave)

**1. GRAVE — Le calendrier prévoit de sacrifier deux P1.** `docs/plan_calendrier_09-11.md:28` dit : « le GRU (US15) et l'ablation (US19) sont les premières à sacrifier ». Or le modèle séquentiel est P1 et « Obligatoire » : MOD-04 (`matrice_conformite.csv`, ligne `MOD-04;P1`) et EF-11 (« au moins trois familles », c'est-à-dire statistique, arbres et séquentiel). L'ablation INC-03 est P1 aussi.
- Problème : supprimer le GRU rend EF-11 non conforme, et moins de 70 % des P1 couvertes interdit la moyenne (CdC §13.3).
- Option recommandée :
  - garder un GRU minimal (≤ 2 couches, configuration « tout », protocoles S et D, sur CPU) ;
  - noter que l'ablation est presque déjà faite, puisque `ndvi_seul`, `climat_pratiques` et `tout` sont évalués sur 4 protocoles en US13 et US14, et qu'il ne reste que la sensibilité sans pratiques ;
  - sacrifier en premier les P2/P3 (carte, wolof, RAGAS).

**2. GRAVE — La métrique MET-06 n'est planifiée nulle part.** « Erreur sur la production totale par coopérative (t) » est exigée au CdC §7.3 (P1 par l'annexe B, `MET-06;P1`). Elle n'apparaît dans aucune ligne du calendrier, et l'agrégation EF-15 dont elle dépend est P2.
- Option recommandée : l'ajouter à US16 (30/10). Il s'agit de sommer `q50 × surface_ha` par coopérative sur les prédictions hors pli de S et D, puis de comparer au total réel, en tonnes et en pourcentage. Moins d'une heure de travail, sans toucher à 2025.

**3. IMPORTANT — La calibration conforme (US17) n'est pas préenregistrée, et la couverture brute est basse.** Elle va de 58 % (ST) à 79 % (D). Rien ne fixe encore **sur quelles lignes** calculer les scores de conformité de chaque protocole.
- Problème : si l'on calibre sur le test évalué, la couverture devient optimiste, ce qui est une fuite.
- Option recommandée : préenregistrer avant US17 une calibration de type CQR, avec des scores calculés **uniquement sur les plis internes** (`plis_de_reglage`, hors du test évalué et hors 2025), puis une couverture rapportée par protocole et par culture.

**4. IMPORTANT — La traçabilité (Scrum et matrice) est en retard.**
- `docs/matrice_conformite.csv` n'a pas été mise à jour depuis le 25/10 (dernier commit qui la touche : `c627504`). EF-10 à EF-14, MOD-01 à MOD-03, VAL-* et MET-* y sont encore « à réaliser » alors qu'il existe des preuves.
- Tous les commits portent `US<xx>` et non des clés Jira (SCR-07 non conforme, DoD « ticket lié au commit »). Je ne sais pas si l'import du backlog prévu le 26/10 a été fait.
- La pratique Scrum (10 %) et la matrice P1 (10 %) comptent pour 20 % de la note.
- Option recommandée : une courte consigne de mise à jour de la matrice, avec les preuves déjà produites, et l'import Jira par Saliou, avec une table US → clé jointe au dossier L10.

**5. SECONDAIRE — Audit des fuites.** Dans les modèles, je n'ai trouvé aucune fuite : réglage interne, 2025 scellé, S ≈ R, D-45 mesuré sans 2023. Il reste un canal au niveau du **nettoyage** : la règle R11 complète les attributs constants (sol, pH, matière organique) à partir d'**une autre campagne de la même parcelle, 2025 comprise**. Mesuré : **55 lignes de 2022-2024** ont un attribut de sol comblé alors que leur parcelle a une campagne en 2025.
- Problème : ce sont des constantes par construction, donc l'effet sur les scores est probablement nul. Mais c'est formellement de l'information de l'année de test qui entre dans des lignes d'apprentissage.
- Options : (a) l'accepter et l'écrire dans les limites du rapport L4 ; (b) limiter R11 aux campagnes antérieures ou de la même année. Le manifeste ne serait pas touché, mais les données propres changeraient.

**Questions pour Saliou** (une phrase suffit pour chacune) :
1. Le GRU minimal (S et D, « tout ») devient-il non sacrifiable, et les P2/P3 sont-ils sacrifiés à sa place (point 1) ?
2. Ajoute-t-on MET-06 à US16 (point 2) ?
3. Valides-tu la calibration conforme sur les seuls plis internes, à préenregistrer avant US17 (point 3) ?
4. Pour R11 : option (a), documenter, ou option (b), corriger (point 5) ?
5. D-45 a retiré `decade_max_d7` sur la base de LightGBM, mais Ridge y perd environ 5 % de RMSE. La décision reste-t-elle appliquée à **tous** les modèles comme prévu, ce qui est l'option prudente déjà appliquée ?
