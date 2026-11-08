# Rapport — consigne 08 (plan, calibration préenregistrée, Jira, GRU, MET-06, matrice)

> Session qui code, 27/10/2026. Sorties réelles.
> **Seule la branche US14 a été poussée**, comme autorisé ; pas de push de `AGRO-29-US15-gru` et aucune pull request.
> Chaque commit a été fait seulement après le contrôle Docker complet, sans tube ; pas de `--force` ni de `--no-verify`.
> Le manifeste est resté IDENTIQUE (`a01ff80a…2058`) à chaque contrôle. **2025 n'a jamais été utilisé.**

## 1. Étape A — push de US14 : fait

```
git push -u origin US14-lightgbm-quantiles
remote: Create a pull request for 'US14-lightgbm-quantiles' on GitHub by visiting:
remote:      https://github.com/saliou489/agroprevision/pull/new/US14-lightgbm-quantiles
To https://github.com/saliou489/agroprevision.git
 * [new branch]      US14-lightgbm-quantiles -> US14-lightgbm-quantiles
branch 'US14-lightgbm-quantiles' set up to track 'origin/US14-lightgbm-quantiles'.
CODE PUSH=0
```

`git status -sb` avant le push : `## US14-lightgbm-quantiles`, plus la consigne 08 non suivie. Après `git fetch origin` (code 0), `git log origin/US14-lightgbm-quantiles..HEAD --oneline` est **vide**. `origin/US14-lightgbm-quantiles` = HEAD = `5aec354` ; `origin/main` = `3e5acce`.

## 2. Étape B — branche et clés Jira : faite

- `git checkout -b AGRO-29-US15-gru`, à partir de US14.
- `docs/jira_correspondance.md` contient la table US → clé, avec la phrase sur les commits antérieurs au 27/10 (préfixe `US<xx>` seul, non réécrits). Commit `ec6e368 AGRO-14 US01: …`.
- Tous les commits suivants commencent par `AGRO-<n> US<xx>:`, avec **une seule clé par commit**. Pour cela, la fonction MET-06 (US16) a été retirée temporairement du commit GRU (US15), puis commitée seule sous AGRO-30.

## 3. Étape C — corrections du plan : faite (`10c3ab6 AGRO-29 US15: corrections du plan …`)

1. **D-46** : la phrase de la ligne 28 du calendrier est remplacée. Le GRU minimal et l'ablation ne sont pas sacrifiables ; on sacrifie d'abord les P2/P3 (US40, US41, US46, US47), puis les bonus. D-46 est ajoutée à `decisions_et_ambiguities.md`.
2. **MET-06** est ajoutée à la ligne US16 du calendrier (somme de `q50 × surface_ha` par coopérative, sur les prédictions hors pli, sans 2025).
3. **Nouveau tableau d'avancement réel**, marqué « À VALIDER PAR SALIOU » : US13 faite le 26/10, US14 le 27/10, le reste replanifié jusqu'au gel du 06/11.
   - Flux B : démarrage d'US20 avancé dès que possible.
   - Point ouvert sur le LLM, consigné sans modifier D-02 : Saliou envisage Gemini par API, à valider avec l'enseignant.
   - Les jours de la semaine du tableau ont été vérifiés par calcul : je les avais d'abord décalés d'un jour, et je les ai corrigés avant le commit.
4. **D-47 (R11)** est documentée dans `decisions_et_ambiguities.md` et dans `docs/technique.md` (section « Limites connues ») : 55 lignes de 2022-2024, limite acceptée, nettoyage **non** modifié.
5. **D-45 et Ridge** : dans `US14_lightgbm_quantiles.md`, une phrase indique que le retrait coûte environ 5 % à Ridge (0,272 → 0,285) et que la règle préenregistrée est conservée pour tous les modèles.

## 4. Étape D — préenregistrement de la calibration : fait (`11e3880 AGRO-31 US17: …`)

`docs/protocoles/preenregistrement_calibration.md` a été écrit **avant tout code d'US17** ; aucun code de calibration n'a été écrit.
- **Méthode** : CQR, score = max(q10 − y, y − q90), Q = quantile d'ordre ⌈(n+1)·0,8⌉/n, intervalle [q10 − Q ; q90 + Q] puis bornage à 0, avec une règle de non-croisement si Q < 0.
- **Données de calibration** : les prédictions hors pli **interne**. Le modèle est réajusté sur chaque apprentissage interne Aⱼ de `plis_de_reglage` (restreint à l'apprentissage du pli évalué, sans 2023 pour D), puis prédit sur Vⱼ. Jamais le test, jamais 2025.
- **Rapport attendu** : couverture et largeur par protocole et par culture, avec la couverture brute en regard.
- **Deux points non tranchés**, avec l'option prudente appliquée : le biais de sélection, signalé et mesuré ; une calibration marginale plutôt que par culture.

SHA-256 consigné dans `addendum_empreintes.md` : `0d837e12bbfef13f670783d64ce8416ef0f70e6f184930c7ed238f1f56ecf0fb`. Il est identique au blob commité (`git show HEAD:… | sha256sum`). `preenregistrement.md` n'est pas modifié.

## 5. Étape E — GRU minimal (US15) : fait

- **Séquence** : `features.sequences_ndvi_d7` réutilise `ajouter_series_reconstruites(..., jusqu_a_decade=7)`, c'est-à-dire la troncature **avant** interpolation. Elle donne 3 canaux par décade, soit 21 colonnes `seq_*`.
  - Vérification : 1 500 × 23, sans aucune valeur manquante.
  - Test : `test_sequence_sans_fuite_des_decades_8_a_12` (séquence identique avec ou sans les décades 8 à 12, et avec un futur arbitraire).
- **Modèle** (`models/gru.py`) :
  - GRU de 1 à 2 couches ; son dernier état est concaténé aux 21 variables statiques « tout », sans `ndvi_max_d7` ni `decade_max_d7` ;
  - perte pinball à 3 quantiles, puis `borner_et_ordonner` ;
  - graine 42, `torch.use_deterministic_algorithms(True)`, PyTorch CPU ;
  - engrais par culture, puis préparation et standardisation (variables, canaux, cible) apprises sur l'apprentissage seul ;
  - arrêt anticipé sur 15 % de l'apprentissage.
- **Grille** de 8 combinaisons, réglée sur la pinball interne (D-44). `torch` était **déjà** dans l'image Docker (2.14.1+cpu) : aucune dépendance ajoutée.
- **Reproductibilité vérifiée** : deux exécutions sur D donnent les mêmes scores et les mêmes paramètres (RMSE 0,2199, couverture 0,7328).
- **Durée** : `DUREE TOTALE=615 s` pour S et D, avec Ridge et LightGBM recalculés (GRU S : 334 s). C'est sous la limite d'environ 40 minutes, donc la grille n'a pas été réduite.

Sortie réelle de `python scripts/run_gru.py`, au commit `3432833`, code 0 (paramètres abrégés) :

```
 S ridge              tout  RMSE 0.259 ± 0.025  MAE 0.182  R² 0.773
 S lightgbm_quantile  tout  RMSE 0.254 ± 0.031  MAE 0.169  R² 0.781  couv80 0.722
 S gru                tout  RMSE 0.253 ± 0.030  MAE 0.168  R² 0.784  couv80 0.741   (334 s)
 D ridge              tout  RMSE 0.266 ± 0.000  MAE 0.198  R² 0.618
 D lightgbm_quantile  tout  RMSE 0.194 ± 0.000  MAE 0.144  R² 0.797  couv80 0.770
 D gru                tout  RMSE 0.220 ± 0.000  MAE 0.164  R² 0.739  couv80 0.733   (51 s)
```

Ridge et LightGBM sont identiques à US14, ce qui confirme le déterminisme. Il y a 2 runs MLflow `story = US15`. Résultats et interprétation dans `docs/resultats/US15_gru.md` :
- le GRU est **au niveau** de LightGBM et Ridge sur S, et **ne bat pas** LightGBM sur D ;
- H3 n'est pas confirmée ;
- le taux retenu est 0,01 partout, c'est-à-dire la borne de la grille ; c'est noté comme limite, sans élargir la grille après coup.

**Tests** (`tests/test_gru.py`) : forme des tenseurs, reproductibilité, bornage et non-croisement, statistiques apprises sur l'apprentissage seul, refus de 2025, absence de fuite par la troncature, branche GRU d'`evaluer`, pinballs internes.

## 6. Étape F — MET-06 : faite

- `evaluation.erreur_production_cooperative` est une fonction pure, testée à la main dans `tests/test_production.py` (A : +1 t, +25 % ; B : −1 t, −50 %).
- Appliquée aux prédictions hors pli q50 de S et D pour Ridge, LightGBM et le GRU (`scripts/run_met06.py`, qui refuse toute ligne de 2025).
- Agrégation par (coopérative, campagne) : 177 couples pour S, 59 pour D.

```
protocole            modele  n  err_abs_moy_t  err_abs_moy_%  err_abs_med_%  reelle_t  prevue_t  ecart_total_%
        S             ridge 177      1.274          8.788          7.075     2791.443  2791.421     -0.001
        S lightgbm_quantile 177      1.300          8.212          6.665     2791.443  2691.663     -3.574
        S               gru 177      1.260          8.180          6.637     2791.443  2702.743     -3.178
        D             ridge  59      1.666         12.761         10.511      834.962   919.081     10.075
        D lightgbm_quantile  59      0.943          6.875          5.522      834.962   859.563      2.946
        D               gru  59      1.101          9.473          6.756      834.962   852.756      2.131
```

Écrit dans `docs/resultats/US16_met06_production.md` et les CSV associés (US16 partiel). Aucune conclusion sur 2025.

## 7. Étape G — matrice de conformité : faite (`aab56dd AGRO-43 US30: …`)

Mise à jour par le générateur `docs/sources/exigences.py`, avec un bloc daté du 27/10. La structure est inchangée : **15 colonnes, 182 lignes, aucune colonne ajoutée**. J'ai gardé le vocabulaire existant de la matrice : « conforme » signifie qu'une preuve vérifiable existe dans le dépôt, « partiellement conforme » et « à réaliser » gardent leur sens. `validation_po` reste « non » partout.

| Exigence | Statut | Exigence | Statut |
|---|---|---|---|
| EF-10 | conforme | VAL-01 | partiellement (T non exécuté) |
| EF-11 | partiellement (GRU sur S et D seulement) | VAL-02 à VAL-04, VAL-06 | conforme |
| EF-12 | conforme | VAL-05 | partiellement (rétro non évalué) |
| EF-13 | partiellement (calibration US17 à faire) | MET-01, MET-03, MET-04 | conforme |
| EF-14 | à réaliser (SHAP par prévision : US18) | MET-02 | à réaliser |
| MOD-01 | partiellement (moyenne par culture, pas département × culture) | MET-05 | partiellement (couverture brute seulement) |
| MOD-02, MOD-03 | conforme | MET-06 | partiellement (S et D seulement) |
| MOD-04 | partiellement (S et D seulement) | | |

Total des P1 : 21 conformes, 20 partiellement conformes, 98 à réaliser, 2 bloquées, 1 non conforme, 2 en cours, sur 144.

Le générateur écrivait en CRLF : c'est le comportement par défaut du module `csv` et de `write_text` sous Windows, et c'était la source de l'incident des fins de ligne. Il écrit désormais en LF, et les fichiers générés ne contiennent plus aucun CR.

## 8. Tests, couverture et état final

- **Couverture** : elle était tombée à **96 %** après le GRU, car la branche GRU d'`evaluer` et les pinballs internes, exécutées dans les processus joblib, n'étaient pas mesurées. Deux tests ont été ajoutés (`bccea40`) : **98 %** (`gru.py` et `lightgbm_quantile.py` à 100 %), avec 143 tests verts.
- `git log --oneline -15`, avant le commit de ce rapport :

```
bccea40 AGRO-29 US15: tests de la branche GRU d'evaluer et des pinballs internes (couverture 98 %)
aab56dd AGRO-43 US30: matrice de conformité mise à jour avec les preuves au 27/10 (EF-10 à EF-14, MOD, VAL, MET)
26a5342 AGRO-30 US16: résultats MET-06 (production par coopérative) sur S et D
ce351a5 AGRO-29 US15: résultats du GRU sur S et D, comparés à Ridge et LightGBM
3432833 AGRO-30 US16: script MET-06 sur les prédictions hors pli de S et D
6d32cab AGRO-29 US15: script d'évaluation du GRU sur S et D, comparaison à Ridge et LightGBM, MLflow
003bd28 AGRO-30 US16: MET-06, erreur sur la production totale par coopérative (fonction pure, testée à la main)
3ee7386 AGRO-29 US15: séquence NDVI d1-7 causale et GRU compact en quantiles (CPU, graine fixe)
11e3880 AGRO-31 US17: préenregistrement de la calibration conforme
10c3ab6 AGRO-29 US15: corrections du plan (D-46 GRU non sacrifiable, MET-06 dans US16, avancement réel, D-47 R11)
ec6e368 AGRO-14 US01: correspondance entre les stories et les clés Jira
5aec354 US14: consigne 07 et rapport d'exécution
4b024f1 US14: résultats LightGBM quantiles et Ridge relancé, avec interprétation
9363e8e US14: métriques LightGBM quantiles, Ridge relancé et références (S, R, ST, D)
795716b US14: critère D-45 calculé et appliqué - decade_max_d7 retirée des modèles
```

## 9. Observations et questions (5 points, du plus grave au moins grave)

**1. GRAVE — La référence naïve n'est pas celle du cahier des charges.** Le CdC §7.1 (MOD-01) et la cible OS3 parlent de « moyenne historique par **département × culture** ». `models/references.py` n'implémente que la moyenne **par culture**, comme le demandait la consigne 06, et l'applique même à D, alors que D-04 prévoyait département × culture pour T et D.
- Problème : le gain affiché contre la référence (OS3, « −25 % ») et le futur test « le modèle final bat la référence » (§12.2) ne portent pas sur la référence exigée.
- Option recommandée : ajouter `ReferenceDepartementCulture` (moyenne d'apprentissage département × culture, repli sur la culture si la cellule est vide). L'utiliser pour T, D et R ; en S et ST, elle retombe sur la culture par construction (D-04). Environ 30 minutes, dans US16.

**2. GRAVE — Le calendrier est tendu pour le flux B.** Au 27/10, il reste à faire tout le flux B (US20 corpus de 30 documents réels, US23-US28 RAG, agent, LLM, garde-fous), plus US09 (PostgreSQL), US21 (API JWT), US22 (tableau de bord), US17, US18 et l'évaluation finale T, le tout avant le gel du 06/11.
- Le choix du LLM est **ouvert** (D-02 local, ou Gemini par API) et bloque US24 à US27, ainsi que les mesures ENF-02 et ENF-04.
- Option recommandée : trancher le LLM avec l'enseignant **d'ici le 29/10**, et lancer US20 tout de suite (collecte de documents, indépendante du LLM).

**3. IMPORTANT — Additionner des médianes sous-estime la production totale (MET-06).** Sur S, la somme des q50 de LightGBM et du GRU sous-estime la production totale de 3,2 à 3,6 %, alors que Ridge, qui vise la moyenne, tombe juste (`US16_met06_production.md`).
- Problème : l'indicateur métier (production à vendre) serait biaisé à la baisse si l'API agrège des q50.
- Option recommandée : pour les **agrégats** (EF-15 et MET-06), prévoir dès US16 une estimation de la moyenne (par exemple la moyenne des 3 quantiles ou la prévision Ridge) et la comparer aux q50, plutôt que de sommer les médianes par défaut. À décider avant l'API (US21).

**4. IMPORTANT — Le GRU n'a pas de fuite, mais son réglage a deux limites.** Je n'ai trouvé aucune fuite : séquence tronquée avant interpolation (testée), statistiques et arrêt anticipé sur l'apprentissage seul, 2025 refusé. Il reste deux limites :
- le taux retenu est 0,01 dans tous les plis, c'est-à-dire la borne haute de la grille ;
- le sous-ensemble d'arrêt anticipé est tiré **au hasard** dans l'apprentissage, donc il partage départements et parcelles avec ce qui reste. Cela peut prolonger l'apprentissage par rapport à un arrêt sur des départements non vus.

Les deux limites jouent contre le GRU. Elles n'expliquent pas une performance surestimée. Option recommandée : les documenter dans le rapport L4 sans relancer, puisque le GRU n'est pas candidat au modèle de production (D-29).

**5. SECONDAIRE — Exigences P1 sans preuve et seuil de 70 %.** La matrice compte **21 P1 conformes et 20 partielles sur 144** (`aab56dd`). Trois P1 peu coûteuses restent sans preuve :
- MET-02 (erreur relative par observation) : une fonction ;
- VAL-05 (version « saison complète » rétrospective) : un seul run sur `jeu_retrospectif.csv` ;
- EF-14 (3 facteurs SHAP par prévision), prévu en US18.

Option recommandée : regrouper MET-02 et VAL-05 avec US16, et suivre chaque soir le taux de P1 couvertes par rapport au seuil de 70 % (CdC §13.3).

**Questions pour Saliou** (une phrase suffit pour chacune) :
1. Ajoute-t-on la référence département × culture (avec repli) dès US16 (point 1) ?
2. Quand tranches-tu le LLM (local ou Gemini) avec l'enseignant (point 2) ?
3. Pour les agrégats de production, quelle prévision utiliser : q50 sommé, moyenne des quantiles ou Ridge (point 3) ?
4. Regroupe-t-on MET-02 et VAL-05 avec US16 (point 5) ?
5. Valides-tu le tableau d'avancement « À VALIDER » de `docs/plan_calendrier_09-11.md` ?
