# US19 — Étude d'ablation (INC-03), préenregistrée

> Produit le 28/10/2026 par `python scripts/run_ablation.py` (Docker, commit `ad99a6a`, manifeste `a01ff80a…2058` IDENTIQUE).
> - Règle : `docs/protocoles/preenregistrement_ablation.md` (SHA `b3a2ed8e…be94`), commitée (`c347dc5`) **avant** tout code et tout calcul d'ablation.
> - **2025 (T) n'est ni utilisée, ni regardée.**
>
> Fichiers : `US19_ablation.csv`, `US19_ablation_par_culture.csv`, `US19_predictions_hors_pli.csv`. Runs MLflow : tag `story = US19`.

## Déroulement (écarts compris)

- **Durée** : S et D ont pris 27,0 min, sous le seuil de 35 min fixé par le préenregistrement : **ST a donc été fait**. Le total est de 42,7 min, sous la limite d'environ 60 min. Aucune réduction de périmètre n'a été nécessaire.
- **Premier passage** : il a échoué **après** les calculs, au moment du résumé (`round(NaN)` sur la durée de « tout », reprise d'US17). Le script a été corrigé pour écrire les prédictions avant le résumé (commits `d1ff230` et `ad99a6a`), puis relancé.
  - Les RMSE et couvertures des 24 exécutions sont **identiques** entre les deux passages, ce qui confirme la reproductibilité.
  - Conséquence : MLflow contient **deux séries de runs** `story = US19` ; la seconde fait foi.
- **« tout »** : repris d'US17, comme prévu au §4 du préenregistrement.
- **Libellé `+modifie`** dans le commit noté par le script : un fichier suivi par Git (`docs/sources/exigences.py`) était modifié, mais sans lien avec le calcul. Le script et les modules du calcul sont ceux du commit `ad99a6a`.
- **Climat** : aucune variable de climat n'existe à d7. La configuration « climat et pratiques seuls » du CdC vaut donc **culture + pratiques** (écart au libellé du CdC, annoncé au §2 du préenregistrement).
- **GRU** : non applicable sans la séquence NDVI (`sans_ndvi`, `climat_pratiques`). Pour le GRU, `n_variables` compte les variables statiques seulement ; la séquence s'y ajoute.

## Résultats : Δ = RMSE_config / RMSE_tout − 1, avec son intervalle à 95 % (bootstrap apparié par parcelle, 2 000 tirages)

Un Δ positif signifie que la configuration fait **moins bien** que le modèle complet.

### LightGBM

| Configuration | S | D | ST |
|---|---|---|---|
| tout (RMSE, t/ha) | 0,2568 | 0,1942 | 0,3701 |
| ndvi_seul (CdC) | +1,3 % [−1,6 ; +4,5] n.d. | −6,3 % [−14,5 ; +2,1] n.d. | **−3,8 %** [−6,5 ; −0,8] améliore |
| climat_pratiques (CdC) | **+34,0 %** [+24,8 ; +45,0] | **+88,6 %** [+71,1 ; +108,3] | **+22,0 %** [+15,0 ; +30,8] |
| sans_ndvi | **+29,4 %** [+21,0 ; +39,3] | **+75,7 %** [+59,8 ; +92,7] | **+18,5 %** [+11,3 ; +26,4] |
| sans_parcelle | −1,4 % [−3,6 ; +0,9] n.d. | **−7,5 %** [−13,1 ; −1,9] améliore | **−8,6 %** [−11,7 ; −5,1] améliore |
| sans_pratiques (D-43) | **+3,3 %** [+0,9 ; +6,0] | −6,9 % [−14,1 ; +0,1] n.d. | −1,0 % [−2,6 ; +0,8] n.d. |

### GRU

| Configuration | S | D | ST |
|---|---|---|---|
| tout (RMSE, t/ha) | 0,2554 | 0,2199 | 0,3514 |
| ndvi_seul (CdC) | **+6,7 %** [+3,3 ; +9,8] | **−12,2 %** [−19,0 ; −4,1] améliore | +2,6 % [−0,6 ; +5,8] n.d. |
| climat_pratiques, sans_ndvi | non applicable | non applicable | non applicable |
| sans_parcelle | +1,8 % [−0,6 ; +4,5] n.d. | **−4,5 %** [−7,5 ; −1,4] améliore | +0,1 % [−3,1 ; +3,2] n.d. |
| sans_pratiques (D-43) | **+4,1 %** [+1,3 ; +6,6] | +2,1 % [−2,2 ; +6,6] n.d. | +1,5 % [−1,3 ; +4,4] n.d. |

n.d. = effet non distinguable (l'intervalle contient 0). En gras : intervalle qui exclut 0.

### Couverture calibrée de [q10 ; q90] (descriptive, cible 0,80)

- **S** : de 0,799 à 0,814 dans toutes les configurations.
- **D** :
  - LightGBM de 0,746 (`climat_pratiques`) à 0,894 (`sans_parcelle`) ;
  - GRU de 0,765 à 0,815.
- **ST** : de 0,640 à 0,729, toujours sous la cible, comme en US17.
- Sans NDVI, l'intervalle s'élargit nettement : LightGBM sur S passe de 0,57 à 0,73 t/ha. Le détail est dans `US19_ablation.csv`.

## Gain de chaque groupe (exigence US19, lecture du §7.4)

- **NDVI** : c'est **le groupe décisif**. Le retirer dégrade LightGBM de +18 à +76 % selon le protocole, et le plus fortement sur l'année sèche D. Cela confirme OS2 : les variables NDVI apportent un gain mesuré.
- **Pratiques** (sensibilité D-43) : **apport net mais modeste sur S** (+3,3 % pour LightGBM, +4,1 % pour le GRU). Il n'est pas distinguable sur D ni sur ST. Le modèle ne repose donc pas sur ces variables, dont la disponibilité à d7 reste une hypothèse (D-43).
- **Parcelle** (variété, coordonnées, sol, surface, date de semis) : **aucun apport mesurable sur S**, et son **retrait améliore** le score hors de l'année ou de la zone d'apprentissage (LightGBM D −7,5 % et ST −8,6 % ; GRU D −4,5 %).
- **Configurations du CdC** :
  - « NDVI seul » est presque aussi bon que « tout » pour LightGBM, et meilleur que « tout » pour le GRU sous D (−12,2 %) ;
  - « culture + pratiques » est nettement moins bon partout (+22 à +89 %).

## Interprétation (5 lignes)

1. Le NDVI porte l'essentiel de l'information prédictive à d7 : sans lui, l'erreur augmente de 18 à 89 %. C'est cohérent avec SHAP (US18), où le groupe NDVI pèse 38 % pour LightGBM et 46 % pour le GRU.
2. Les pratiques apportent un petit gain sur S (3 à 4 %) et rien de mesurable ailleurs : la sensibilité à D-43 est **faible**.
3. Les variables de parcelle n'aident pas, et elles **nuisent** hors de l'année ou de la zone d'apprentissage. C'est le signe probable d'un apprentissage de particularités locales (coordonnées, sol, variété) qui ne se transfèrent pas.
4. Un modèle plus simple (NDVI seul, ou sans parcelle) fait aussi bien ou mieux que « tout » sous D et ST. Le préenregistrement (§7.6) interdit d'en tirer une décision après coup : la question est posée à Saliou.
5. La couverture calibrée reste proche de 0,80 sur S dans toutes les configurations ; l'ablation ne change pas le constat d'US17 (ST sous-couvert).
