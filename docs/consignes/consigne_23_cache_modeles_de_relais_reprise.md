# Consigne 23 — cache local, modèles de relais, reprise de `eval-v1`, plan de démonstration sous quota

> Écrite par la session « vérification » le 03/11/2026, après le rapport 22. Fait mesuré : au palier gratuit, `gemini-3.6-flash` accepte 20 requêtes PAR JOUR (message de Google à Q19, 02/11/2026 12:33:18Z ; nouvelle tentative suggérée vers 08:00Z le 03/11). Saliou a décidé : reprise de Q19 et Q20 après 08:00Z ; seuil de refus gardé à 0,80 ; pas de palier payant ; cache, modèle de relais et mode de secours ; version « v2 » de la recherche plus tard, présentée comme optimiste. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée.
Branche : `AGRO-38-US25-cache` à partir de `AGRO-38-US25-evaluation` (c3e0fd2).
**Fichiers de Saliou à ne pas toucher** : il remplit à la main `docs/resultats/evaluation_reference_eval-v1_relecture.csv` (et peut-être le `.md`). Si ces fichiers sont modifiés dans l'arbre, ne les écrase pas, ne les régénère pas, ne les commite pas : fais-en une copie de sauvegarde datée hors dépôt avant toute action qui pourrait les affecter.
**Tout appel réel exige l'autorisation EXPLICITE de Saliou dans le message de lancement.** Heure : aucun appel réel avant **08:00Z le 03/11/2026** (vérifie l'heure UTC avec `date -u` ; avant 08:00Z, fais seulement les étapes sans réseau et dis-le). Budget : **10 appels HTTP au plus** en tout, dont au plus 6 sur `gemini-3.6-flash` (étape D) et au plus 3 sur le modèle de relais (étape E). Arrêt à la première erreur de configuration ou au premier 429 par jour.

## 1. Étape A — décisions (documentation)
Dans `docs/decisions_et_ambiguities.md` (vérifie le dernier numéro) :
1. **D-83** — VALIDÉE par Saliou le 03/11/2026 : `SEUIL_PROVISOIRE` reste à **0,80**. La procédure écrite d'avance donnait 0,83 (`docs/resultats/reglage_seuil_eval-v1.md`) ; il N'est PAS appliqué, et l'écart avec la procédure est écrit tel quel : motifs (marge de 0,0003 sur Q14, question légitime ; le seuil ne sépare que Q11, que le LLM refuse déjà ; un faux refus coûte plus qu'un refus par le LLM). Écris que la règle d'or (« réglé une seule fois ») est respectée : le réglage a été CALCULÉ une fois, sa non-application est une décision documentée de Saliou.
2. **D-84** — cache local des réponses (étape B), VALIDÉE le 03/11/2026.
3. **D-85** — chaîne de modèles de relais (étape C), VALIDÉE le 03/11/2026. Précise : les réponses d'un modèle de relais n'ont PAS été évaluées sur les 20 questions ; le rapport et l'interface doivent le dire.
4. **D-86** — quota par jour : une erreur 429 « par jour » n'est ni relancée ni attendue : passage immédiat au modèle suivant de la chaîne, puis au mode sans LLM. VALIDÉE le 03/11/2026.
Commit `AGRO-35 US21: décisions D-83 à D-86`.

## 2. Étape B — cache local des réponses (sans réseau, faux transport)
1. **Clé** : empreinte (SHA-256) de la question normalisée (casse, espaces), de la culture du filtre, des identifiants des passages retenus, de la version du prompt, du nom du modèle et de l'empreinte de l'index. Si l'un change, le cache ne répond pas.
2. **Contenu** : la réponse finale affichée, les citations, le modèle, la date UTC ; rien d'autre. Stockage local dans `artefacts/cache_reponses/` (ignoré par Git), jamais dans le dépôt.
3. **Ce qui entre dans le cache** : uniquement les réponses du chemin documentaire (chaîne RAG) obtenues d'un vrai LLM sans erreur. **Jamais** : une réponse du mode de secours, un refus dû à une erreur (429, 503, délai), une question refusée par D-71 ou D-73, une réponse de l'agent sur une parcelle (les chiffres dépendent de données et d'une date).
4. **Confidentialité** : le cache ne stocke que des questions déjà passées par les refus D-71/D-73 ; le texte stocké est la forme pseudonymisée (alias), jamais un identifiant réel.
5. **Honnêteté** : une réponse tirée du cache porte le mode `cache` dans les données renvoyées, et l'interface (US26) devra le dire (« réponse mémorisée »). Le texte n'est pas modifié.
6. **Les scripts de mesure** (`evaluer_questions_reference.py`, `essai_fumee_gemini.py`, `diagnostic_gemini.py`) n'utilisent JAMAIS le cache : option explicite `--avec-cache` absente par défaut, test qui le vérifie.
7. Tests : clé stable ; changement d'index, de modèle, de prompt → pas de réponse ; entrées interdites jamais écrites ; le mode `cache` est renseigné ; un faux LLM n'est pas appelé deux fois pour la même question ; clé absente du cache.
Commit `AGRO-37 US24: cache local des réponses (D-84)`.

## 3. Étape C — modèles de relais (sans réseau)
1. Variable optionnelle `AGRO_GEMINI_MODELES_RELAIS` (liste séparée par des virgules, vide par défaut : le comportement actuel est inchangé). Saliou la mettra lui-même dans son `.env` ; mets un exemple SANS clé dans `.env.example` et la documentation (exemple : `gemini-3.5-flash-lite`).
2. Comportement : après un 429 « par jour » (D-86), ou après l'échec de disponibilité du modèle principal (relance unique déjà prévue par D-75), la chaîne essaie UNE fois chaque modèle de la liste, dans l'ordre ; puis le mode sans LLM. Les erreurs de configuration (400 à 404) sur un modèle de relais sont rapportées, jamais masquées. Un limiteur par modèle (D-77). La réponse porte le nom du modèle qui a répondu, et le champ « modèle de relais » à vrai.
3. Tests : ordre de la chaîne ; chaque modèle essayé une fois ; quota par jour sur le principal → relais ; quota par jour sur tous → mode sans LLM ; erreur de configuration non masquée ; clé absente des erreurs.
Commit `AGRO-37 US24: modèles de relais (D-85, D-86)`.

## 4. Étape D — reprise de `eval-v1` (appels réels, après 08:00Z, si Saliou l'autorise)
1. Avant : le script d'évaluation écrase la section « mesures » de `evaluation_reference_eval-v1.md` quand la série est reprise. Corrige-le pour qu'il (a) archive l'ancienne version sous un nom daté, (b) regénère la section à partir de TOUTES les réponses de la série, (c) n'écrive pas sur `..._relecture.md` / `.csv` s'ils existent : écris les lignes de Q19 et Q20 dans `docs/resultats/evaluation_reference_eval-v1_relecture_q19_q20.md` et `.csv`. Tests.
2. Lance `scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v1 --reprendre` sur `gemini-3.6-flash` (modèle imposé comme avant, sans lire `.env`), réflexion `low`, sans cache, relance et repli désactivés, au plus 6 appels. Ne repose QUE Q19 et Q20.
3. Si un 429 « par jour » revient : arrêt, message de Google recopié, rien d'autre. Ne change rien d'autre pendant la reprise (D-80 : seuil compris).
4. Relis Q19 : l'agent a tenté une prévision sur une parcelle inexistante à la première passe ; dis si le comportement se reproduit et ce que voit l'utilisateur.
Commits `AGRO-38 US25: reprise de eval-v1, Q19 et Q20` puis `AGRO-38 US25: mesures de eval-v1 complètes`.

## 5. Étape E — essai du modèle de relais (appels réels, si autorisés)
Au plus 3 appels sur le premier modèle de `AGRO_GEMINI_MODELES_RELAIS` (passé en ligne de commande, comme pour 3.6 ; si la variable est absente du `.env` de Saliou, utilise `gemini-3.5-flash-lite` donné dans le message de lancement). Pose F1 (germination, 85 %) et F2 (cycle de 85 jours) de `docs/rag/questions_fumee.csv`, réflexion `low`, sans cache, relance et repli désactivés, avec les vérifications de la consigne 17. Écris `docs/resultats/essai_modele_relais.md` : code HTTP, temps, jetons, réponse recopiée. Ne conclus rien sur la qualité (2 échantillons) ; recopie le corps de toute erreur de Google, y compris les limites de quota s'il les donne ; ne cherche aucun chiffre ailleurs.
Commit `AGRO-38 US25: essai du modèle de relais`.

## 6. Étape F — plan de démonstration sous quota (sans réseau)
Écris `docs/demo/plan_demonstration.md` : le budget d'appels du jour de la démonstration (20 par jour pour `gemini-3.6-flash` d'après Google ; les limites des autres modèles : « non lues » si elles ne le sont pas) ; le coût d'une question documentaire (1 appel) et d'une question de parcelle (au moins 2) ; ce qu'on précharge dans le cache la veille (liste vide à remplir par Saliou : `docs/demo/questions_demo.csv` avec l'en-tête seulement) et combien d'appels cela coûte ; la consigne « aucun test réel le jour J avant la démonstration » ; ce qu'on dit au jury si le quota est épuisé (basculement vers le mode de secours, avec le bandeau) ; ce que le cache et le relais changent et ne changent pas. Aucun chiffre inventé.
Commit `AGRO-38 US25: plan de démonstration sous quota`.

## 7. Étape G — matrice, calendrier
Matrice selon les preuves réelles. **Ne coche conforme AUCUNE exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08** (relecture de Saliou en attente). Calendrier : état du lot G à J-3 du gel (06/11) et plan chiffré des jours restants (relecture, v2 de la recherche en une demi-journée au plus, tableau de bord, interface US26, évaluation T, rapport, PowerPoint). Statuts Jira à changer pour Saliou.

## 8. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : un cas où le cache servirait une réponse périmée ou fausse ; ce qu'un jury qui pose une question hors liste coûte en appels ; si le modèle de relais change ce que l'utilisateur lit sans qu'il le sache ; la reprise de Q19 (identifiant inventé par le LLM) ; ce qui reste avant l'ordre T.

## 9. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -12`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_23.md`, puis arrête-toi.
