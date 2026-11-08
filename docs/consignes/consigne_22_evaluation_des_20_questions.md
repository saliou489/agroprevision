# Consigne 22 — évaluation réelle des 20 questions (version gelée « v1 »), réglage du seuil, fiche de relecture

> Écrite par la session « vérification » le 02/11/2026, après le rapport 21. Saliou a décidé le 02/11/2026 : correction de la phrase attendue de Q11 (déjà faite dans `docs/rag/questions_reference.csv`, non commitée) ; seuil de 10 % pour S12 validé en le déclarant ; D-70 conservée pour la démonstration ; évaluation réelle des 20 questions autorisée SANS retoucher la recherche avant. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée.
Branche : `AGRO-38-US25-evaluation` à partir de `AGRO-38-US25-modele` (ec33021). Le fichier `docs/rag/questions_reference.csv` est modifié dans l'arbre (phrase de Q11) : c'est voulu, commite-le à l'étape A.
**Les 20 questions et le code de recherche ne sont PAS modifiés avant l'évaluation.** Aucun réglage de la recherche (k, préfixes, découpage, seuil) ne doit précéder la mesure : la version mesurée est « v1 ».
**Tout appel réel exige l'autorisation EXPLICITE de Saliou dans le message de lancement.** Budget : **40 appels HTTP au plus**, tous sur `gemini-3.6-flash`. Sans autorisation : étapes A, B (code et tests), D à G sans réseau, et dis-le.

## 1. Étape A — décisions et Q11 (documentation)
1. Commit de la phrase corrigée de Q11 (déjà dans l'arbre) et mise à jour de `docs/rag/questions_reference_lisez_moi.md` : l'écart Q11 est TRANCHÉ par Saliou le 02/11/2026 (phrase attendue corrigée ; le refus de Q11 repose sur le LLM, pas sur le seuil ; le filtre des passages « transversal » ne change pas).
2. Dans `docs/decisions_et_ambiguities.md` (vérifie le dernier numéro) :
   - **D-80** — VALIDÉE le 02/11/2026 : l'évaluation de référence est figée en « v1 » : aucune modification de la recherche (modèle d'embedding, k, découpage, filtre, prompts) entre le début et la fin de la série `eval-v1`. Toute amélioration ultérieure est évaluée sur les mêmes questions et présentée comme **optimiste** (les questions ont servi).
   - **D-81** — VALIDÉE le 02/11/2026 : exclusion des passages de S12 dont la part de texte illisible dépasse 10 %. Écris la limite telle quelle : seuil choisi APRÈS avoir vu les mesures, et il conserve le passage de Q08 (à 5 %, 17 passages seraient exclus, dont celui de Q08). 15 passages conservés contiennent encore des fragments illisibles.
   - **D-82** — VALIDÉE le 02/11/2026 : D-70 (gabarit local systématique, commentaire du LLM écarté s'il contient un nombre) est conservée pour la démonstration. Conséquence écrite : l'assistant « parle » peu sur les parcelles ; une règle moins stricte (accepter le commentaire dont tous les nombres figurent dans la sortie de l'outil) est une perspective, pas un choix actuel.
Commits `AGRO-35 US21: décisions D-80 à D-82` et `AGRO-38 US25: Q11 corrigée et mode d'emploi à jour`.

## 2. Étape B — le script d'évaluation devient REPRENABLE (sans réseau)
Le script actuel refuse une seconde exécution d'une série. Un 429 (surtout un quota par JOUR, non lu à ce jour) arrêterait l'évaluation à mi-chemin sans moyen de continuer.
1. Ajoute `--reprendre` : dans une série existante, ne repose que les questions SANS réponse enregistrée ; les réponses déjà obtenues ne sont jamais refaites ni écrasées ; le budget d'appels est cumulé sur la série. Sans `--reprendre`, le comportement actuel (refus d'une seconde exécution) est conservé.
2. Enregistre chaque question dès qu'elle est finie (pas seulement à la fin).
3. À un 429 : si le corps de Google parle d'un quota PAR JOUR (cherche « PerDay » ou « per day » dans le corps ; n'invente pas d'autre critère), arrêt immédiat avec le message de Google recopié ; si c'est par minute, arrêt aussi, mais indique le `retryDelay` pour la reprise. Aucune relance automatique. Arrêt à la première erreur de configuration (400 à 404).
4. Mesure DEUX durées par question : le temps total vu par l'utilisateur ET le temps passé à attendre le limiteur de débit, enregistré à part (pour ne pas confondre lenteur du modèle et quota).
5. Tests (faux transport) : reprise après arrêt au milieu ; aucune question refaite ; budget cumulé ; arrêt sur quota par jour ; arrêt sur 429 par minute avec `retryDelay` noté ; deux durées enregistrées ; clé absente des résultats.
Commit `AGRO-38 US25: évaluation reprenable, deux durées`.

## 3. Étape C — évaluation réelle, série `eval-v1` (SEULEMENT si Saliou l'autorise)
1. Lance `scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v1` dans le conteneur. Relance et repli désactivés, limiteur actif, `gemini-3.6-flash`, réflexion `low`.
2. Si le script s'arrête (quota, erreur), ne le relance PAS de toi-même : rends compte, avec le message de Google recopié, l'heure UTC et l'état (questions faites, appels consommés). C'est Saliou qui décidera de la reprise (`--reprendre`) dans un message suivant.
3. Ne change rien d'autre pendant la série (D-80).
Commit `AGRO-38 US25: évaluation des 20 questions, série eval-v1` (résultats commitables sans identifiant réel).

## 4. Étape D — réglage UNIQUE du seuil de refus (sans réseau, après l'étape C)
Applique `docs/rag/procedure_reglage_seuil.md` telle qu'écrite, sans la modifier : mêmes groupes N (15 questions) et R (Q10 et Q11), même grille 0,70 à 0,95, même règle de choix. Publie le tableau complet des 26 valeurs, la valeur retenue, la règle appliquée (1 à 4), et dis clairement si le seuil sépare ou non. Attention : Q11 retrouve des passages « transversal » ; dis ce que cela change dans la lecture du groupe R (le refus de Q11 dépend du LLM). Si la valeur retenue est INFÉRIEURE à 0,80, arrête-toi et demande à Saliou avant de modifier `SEUIL_PROVISOIRE` (des questions auraient alors besoin d'un appel au LLM qui n'a pas eu lieu). Sinon, modifie `SEUIL_PROVISOIRE`, relance les tests, et indique quelles questions de la série seraient refusées par le nouveau seuil sans appel au LLM (aucun appel nouveau).
Commit `AGRO-37 US24: seuil de refus réglé (une seule fois)`.

## 5. Étape E — fiche de relecture pour Saliou (lisible, sans réseau)
Écris `docs/resultats/evaluation_reference_eval-v1_relecture.md` ET `.csv` : une fiche par question, dans cet ordre : question ; réponse attendue (colonne du fichier) ; réponse affichée par l'assistant ; documents et pages cités ; mode (gemini / gabarit / refus par le seuil / secours) ; temps total et temps d'attente du limiteur ; vérifications automatiques (oui/non) ; **colonnes VIDES pour Saliou** : « exacte (oui / non / partielle) », « piège évité (oui / non / sans objet) », « ton adapté (oui / non) », « remarque ». Ne note JAMAIS toi-même la qualité. Mets en tête de fichier le mode d'emploi en 5 lignes (comment remplir, combien de temps, ce que chaque colonne veut dire, pièges des questions Q06, Q10, Q12, Q13, Q17, Q20).
Commit `AGRO-38 US25: fiche de relecture eval-v1`.

## 6. Étape F — mesures et résultats (honnêtes)
Écris `docs/resultats/evaluation_reference_eval-v1.md` : la recherche (document attendu dans le top 3 : combien sur 16, lesquelles manquent et pourquoi probable, SANS corriger) ; le temps (médiane et p95 du temps total, médiane du temps d'attente du limiteur, médiane du temps sans limiteur ; nombre de questions par mode ; jetons) ; les vérifications automatiques ; les arrêts éventuels. **Ne conclus rien sur l'exactitude** (c'est à Saliou) et **ne dis pas que ENF-02 est conforme** : la médiane est calculée sur 20 questions du jeu de référence, au palier gratuit, avec limiteur ; dis ce qui manque (délai du premier jeton, temps à froid et à chaud).

## 7. Étape G — matrice, calendrier
Matrice selon les preuves réelles. **Ne coche conforme AUCUNE exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08** avant la relecture de Saliou : écris « mesure réalisée, relecture en attente ». Calendrier : état du lot G à J-4 du gel (06/11), et plan chiffré des jours restants (relecture, tableau de bord, interface, évaluation T, rapport). Statuts Jira à changer pour Saliou.

## 8. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : une question pour laquelle l'évaluation automatique dit « oui » alors que la réponse affichée te paraît fausse (relis-les, n'en juge pas le fond mais signale) ; un refus déclenché ou manqué qui change ce qu'un producteur verrait ; ce que le limiteur coûte au temps total vu par l'utilisateur ; ce qu'un jury pourrait demander et que la mesure ne prouve pas ; tout écart entre le rapport et ce que tu as réellement observé.

## 9. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -12`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_22.md`, puis arrête-toi.
