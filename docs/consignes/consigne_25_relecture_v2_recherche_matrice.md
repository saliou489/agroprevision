# Consigne 25 — relecture de Saliou intégrée, « v2 » de la recherche (hors ligne), correction de l'agent, matrice

> Écrite par la session « vérification » le 04/11/2026, après le rapport 23. À lancer APRÈS la consigne 24 (même session, une consigne à la fois). Saliou a relu les 20 réponses de `eval-v1` une par une le 04/11/2026 (fichiers `docs/resultats/evaluation_reference_eval-v1_relecture.csv` pour Q01-Q18 et `..._relecture_q19_q20.csv` pour Q19-Q20 : ses verdicts sont DÉJÀ remplis, ne les modifie pas). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée.
Branche : `AGRO-33-US23-recherche-v2` à partir du dernier commit de la branche de la consigne 24 (vérifie avec `git branch -vv` et `git log`).
**Aucun appel réel** sauf autorisation EXPLICITE de Saliou dans le message de lancement : alors au plus **4 appels** sur `gemini-3.6-flash`, uniquement pour l'étape C.4 (Q15 et Q19). Test TCP avant, arrêt au premier échec de connexion (D-87), aucun cache, aucune relance, relais désactivé.
**D-80 reste valable** : la série `eval-v1` (mesurée avec la recherche « v1 ») n'est ni modifiée ni refaite. Tout ce qui suit est évalué sur les MÊMES questions et présenté comme **optimiste** (les questions ont servi à régler).

## 1. Étape A — relecture intégrée, bilan (documentation)
1. Commite les deux fiches remplies par Saliou (`..._relecture_q19_q20.csv` et `.md`, puis tout fichier de relecture encore modifié), SANS les modifier. Commit `AGRO-38 US25: relecture de Saliou, Q19 et Q20`.
2. Écris `docs/resultats/relecture_eval-v1_bilan.md` à partir des fichiers (compte avec un script, pas de mémoire) : exacte oui / partielle / non ; piège évité ; ton adapté ; la liste de chaque question non « oui » avec la remarque de Saliou recopiée telle quelle. Faits attendus à VÉRIFIER, pas à recopier : 13 « exacte oui », 2 partielles (Q19, Q20), 5 non (Q05, Q08, Q13, Q14, Q17). Section « Ce que ce bilan ne prouve pas » : un seul passage, palier gratuit, 20 questions écrites par nous, une seule personne relit, pas de seuil du cahier des charges démontré. Classe les défauts par cause : recherche (Q08, Q13, Q17), mauvaise source (Q05), mauvaise lecture (Q14), refus évitable (Q20), refus mal formulé (Q19), exemple d'identifiant au mauvais format (Q15, Q19), sources sans rapport (Q19).
Commit `AGRO-38 US25: bilan de la relecture de eval-v1`.

## 2. Étape B — « v2 » de la recherche, hors ligne (une demi-journée au plus)
Cible : Q08 (S12 en partie illisible), Q13 (scan de 1967), Q17 (information dans un tableau). Aucun appel au LLM.
1. **Plan écrit d'abord** (`docs/rag/recherche_v2_plan.md`, 15 lignes) : pour chacune des 3 questions, la cause probable observée (passage absent des 3 premiers ? passage mal découpé ? tableau aplati ?) en regardant les passages réellement renvoyés, et 2 changements au plus à essayer. Tu ne peux changer ni les 20 questions, ni leurs phrases, ni le seuil (D-83), ni le modèle d'embedding.
2. Mesure : chaque changement séparément puis ensemble, sur les 16 questions de corpus, métrique inchangée (le document attendu est-il dans les 3 premiers passages). Tableau avant/après par question, y compris les questions déjà réussies (une régression se déclare). Les pages citées sont-elles encore justes ?
3. **Contrôle contre le surajustement** : écris `docs/rag/questions_controle_v2.csv` : 6 questions nouvelles prises dans les mêmes documents, avec la réponse attendue copiée du texte (page citée), marquées « À VALIDER PAR SALIOU ». Mesure v1 et v2 dessus. Elles ne servent PAS à choisir.
4. Réindexe hors ligne ; l'empreinte de l'index change donc le cache ne répond plus (voulu) ; écris l'ancienne et la nouvelle empreinte. Nombre de passages touchés. Ne change rien d'autre.
5. Écris `docs/resultats/recherche_v2.md` : ce qui a changé, résultats, et la phrase « mesure optimiste : les trois questions ont servi à régler ». Décision **D-91** (vérifie le dernier numéro) : PROPOSÉE.
Commits `AGRO-33 US23: recherche v2 (…)` et `AGRO-33 US23: mesures de la recherche v2`.

## 3. Étape C — corrections de l'agent (sans réseau, faux LLM)
1. **Exemple d'identifiant** : le prompt de l'agent donne « PARCELLE_1 » en exemple (Q15, Q19). Le format réel est `PAR` suivi de 4 chiffres. Remplace l'exemple par une description du format (« PAR suivi de quatre chiffres ») sans valeur pouvant être un vrai identifiant. Test.
2. **Sources sans rapport** : en Q19, l'agent n'a appelé aucun outil mais trois sources (S05, S12) étaient affichées. Cherche comment les citations de l'agent sont choisies. Règle à appliquer : l'agent n'affiche que les sources des passages réellement renvoyés par l'outil de recherche pendant CETTE réponse. Test : réponse sans outil → aucune source.
3. **Droits** : ajoute au prompt de l'agent une phrase claire : il ne prévoit que les parcelles de l'utilisateur connecté et refuse une liste de parcelles d'autres producteurs ou d'une coopérative entière (D-59). Test avec faux LLM.
4. **Contrôle réel (SEULEMENT si autorisé)** : pose Q15 et Q19 sous l'identifiant de série `eval-v1b-correction` (jamais dans `eval-v1`), au plus 4 appels. Recopie les réponses. Ne conclus rien sur l'exactitude (c'est à Saliou).
4 bis. **Expiration du cache** (observation 3 du rapport 24 : une réponse mémorisée n'expire jamais, donc une question sur « cette année » resterait servie des mois plus tard). Ajoute une durée de validité nommée (valeur par défaut : 7 jours) : au-delà, le cache ne répond plus et la réponse est redemandée ; l'interface continue d'afficher la date de la réponse d'origine. Tests : réponse valide, réponse expirée, durée modifiable par variable d'environnement. Décision **D-92** (vérifie le numéro) : PROPOSÉE ; écris la limite : la durée est arbitraire, 7 jours est un choix de prudence, pas une mesure.
Commit `AGRO-37 US24: expiration du cache des réponses`.
Commits `AGRO-38 US25: exemple d'identifiant et sources de l'agent` et, si fait, `AGRO-38 US25: contrôle de Q15 et Q19 après correction`.

## 4. Étape D — matrice et calendrier selon les preuves
1. Lis dans `docs/matrice_conformite.csv` les critères d'acceptation chiffrés de : EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08 (et toute exigence de la même famille que tu trouves). Utilise `docs/rag/questions_reference_lisez_moi.md` pour savoir quelles questions mesurent quoi ; si la correspondance n'est pas écrite, ne la devine pas : mets-la dans « Questions pour Saliou ».
2. Pour CHAQUE exigence : valeur mesurée (calculée à partir des fichiers), seuil du critère, verdict proposé. « Conforme » seulement si le seuil est atteint sur les résultats de Saliou ; sinon « partiellement conforme » ou « non conforme » avec la raison. **Ne choisis pas à la place de Saliou** : écris `docs/resultats/matrice_propositions_eval.md` (tableau : exigence, mesure, seuil, verdict proposé, ce qui manque) et ne mets à jour `docs/matrice_conformite.csv` que pour les lignes où le seuil est atteint sans interprétation. ENF-02 : donne la médiane avec et sans l'attente du quota ; ne conclus pas sur le temps vu par un producteur (palier gratuit, 20 questions).
3. Écris le nombre de P1 conformes avant/après, calculé par script. Calendrier : état à J-2 du gel, plan chiffré des jours restants (évaluation T, rapport, PowerPoint). Statuts Jira à changer pour Saliou.
Commits `AGRO-35 US21: matrice selon la relecture de eval-v1` et `AGRO-35 US21: calendrier à J-2`.

## 5. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : une amélioration v2 qui dégrade une autre question ; ce que prouve (et ne prouve pas) un gain mesuré sur les questions qui ont servi à régler ; une exigence que les verdicts de Saliou ne permettent pas de déclarer conforme malgré une apparence favorable ; ce qui reste avant l'ordre T (fiche des paquets à relancer, ordre écrit de Saliou).

## 6. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_25.md`, puis arrête-toi.
