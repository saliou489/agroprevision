# Préenregistrement de la règle de choix du modèle final (US17, AGRO-31)

> Rédigé le 27/10/2026 (consigne 10, étape B), **avant tout code et tout résultat de calibration (US17)** et avant toute exécution du GRU sur ST. Son empreinte SHA-256 est consignée dans `docs/protocoles/addendum_empreintes.md`.
> **Statut** : règle PROPOSÉE par la session de vérification et validée par Saliou (consigne 10). Elle est **figée dès le commit** : aucun critère, seuil, pondération ou ordre ne sera modifié après coup. Un point non tranché est listé à la fin, avec l'option prudente appliquée en attendant.
> 2025 (protocole T) n'intervient dans aucune étape du choix. `preenregistrement.md`, `preenregistrement_calibration.md` et le manifeste `partitions.csv` (`a01ff80a…2058`) ne sont pas modifiés.

## 1. Ce qui était déjà connu au moment de rédiger cette règle (transparence)

Cette règle n'est **pas aveugle** pour Ridge et LightGBM. Leurs RMSE hors pli regroupés sur S, D et ST étaient déjà publiés (`docs/resultats/US16_comparaison.md`, commit `8aff15c`) :

| | S | D | ST |
|---|---|---|---|
| Ridge | 0,2601 | 0,2663 | 0,3355 |
| LightGBM | 0,2568 | 0,1942 | 0,3701 |
| GRU | 0,2554 | 0,2199 | non évalué |

Ce qui était inconnu à la rédaction : le RMSE du GRU sur ST, et toutes les couvertures calibrées (US17).

## 2. Candidats

- **Ridge, LightGBM quantile et GRU.**
- Un candidat doit avoir été évalué sur **S, D et ST**, avec les mêmes lignes de test que les autres (manifeste) et la même configuration de variables (« tout » à d7).
- **GRU** : il n'est candidat que s'il est évalué sur ST. S'il faut l'y évaluer et qu'une exécution ST dépasse environ 40 minutes, on l'arrête, on réduit la grille et on le dit. À défaut d'évaluation ST, le GRU est comparé et rapporté, mais il n'est pas candidat.
- **Ridge** : il ne produit pas de quantiles, et `preenregistrement_calibration.md` ne prévoit aucun intervalle pour lui. Il n'a donc **pas d'intervalle calibré** et ne peut pas satisfaire la contrainte du §3. **Ridge n'est pas candidat pour l'assistant** (qui doit afficher un intervalle, EF-13). Il reste la **référence de comparaison** et figure dans le classement à titre d'information.

## 3. Éligibilité (contrainte de couverture, après calibration US17)

Un candidat n'est **éligible** que si sa **couverture calibrée sur S** est **≥ 0,75**. La couverture est mesurée sur l'ensemble des prédictions hors pli de S regroupées, avec l'intervalle calibré selon `preenregistrement_calibration.md`. Le seuil de 0,75 est fixé ici et ne change pas.

## 4. Critère principal : rang moyen

1. Pour chaque protocole S, D et ST, on classe les candidats **éligibles** par **RMSE hors pli regroupé** de la prévision centrale (q50 pour LightGBM et GRU), du meilleur (rang 1) au moins bon.
2. On fait la moyenne des trois rangs. Le **meilleur rang moyen** (le plus petit) est retenu.
3. **Égalité de rang moyen** : on retient le modèle le plus simple, selon l'ordre Ridge < LightGBM < GRU.
4. Pas de pondération, pas de seuil décidé après coup, pas d'autre métrique en cas d'égalité.
5. Les RMSE sont lus avec 4 décimales, comme dans `US16_comparaison.csv`. Deux RMSE égaux à 4 décimales partagent le même rang (rang moyen des ex aequo).

À titre d'information, on publie aussi le classement de tous les modèles, Ridge compris.

## 5. Cas limites

- **Un seul candidat éligible** : il est retenu.
- **Aucun candidat éligible** (option prudente) : on retient le candidat qui a le meilleur rang moyen parmi ceux qui ont un intervalle calibré, et on **déclare** la non-conformité de la couverture (MET-05 et OS4) dans le rapport. On n'élargit pas l'intervalle après coup.

## 6. Utilisation de T (2025)

- Le modèle retenu **et la référence par culture** sont évalués sur 2025 **une seule fois**, à l'évaluation finale. Elle est prévue au calendrier après US17, US18 et un essai à blanc complet sur S.
- Le choix ne dépend d'**aucune** valeur lue sur T. Il est consigné dans un fichier commité **avant** l'exécution de T.

## 7. Point non tranché (option prudente appliquée)

1. **Ordre éligibilité puis rang** : on classe uniquement les candidats éligibles, et non les trois modèles avant de filtrer. Option prudente : le filtre d'abord. Sinon, un modèle non éligible pourrait changer les rangs des autres.
