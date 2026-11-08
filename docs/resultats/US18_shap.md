# US18 — Explication des prévisions (SHAP) et faisabilité sur le GRU

> Produit le 27/10/2026 par `python scripts/run_shap.py` (Docker, commit `11d6741`, manifeste `a01ff80a…2058` IDENTIQUE). Paramètres : toutes les lignes de test, 100 permutations, fond de 100 lignes.
> - Protocole S, 6 plis, soit 1 101 lignes de test.
> - **2025 (T) n'est ni utilisée, ni regardée** : le code la refuse (`explain.verifier_explicables`).
>
> Fichiers : `US18_importance_globale.csv`, `US18_contributions.csv` (une ligne par prévision et par modèle), `US18_exemple_top3.csv`, `US18_faisabilite.json`. Runs MLflow : tag `story = US18`.

## Méthode

- **Ce qui est expliqué** : la sortie **brute q50** du modèle (avant bornage à 0), **pas l'intervalle calibré**. La correction CQR est une constante ajoutée à q10 et à q90 dans chaque pli : elle n'a pas de contribution par variable. Les 3 facteurs expliquent donc la médiane, pas la largeur de l'intervalle.
- **LightGBM** (modèle d'arbres, exigé par le CdC §7.4 et INC-02) :
  - SHAP exact (`TreeExplainer`) sur le modèle q50 de chaque pli, ré-entraîné à l'identique d'US14 ;
  - les colonnes one-hot d'une même variable sont additionnées ;
  - additivité vérifiée : somme des SHAP + base = prédiction, à 5·10⁻¹⁵ près.
- **GRU** (modèle retenu par la règle, D-48 ; son explication est un **bonus** du CdC §7.4) :
  - valeurs de Shapley estimées par **permutations aléatoires**, avec un fond **tiré dans l'apprentissage du pli** (jamais dans le test) ;
  - joueurs : les 21 variables statiques, et les 7 décades de la séquence NDVI. Chaque décade forme un joueur `ndvi_seq_dk`, qui regroupe ses 3 canaux (NDVI, masque, nuage) ;
  - additivité vérifiée à 1,2·10⁻⁷ près (précision float32).
- **Contrôles de la méthode** :
  - **même estimateur appliqué à LightGBM** : corrélation de rang avec TreeSHAP exact = **0,997**. L'estimateur retrouve donc le classement exact quand celui-ci est connu ;
  - **stabilité sur le GRU** (20 lignes par pli, deux graines) : corrélation des contributions = **0,986**, écart absolu moyen = 0,0044 t/ha ;
  - **reproductibilité** : la même graine donne les mêmes valeurs (test).
- **Variables interdites** : département, région, coopérative, identifiants, année, `ndvi_max_d7` et `decade_max_d7` sont absents des explications. Le code refuse de les expliquer (`explain.verifier_variables`, testé).

## Importance globale (|SHAP| moyen, en part du total, S, 6 plis)

| Variable | LightGBM TreeSHAP | LightGBM permutations (contrôle) | GRU permutations |
|---|---|---|---|
| culture | **0,401** | 0,406 | **0,181** |
| ndvi_pente_d1_d7 | 0,135 | 0,132 | 0,039 |
| ndvi_aire_d7 | 0,125 | 0,122 | 0,026 |
| engrais_kg_ha | 0,080 | 0,078 | 0,055 |
| ndvi_d7 | 0,073 | 0,071 | 0,075 |
| ndvi_pente_d5_d7 | 0,033 | 0,033 | 0,029 |
| type_sol | 0,032 | 0,032 | 0,031 |
| irrigation | 0,017 | 0,019 | 0,029 |
| semence_certifiee | 0,013 | 0,013 | 0,028 |
| variete | 0,013 | 0,013 | **0,166** |
| nb_decades_nuageuses_d1_7 | 0,001 | 0,002 | **0,055** |
| ndvi_seq_d1 … d7 (GRU seul) | — | — | 0,006 / 0,010 / 0,013 / 0,039 / 0,033 / 0,045 / 0,076 |

Les autres variables pèsent moins de 2 % chacune ; le tableau complet est dans `US18_importance_globale.csv`.

**Par groupe** (somme des parts) :

| Groupe | LightGBM | GRU |
|---|---|---|
| NDVI (résumés, plus la séquence pour le GRU) | 0,38 | 0,46 (dont séquence 0,22) |
| culture et variété | 0,41 | 0,36 |
| pratiques | 0,11 | 0,12 |
| autres variables de parcelle | 0,09 | 0,07 |

## Cohérence entre le GRU et LightGBM

- **Corrélation de rang (Spearman)** sur les 21 variables communes : **0,59**. L'écart est rapporté tel quel.
- La plus grande part de l'écart vient de **culture et variété**. Chacune des 13 variétés n'appartient qu'à une seule culture. Le GRU partage donc l'effet entre les deux variables : la corrélation de leurs contributions vaut 0,91 pour le GRU, contre 0,32 pour LightGBM. Les arbres attribuent presque tout à `culture`. Au niveau du groupe « culture et variété », les deux modèles sont proches (0,41 et 0,36).
- Le GRU répartit aussi le NDVI de fin de période entre la variable statique `ndvi_d7` et le joueur de séquence `ndvi_seq_d7`, qui portent presque la même information. Dans **50 %** des prévisions, leurs contributions sont de **signes opposés** (corrélation −0,10).
- **Sens agronomique** (corrélation de rang entre la valeur d'une variable et sa contribution, pour LightGBM puis le GRU) :
  - engrais : +0,89 et +0,95 ;
  - ndvi_d7 : +0,79 et +0,97 ;
  - aire NDVI : +0,91 et +0,92 ;
  - semence certifiée : +0,86 et +0,86 ;
  - irrigation : +0,42 et +0,42 ;
  - jour de semis : −0,53 et −0,92 (semis tardif → baisse).

  Ces sens sont cohérents avec l'agronomie. Un point est à discuter : **plus de décades nuageuses → prévision plus haute** pour le GRU (+0,94, part de 5,5 %). Les nuages peuvent accompagner une saison pluvieuse, mais c'est aussi une variable de qualité des images. LightGBM ne l'utilise presque pas (0,1 %).

## Une prévision expliquée (OBS00281, Arachide, pli 1, rendement observé 1,469 t/ha)

| Rang | GRU | LightGBM |
|---|---|---|
| 1 | ndvi_seq_d7 : +0,207 (hausse) | ndvi_pente_d5_d7 = 0,015 : +0,144 (hausse) |
| 2 | engrais_kg_ha = 200,5 : +0,101 (hausse) | ndvi_pente_d1_d7 = 0,063 : −0,097 (baisse) |
| 3 | ndvi_d7 = 0,404 : −0,093 (baisse) | engrais_kg_ha = 200,5 : +0,086 (hausse) |

L'exemple montre la limite décrite plus haut : pour le GRU, `ndvi_seq_d7` pousse vers le haut tandis que `ndvi_d7` pousse vers le bas. Montré à un utilisateur, ce n'est pas lisible.

## Temps mesurés (CPU, Docker, ce poste)

| | Par explication | Total |
|---|---|---|
| LightGBM TreeSHAP | **0,6 ms** par ligne | 0,6 s pour les 1 101 lignes |
| GRU, 100 permutations, fond de 100 | **0,041 s** par ligne (de 0,038 à 0,045 selon le pli) | 45 s pour les 1 101 lignes |
| Ré-entraînement (réglage compris), pour mémoire | — | LightGBM 16 à 38 s par pli ; GRU 35 à 67 s par pli |

La durée totale du calcul est de **7 minutes**, bien sous la limite d'environ 40 minutes de la consigne : aucune réduction n'a été nécessaire.

## Verdict de faisabilité

**(a) Faisable pour le GRU en un temps acceptable pour l'assistant** : 0,04 s par explication, soit environ 0,5 % du budget de 8 s d'ENF-02. Le GRU n'a donc pas besoin d'être précalculé ni remplacé par LightGBM pour l'explication.

Réserves, à trancher par Saliou avant l'API (US21) :
1. L'explication du GRU est une **estimation** (stochastique ; stabilité 0,986), pas un calcul exact comme TreeSHAP.
2. Telle quelle, elle **sépare** des variables très liées (culture et variété ; `ndvi_d7` et `ndvi_seq_d7`), ce qui donne des « 3 facteurs » parfois contradictoires. Le remède proposé — **non appliqué**, il n'a été ni demandé ni préenregistré — est de regrouper ces variables en un seul joueur (par exemple « culture et variété », « NDVI de fin de période »). Le calcul se ferait au même coût.
3. Exigence du CdC : **SHAP sur le modèle d'arbres** reste exigé (INC-02). Il est fait sur LightGBM, quel que soit le modèle retenu.
