# Rapport d'exécution — consigne 11 (push, décisions, US18 SHAP, US19 ablation)

> Exécutée les 27 et 28/10/2026 sur la branche `AGRO-32-US18-shap`, créée depuis `AGRO-31-US17-calibration`. Cette branche n'est **pas poussée**. Le seul push est celui de l'étape A, autorisé par la consigne. Aucune pull request n'a été ouverte. 2025 (T) n'est ni utilisée ni regardée. Le manifeste est IDENTIQUE à chaque contrôle.

## Étape A — push des 3 branches (autorisation de Saliou du 27/10)

`git push -u origin <branche>` pour les 3 branches, sans `--force` (sortie réelle, abrégée) :

```
=== push AGRO-29-US15-gru
 * [new branch]      AGRO-29-US15-gru -> AGRO-29-US15-gru
branch 'AGRO-29-US15-gru' set up to track 'origin/AGRO-29-US15-gru'.
=== push AGRO-30-US16-comparaison
 * [new branch]      AGRO-30-US16-comparaison -> AGRO-30-US16-comparaison
branch 'AGRO-30-US16-comparaison' set up to track 'origin/AGRO-30-US16-comparaison'.
=== push AGRO-31-US17-calibration
 * [new branch]      AGRO-31-US17-calibration -> AGRO-31-US17-calibration
branch 'AGRO-31-US17-calibration' set up to track 'origin/AGRO-31-US17-calibration'.
```

GitHub a proposé un lien « Create a pull request » pour chaque branche : **aucune pull request n'a été ouverte**.

Après `git fetch origin`, `git log origin/<branche>..<branche> --oneline` est **vide** pour les 3 branches (0 ligne). Les têtes locales et distantes sont identiques :

```
AGRO-29-US15-gru local dce37bd / origin dce37bd
AGRO-30-US16-comparaison local d15eee3 / origin d15eee3
AGRO-31-US17-calibration local 09fadad / origin 09fadad
Switched to a new branch 'AGRO-32-US18-shap'
```

(Une première commande de comparaison a échoué sur `git rev-parse --short a b`, qui n'accepte qu'une révision avec `--short`. Elle a été relancée révision par révision : c'est la sortie ci-dessus.)

## Étape B — décisions (commit `a922474`)

- `docs/decisions_et_ambiguities.md` :
  - **D-48** : GRU retenu, confirmé **sous condition** que SHAP soit faisable sur le GRU. Les 5 limites sont écrites : marge de 0,0014 t/ha sur S, LightGBM meilleur sous D (0,194 contre 0,220), le rang ignore l'ampleur des écarts, Ridge exclu, RMSE de Ridge et de LightGBM connus avant la règle ;
  - **D-49** : GRU sur S, D et ST ;
  - **D-50** : `date_publication` validée ;
  - **D-51** : conception RAG.
- `docs/rag/conception.md` : embedding local `multilingual-e5-small` ; passages d'environ 300 à 500 mots avec recouvrement, par section ; citation = titre, page, URL, 3 passages au plus ; refus = seuil (réglé sur les 20 questions de référence, jamais sur les 5 de la recette) **et** consigne au LLM ; mode hors ligne minimal. Chaque point est marqué « à valider par mesure », et aucun chiffre n'est présenté comme établi.
- `CLAUDE.md` : une ligne pour D-48 à D-51.

## Étape C — US18 SHAP (commits `11d6741`, `8e77019`)

- **Code** : `src/agroprevision/explain.py`. `QuantilesGRU.sortie_brute` est ajouté, sans changer `predict`.
  - LightGBM : TreeExplainer sur le modèle q50, avec les colonnes one-hot regroupées par variable brute.
  - GRU : Shapley par permutations ; le fond est tiré dans l'**apprentissage** du pli, et un garde-fou refuse un fond pris dans le test. Joueurs : 21 variables statiques et 7 décades `ndvi_seq_dk`.
  - Fonctions `top_k` et `importance_globale` ; refus de 2025 et des variables interdites.
- **Script** : `scripts/run_shap.py`, sur S (6 plis, 1 101 lignes de test), avec toutes les lignes, 100 permutations et un fond de 100 lignes. Durée totale : **7 minutes** (417 s). Un essai sur un pli a d'abord révélé une collision de noms entre la variable statique `ndvi_d7` et le joueur de séquence de la décade 7 ; elle a été corrigée en `ndvi_seq_d7`.
- **Sorties réelles** (extrait) :

```
pli 1 : LightGBM 179 lignes en 0.06 s (ajustement 38 s) ; GRU 179 lignes en 7.7 s, soit 0.04 s par explication (ajustement 67 s) ; additivité 2.7e-15 / 2.4e-09
...
pli 6 : LightGBM 178 lignes en 0.06 s (ajustement 16 s) ; GRU 178 lignes en 7.9 s, soit 0.04 s par explication (ajustement 39 s) ; additivité 3.6e-15 / 2.4e-09
"stabilite_gru_correlation_contributions_deux_graines": 0.986,
"spearman_gru_lgbm_variables_communes": 0.5948,   (21 variables communes)
"spearman_controle_permutations_treeshap": 0.9974
```

- **Importance globale** :
  - LightGBM : culture 0,40, ndvi_pente_d1_d7 0,13, ndvi_aire_d7 0,13, engrais 0,08, ndvi_d7 0,07 ;
  - GRU : culture 0,18, variété 0,17, ndvi_seq_d7 0,08, ndvi_d7 0,07, engrais 0,06.
  - Variables interdites : aucune.
- **Calibration et SHAP** : SHAP explique la sortie brute q50, pas l'intervalle calibré (écrit dans `US18_shap.md` et dans le module).
- **Verdict : (a) faisable pour le GRU en un temps acceptable pour l'assistant** : 0,041 s par explication, contre 0,6 ms pour TreeSHAP. Le modèle retenu n'est pas changé. Réserves : voir les observations 3 et 4.
- **Tests** (`tests/test_explain.py`, 7) :
  - `top_k` sur un cas fait à la main ;
  - Shapley exact sur un modèle linéaire avec un joueur groupé ;
  - additivité ;
  - reproductibilité (même graine, mêmes valeurs ; autre graine, autres valeurs) ;
  - refus de 2025 ;
  - variables interdites ;
  - TreeSHAP additif et regroupé.

## Étape D — US19 ablation (commits `c347dc5`, `6aeaf3b`, `d1ff230`, `ad99a6a`, `164b0ec`, `b77d7d9`)

- **Exigence relue** : le CdC §7.4 et le backlog US19 demandent **3 configurations** (« NDVI seul, climat et pratiques seuls, tout ensemble »). C'est **différent** de la consigne, qui demande de retirer un groupe à la fois. Les deux sont faits : les 3 configurations du CdC sont l'exigence, les retraits sont un complément, et l'écart est écrit dans le préenregistrement. Autre écart : **aucun climat n'existe à d7**. « climat et pratiques » vaut donc « culture + pratiques », et le groupe « météo hors saison » cité par la consigne n'existe pas.
- **Préenregistrement** commité seul, avant tout code d'ablation (`c347dc5`, SHA `b3a2ed8e914c86639dcba6e1567bbfeb1237c7c92147bab5227646714cf9be94`, dans `addendum_empreintes.md`).
- **Code** : `dataset.configurations_ablation` et `variables_sans`, `scripts/run_ablation.py`. Tests (`tests/test_ablation.py`, 7) : retirer un groupe retire ses seules colonnes, et rien d'autre ; groupes non retirables ou absents ; configurations préenregistrées sans variable interdite ; refus de T.
- **Exécution** :
  - S et D en 27,0 min, sous le seuil de 35 min : **ST fait** ; total **42,7 min** ;
  - un **premier passage de 41 min** a échoué au résumé (`round(NaN)`) avant d'écrire les prédictions. Le script a été corrigé (prédictions écrites avant le résumé, résumé vérifié à sec sur des données factices), puis relancé ;
  - les RMSE des 24 exécutions sont identiques entre les deux passages (`diff` vide) ;
  - MLflow contient deux séries de runs US19 ; la seconde fait foi.
- **Résultats** (`docs/resultats/US19_ablation.md`), Δ par rapport à « tout », avec IC 95 % apparié par parcelle :
  - **sans NDVI**, LightGBM : **+29 %** sur S, **+76 %** sur D, **+18 %** sur ST, tous nets ;
  - **culture + pratiques** : +34 %, +89 % et +22 % ;
  - **sans pratiques (D-43)** : +3,3 % pour LightGBM et +4,1 % pour le GRU sur S, nets ; non distinguables sur D et ST ;
  - **sans parcelle** : non distinguable sur S ; le retrait **améliore** LightGBM sur D (−7,5 %) et ST (−8,6 %), et le GRU sur D (−4,5 %) ;
  - **NDVI seul** : GRU sur D −12,2 % (améliore) ; LightGBM non distinguable sur S et D.

## Étape E — matrice, calendrier, Jira (commit `cf4659c`)

- **Matrice** (générateur) :
  - **INC-02 conforme** : TreeExplainer sur le modèle médian, importance globale, 3 facteurs ;
  - **INC-03 conforme** : ablation préenregistrée, avec les 3 configurations du CdC ;
  - **EF-14 partiellement conforme** : les facteurs ne sont pas encore servis par l'API (US21) ;
  - OS2 et EF-11 (GRU sur S, D et ST) : commentaires mis à jour.
- **24 P1 conformes / 144 (16,7 %)**, 22 partiellement conformes ; il en manque 77 pour atteindre le seuil d'environ 101. La ligne est ajoutée au suivi P1 du calendrier, où US18 et US19 sont marquées comme faites.
- **Statuts Jira à changer (par toi)** :
  - US18 (AGRO-32) : « En cours » jusqu'au service par l'API (US21), puisque le critère « servis par l'API » n'est pas atteint ;
  - US19 (AGRO-34) : « Terminé » après ta revue (reste à reprendre dans L4) ;
  - US15 à US17 (AGRO-29 à 31), poussées : « Terminé » après ta revue.

## Fin : sorties finales

`git status -sb` : `## AGRO-32-US18-shap`. Le seul fichier non suivi est la consigne 11, commitée avec ce rapport.

`git log --oneline -15` (avant le commit du rapport) :

```
b77d7d9 AGRO-34 US19: test du groupe retirable absent à une date
cf4659c AGRO-32 US18: matrice (EF-14, INC-02, INC-03, OS2, EF-11) et calendrier
164b0ec AGRO-34 US19: résultats de l'ablation
ad99a6a AGRO-34 US19: ligne de docstring trop longue (ruff E501)
d1ff230 AGRO-34 US19: ablation, prédictions écrites avant le résumé
6aeaf3b AGRO-34 US19: code de l'ablation préenregistrée
c347dc5 AGRO-34 US19: préenregistrement de l'ablation
8e77019 AGRO-32 US18: résultats SHAP et verdict de faisabilité sur le GRU
11d6741 AGRO-32 US18: SHAP exact (LightGBM) et Shapley par permutations (GRU)
a922474 AGRO-32 US18: décisions D-48 et suivantes, conception RAG
09fadad AGRO-31 US17: consigne 10 et rapport d'exécution
98e95be AGRO-43 US30: matrice et seuil P1 mis à jour (consigne 10 : INC-01, MET-05, EF-13, MOD-04, COR)
07b6e14 AGRO-23 US20: squelette du corpus RAG
33b6578 AGRO-31 US17: résultats de la calibration conforme et du choix du modèle (T non utilisé)
244b47c AGRO-31 US17: script de calibration et application mécanique de la règle de choix
```

Contrôle complet avec couverture (`--cov=src`, chaîné avec `&&`), code 0 :

```
src/agroprevision/dataset.py                       50      1    98%   88
src/agroprevision/explain.py                       70      0   100%
src/agroprevision/models/gru.py                    95      0   100%
TOTAL                                             961     13    99%
176 passed in 181.34s (0:03:01)
All checks passed!
Success: no issues found in 19 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

**Fuites** : aucune n'a été trouvée.
- SHAP : le fond vient de l'apprentissage du pli (garde-fou), les lignes expliquées sont celles du test, et 2025 est refusée.
- Ablation : même `evaluer` qu'US17 (réglage interne, CQR interne) ; seules les colonnes changent, ce qui est testé.

## Observations et questions

1. **L'ablation suggère que « tout » n'est pas la meilleure configuration hors du domaine d'apprentissage** (`US19_ablation.csv`). Retirer les variables de parcelle améliore LightGBM sur D (−7,5 %) et sur ST (−8,6 %), et le GRU « NDVI seul » fait mieux que le GRU complet sur D (−12,2 %).
   - **Pourquoi c'est un problème** : la prévision est jugée sur une année jamais vue (T). Des variables locales (coordonnées, sol, variété) semblent apprendre des particularités qui ne se transfèrent pas. Mais le préenregistrement (§7.6) interdit de changer le modèle après coup, et la règle de choix a été appliquée sur « tout ».
   - **Option recommandée** : garder « tout » pour T, sans rien changer, et écrire ce constat dans L4 comme une limite. Changer de configuration demanderait une **nouvelle règle préenregistrée**, appliquée sans regarder T. À toi de décider avant le 02/11.
2. **Un commit a été fait alors que le contrôle était rouge** (`d1ff230`). Ruff échouait (E501, une ligne de docstring trop longue), mais ma commande enchaînait le commit sur `grep` et non sur le code de sortie du contrôle.
   - **Pourquoi c'est un problème** : c'est contraire à la règle 1 de `CLAUDE.md`.
   - **Ce qui a été fait** : correction dans un nouveau commit (`ad99a6a`), avec un message qui explique l'écart ; rien n'a été amendé ni réécrit. Depuis, chaque commit est enchaîné sur le contrôle avec `&&` (`... --verifier' > log && git commit`). Une exception : `cf4659c` (matrice) a suivi `164b0ec` dans la même commande, sans être lui-même enchaîné. Le contrôle, vert, avait été lancé avec ses fichiers déjà présents.
3. **Les « 3 facteurs » du GRU sont parfois contradictoires** (`US18_shap.md`). Le GRU partage l'effet entre des variables liées :
   - culture et variété : chaque variété n'appartient qu'à une culture, et leurs contributions sont corrélées à 0,91 ;
   - `ndvi_d7` et `ndvi_seq_d7` : leurs contributions sont de **signes opposés dans 50 %** des prévisions. Dans l'exemple OBS00281, l'une est à +0,21 et l'autre à −0,09.

   **Pourquoi c'est un problème** : montré à un agronome, « le NDVI de fin de période fait monter **et** baisser la prévision » n'est pas lisible (EF-14 : « nom lisible, sens »).

   **Option recommandée** : avant l'API (US21), regrouper ces variables en un seul joueur (« culture et variété », « NDVI de fin de période »), au même coût. Ce n'est pas fait : ce n'était ni demandé ni préenregistré.
4. **D-48 : la condition est remplie, mais avec une réserve** (`US18_faisabilite.json`). L'explication du GRU prend 0,041 s, soit environ 0,5 % du budget de 8 s : verdict (a). Mais c'est une estimation (stabilité 0,986), et l'accord avec LightGBM est moyen (Spearman 0,59). Le CdC exige de toute façon SHAP sur le modèle d'arbres (INC-02) : c'est fait sur LightGBM.
   - **Option recommandée** : confirmer définitivement le GRU, et servir dans l'API son explication par permutations, avec les regroupements du point 3.
5. **Le seuil des P1 et l'essai à blanc du 01/11 sont à risque** (`docs/plan_calendrier_09-11.md`). On est à 24 P1 conformes sur 144, avec 77 à trouver en 9 jours ; le flux B (RAG) est bloqué tant que le corpus est vide (COR-01 à COR-03).
   - Pour l'essai à blanc complet, les briques « modèle, calibration, SHAP » existent et s'exécutent en environ 15 minutes. En revanche, il n'existe **ni script d'entraînement final** (sur 2022-2024 entier, avec Q calibré), **ni API** (US21). Il faut les écrire le 31/10 au plus tard.
   - **Option recommandée** : une consigne dédiée à « entraînement final et chaîne de prévision » avant US21. Le corpus doit être fourni en priorité.

## Questions pour Saliou

1. Pour T, gardes-tu la configuration « tout » ? C'est l'option recommandée, la limite étant écrite dans L4.
2. Confirmes-tu définitivement le GRU, maintenant que SHAP est faisable (verdict a) ?
3. Peut-on regrouper « culture et variété » et « NDVI de fin de période » dans l'explication servie par l'API ?
4. Quand fournis-tu les documents du corpus RAG ?
