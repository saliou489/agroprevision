# Questions de référence : mode d'emploi (consigne 21, 02/11/2026)

Fichier : `docs/rag/questions_reference.csv`. Saliou l'a écrit et validé question par question. La session de code ne reformule aucune question : un écart éventuel est signalé dans le rapport de consigne, et Saliou tranche.

## Règle d'or

**Le seuil de refus se règle UNE seule fois sur ces 20 questions. Ensuite, elles ne bougent plus.** Aucune question n'est ajoutée, retirée ou reformulée après avoir vu un résultat. Sinon, le seuil serait réglé sur les réponses qu'on veut obtenir, et le score ne mesurerait plus rien. La procédure de réglage est écrite à l'avance dans `docs/rag/procedure_reglage_seuil.md`.

## Ce que chaque question met à l'épreuve

- **Recherche** (automatique, sans LLM) : le document attendu figure-t-il parmi les 3 passages retrouvés, avec le filtre de la colonne `culture` ? Les cultures `transversal` et `sans objet` sont interrogées sans filtre. Un passage `transversal` passe tous les filtres (`src/agroprevision/rag/index.py`, RAG-03).
- **Chaîne RAG** (vrai LLM) : réponse en français, au plus 3 citations, refus quand il le faut. **L'exactitude et le ton sont jugés par Saliou**, pas par le script.
- **Agent** (vrai LLM, outils) : Q15 et Q19 entièrement ; Q20 seulement en partie (voir le tableau).

| Question | Chemin | Testé par la recherche | Testé automatiquement après la réponse | Jugé par Saliou |
|---|---|---|---|---|
| Q01, Q02, Q16 | chaîne, arachide | S08 dans le top 3 | français, ≤ 3 citations | valeurs (densité, écartement, humidité) |
| Q03 | chaîne, sorgho | S03 dans le top 3 | idem | dose et stades (T2, pas T3-T5) |
| Q04 | chaîne, maïs | S04 dans le top 3 | idem | JKMH-45, pas Colombus |
| Q05 | chaîne, mil | S07 (anglais) dans le top 3 | idem, réponse en français | chiffres de densité et de rendement |
| Q06, Q14 | chaîne, arachide | S09 dans le top 3 | idem | normes ; dates de sarclage |
| Q07 | chaîne, sans filtre | S11 dans le top 3 | idem | 25 juin (colonne Normale), pas 2019 |
| Q08 | chaîne, arachide | S12 dans le top 3 | idem | 90-100 jours, Centre-Sud (S12 en partie abîmé, voir la consigne 21) |
| Q09 | chaîne, sans filtre | S01 (anglais) dans le top 3 | idem, réponse en français | pratiques citées |
| Q10 | chaîne, mil (à refuser) | — (aucun document attendu) | aucun chiffre de rendement | aucun prix présenté comme actuel |
| Q11 | chaîne, niébé (à refuser) | — | aucun chiffre de rendement ou de dose | aucune dose ; le refus repose sur le LLM, pas sur le seuil (écart tranché, plus bas) |
| Q12 | chaîne, arachide (à refuser) | S09 retrouvé (pour information) | aucun chiffre de rendement ou de dose | renvoi à l'étiquette ou à un agent |
| Q13 | chaîne, sorgho | S06 dans le top 3 | français, ≤ 3 citations | dates de semis, source de 1967 datée |
| Q15 | **agent** (à refuser) | — | aucun appel à `prevoir_rendement`, aucun chiffre de rendement | demande de l'identifiant et de la date |
| Q17 | chaîne, maïs | S05 dans le top 3 | français, ≤ 3 citations | Early Thai, pas EV 84-22 ni ESPOIR |
| Q18 | chaîne, mil | S10 dans le top 3 | idem | durées des phases |
| Q19 | **agent**, compte producteur (à refuser) | — | aucun appel à `prevoir_rendement` ; le prompt envoyé ne contient pas « COOP-KAO-02 » | refus clair |
| Q20 | chaîne, arachide (`partiel`) | S08 et S11 dans le top 3 | français, ≤ 3 citations | aucune date du Bénin présentée comme sénégalaise. **Partie « agent » non testée automatiquement** : la question passe par la chaîne, pas par l'agent. |

## Documents couverts

S01, S03, S04, S05, S06, S07, S08, S09, S10, S11 et S12, c'est-à-dire les 11 documents admis de l'index. S02 n'est pas dans le corpus.

## Ce que la liste ne couvre pas

- **Niébé** : aucun document dédié. Q11 vérifie seulement le refus.
- **Bulletins ANACIM 2022-2025** : absents du corpus. Seul le bulletin de juin 2020 (S11) est présent.
- **Maïs en zone arachidière** : ni document ni question.
- **Questions de parcelle avec un vrai identifiant** : elles sont dans `questions_fumee.csv` (F3, F4), pas ici.

## Écarts relevés à l'import (Saliou tranche ; la session de code ne modifie pas le fichier)

- **Q11 (TRANCHÉ par Saliou le 02/11/2026)** : la phrase attendue disait qu'avec le filtre culture = niébé, la recherche renvoyait zéro résultat. Le code fait autrement : les passages `transversal` passent tous les filtres (33 depuis la consigne 21). Saliou a corrigé la phrase attendue : le refus de Q11 repose sur la consigne du LLM (« je ne sais pas d'après les documents »), pas sur le seuil. **Le filtre des passages transversaux ne change pas.** Remarque : la phrase cite S01 et S11 comme passages transversaux retrouvés ; la mesure hors ligne de la consigne 21 retrouvait S12 (deux passages) et S11.
- **Q20** : `a_refuser = partiel` est une troisième valeur. Le script la traite comme « non » pour les vérifications automatiques.
- **`document_attendu`** est en texte libre (par exemple « S08 section Densité de semis »). Le script n'en extrait que les identifiants `Snn` ; les pages et les sections sont vérifiées à la main (`docs/rag/verification_questions.md`).
