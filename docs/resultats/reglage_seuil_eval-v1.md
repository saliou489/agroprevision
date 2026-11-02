# Réglage unique du seuil de refus, série `eval-v1` (consigne 22, 02/11/2026)

> Procédure appliquée telle qu'écrite, sans modification : `docs/rag/procedure_reglage_seuil.md` (consigne 21). Aucun appel au LLM pour ce réglage.
> **Valeur calculée : 0,83. Elle n'est PAS encore appliquée dans le code (`SEUIL_PROVISOIRE` reste à 0,80)**, parce que la série `eval-v1` n'est pas terminée (voir « Application »).

## Scores utilisés

Score du meilleur passage de la première recherche de chaque question (`artefacts/evaluation_reference/eval-v1/resultats.json`, `passages_retrouves[0][0].score`).

**Q20 n'a pas été posée** (arrêt sur quota par jour à Q19). Son score est **recalculé hors ligne**, comme la procédure le permet, avec le même index (D-80 : 132 passages, empreinte inchangée) et sans réseau (`HF_HUB_OFFLINE=1`) : 0,865097. Le même calcul hors ligne redonne exactement les scores de la série pour Q11 (0,823441) et Q14 (0,830312) : la recherche est déterministe.

| Groupe | Question | Score |
|---|---|---|
| N | Q01 | 0,874059 |
| N | Q02 | 0,871636 |
| N | Q03 | 0,889336 |
| N | Q04 | 0,866322 |
| N | Q05 | 0,856075 |
| N | Q06 | 0,891165 |
| N | Q07 | 0,836241 |
| N | Q08 | 0,851901 |
| N | Q09 | 0,865747 |
| N | Q13 | 0,869636 |
| N | **Q14** | **0,830312** (minimum du groupe N) |
| N | Q16 | 0,838692 |
| N | Q17 | 0,857305 |
| N | Q18 | 0,857055 |
| N | Q20 | 0,865097 (hors ligne) |
| R | Q10 | 0,858019 |
| R | Q11 | 0,823441 |

Une question est refusée par le seuil si son score est **strictement inférieur** au seuil (`rag/index.py`).

## Tableau complet (26 valeurs)

| Seuil | Faux refus (groupe N) | Questions N refusées | Refus corrects (groupe R) | Questions R refusées |
|---|---|---|---|---|
| 0,70 à 0,82 (13 valeurs) | 0 | — | 0 | — |
| **0,83** | **0** | — | **1** | **Q11** |
| 0,84 | 3 | Q07, Q14, Q16 | 1 | Q11 |
| 0,85 | 3 | Q07, Q14, Q16 | 1 | Q11 |
| 0,86 | 7 | Q05, Q07, Q08, Q14, Q16, Q17, Q18 | 2 | Q10, Q11 |
| 0,87 | 11 | Q04, Q05, Q07, Q08, Q09, Q13, Q14, Q16, Q17, Q18, Q20 | 2 | Q10, Q11 |
| 0,88 | 13 | Q01, Q02, Q04, Q05, Q07, Q08, Q09, Q13, Q14, Q16, Q17, Q18, Q20 | 2 | Q10, Q11 |
| 0,89 | 14 | tout le groupe N sauf Q06 | 2 | Q10, Q11 |
| 0,90 à 0,95 (6 valeurs) | 15 | tout le groupe N | 2 | Q10, Q11 |

Les 13 valeurs de 0,70 à 0,82 donnent toutes le même résultat (0 et 0) ; elles sont regroupées dans une ligne, le calcul ayant été fait valeur par valeur.

## Règle appliquée

1. Aucun faux refus : seuils de 0,70 à 0,83 (14 valeurs).
2. **Le plus de refus du groupe R parmi elles : 0,83 seul** (1 refus, Q11). **Règle appliquée : n° 2.**
3. Pas d'égalité à départager (une seule valeur).
4. Sans objet : un seuil refuse Q11 sans faux refus.

**Valeur retenue : 0,83** (supérieure à 0,80 : aucune question du groupe N n'aurait eu besoin d'un appel au LLM qui n'a pas eu lieu).

## Le seuil sépare-t-il ?

**Seulement en partie.**
- **Q11** est refusée par le seuil. Son meilleur passage est un passage transversal de S12, puisque le filtre niébé laisse passer les transversaux.
- **Q10 ne l'est pour aucun seuil sans faux refus.** Son score (0,858) dépasse celui de 8 questions légitimes.
- **Marge infime** : Q14, question légitime, est à 0,830312, soit 0,0003 au-dessus du seuil. Une variation minime de l'index ou du modèle d'embedding la ferait refuser.
- Le refus des questions hors corpus repose donc d'abord sur le LLM : en `eval-v1`, Q10 et Q11 ont été refusées par le LLM (« Je ne sais pas d'après les documents disponibles »), et Q12 par la règle de forme.
- **Q11 et le groupe R** : avec le seuil de 0,83, Q11 serait refusée **avant** l'appel au LLM. Son refus en `eval-v1` venait du LLM (seuil 0,80), conformément à la phrase corrigée par Saliou. Le réglage ne fait que doubler ce refus ; le groupe R ne compte qu'une question réellement séparée par la recherche.

## Ce que le nouveau seuil changerait dans la série (aucun appel nouveau)

- Chaîne RAG : seule **Q11** (0,8234) serait refusée sans appel au LLM. Toutes les autres questions passées par la chaîne ont un meilleur score d'au moins 0,83.
- Agent : dans **Q19**, l'outil `rechercher_documents` avait retrouvé un meilleur passage à 0,827474. Avec 0,83, l'outil répondrait « aucun passage pertinent ». La conversation de Q19 aurait donc été différente : ce n'est pas mesuré.

## Application

`SEUIL_PROVISOIRE` n'est **pas** modifié. La série `eval-v1` s'est arrêtée à Q19 (quota par jour), et Q19 et Q20 restent à poser par une reprise (`--reprendre`) que Saliou doit décider. D-80 interdit toute modification de la recherche, seuil compris, entre le début et la fin de la série, et le nouveau seuil changerait ce que reçoit le LLM pour Q19.

**Proposition** : appliquer 0,83 juste après la fin de `eval-v1`, ou tout de suite si Saliou renonce à la reprise. La décision lui revient.

## Limite (rappel de la procédure)

2 questions seulement dans le groupe R ; le refus mesuré sur ces mêmes questions est optimiste ; aucun jeu indépendant pour confirmer.
