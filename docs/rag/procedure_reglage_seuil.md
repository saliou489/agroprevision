# Procédure de réglage du seuil de refus (écrite le 02/11/2026, consigne 21, AVANT tout résultat)

> **Cette procédure n'a pas été exécutée.** Elle est écrite avant toute évaluation des 20 questions de référence, pour que la règle de choix ne dépende pas des résultats. Une fois appliquée, le seuil est figé : il n'est plus modifié (règle d'or, `docs/rag/questions_reference_lisez_moi.md`).

## Ce qui est réglé

`SEUIL_PROVISOIRE` (`src/agroprevision/rag/index.py`, 0,80 aujourd'hui) est la similarité cosinus minimale du **meilleur** passage retrouvé. En dessous, l'assistant refuse **sans appeler le LLM**. Ce seuil ne concerne que la recherche : le refus par le LLM (« Je ne sais pas d'après les documents disponibles ») reste un second filet, qui n'est pas réglé ici.

## Sortie utilisée

Le score du meilleur passage de la **première** recherche de chaque question passée par la chaîne. Il est lu dans `artefacts/evaluation_reference/<série>/resultats.json` (`passages_retrouves[0][0].score`), après une exécution de `scripts/evaluer_questions_reference.py`. Ce score ne dépend pas du LLM : il peut être recalculé hors ligne, sans aucun appel, pour toute valeur de seuil.

## Groupes de questions, fixés à l'avance

- **À ne jamais refuser** (groupe N, 15 questions) : `a_refuser = non` (Q01 à Q09, Q13, Q14, Q16 à Q18) et Q20 (`partiel` : la question est légitime, seule une partie de la réponse est piégée).
- **À refuser par le seuil** (groupe R, 2 questions) : Q10 et Q11, les questions sans document attendu qui passent par la chaîne.
- **Hors du réglage** : Q12 (le document S09 existe ; le refus de la dose relève du LLM), Q15 et Q19 (agent : le seuil ne s'applique pas à leur refus).

## Valeurs essayées

De 0,70 à 0,95 par pas de 0,01 (26 valeurs). Pour chacune, le tableau donne le nombre de questions du groupe N refusées (faux refus) et du groupe R refusées (refus corrects).

## Règle de choix (écrite avant de voir les scores)

1. Priorité absolue : **aucun faux refus** sur le groupe N. Un seuil qui refuse une question légitime est écarté.
2. Parmi les seuils restants, prendre celui qui refuse le **plus** de questions du groupe R.
3. À égalité, prendre le **milieu** de l'intervalle des seuils ex aequo, arrondi au centième inférieur. Cela laisse une marge des deux côtés plutôt que de coller à une question.
4. Si **aucun** seuil de la grille ne refuse Q10 ou Q11 sans faux refus (les scores se chevauchent), le seuil retenu est le plus grand qui ne fait aucun faux refus, moins 0,02. **Le rapport dit alors clairement que le seuil ne sépare pas** et que le refus repose sur le LLM (c'était déjà le cas à la consigne 14 : 0,85 contre 0,80).
5. Le tableau complet est publié, quelle que soit l'issue, avec la valeur choisie et la règle appliquée.

## Limite (honnête)

- **20 questions, dont 2 seulement dans le groupe R** : le seuil est réglé sur très peu de points. Le taux de refus correct mesuré sur ces mêmes questions sera **optimiste**, puisqu'elles ont servi au réglage. Il n'existe pas de jeu indépendant pour le confirmer.
- Les 5 questions de la recette (essai de fumée) ne doivent **pas** servir au réglage. Elles peuvent seulement donner une vérification à l'aveugle, sur 1 question hors corpus (F5), ce qui est très peu.
- Un changement d'index (réindexation, exclusion de passages de S12, nouveau document) change les scores. Le réglage n'est alors plus valable, et la procédure est à refaire **une fois**, avec la même règle.
