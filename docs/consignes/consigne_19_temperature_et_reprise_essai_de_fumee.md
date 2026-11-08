# Consigne 19 — température, nouvelle série de diagnostic, reprise de l'essai de fumée

> Écrite par la session « vérification » le 01/11/2026, après le rapport 18 et un test manuel de Saliou dans Google AI Studio. Lis `CLAUDE.md`, puis cette consigne. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Faits nouveaux (à recopier dans le rapport, avec leur source)
1. **Test manuel de Saliou, 01/11/2026 vers 19:10 UTC, Google AI Studio** : modèle `gemini-3.8-flash`, niveau de réflexion `low`, tous les outils désactivés, les MÊMES instructions système et le MÊME message que le palier 2 (2 585 jetons annoncés par AI Studio). **Réponse correcte en 3,5 s** : « …au moins 85 % [2] » (le passage 2, S08, est le bon). Une seule mesure, relevée par Saliou sur l'interface ; ce n'est ni une médiane ni une mesure de notre chemin.
   Conséquence : **le modèle et le prompt ne sont PAS en cause**. Le blocage est sur notre chemin d'appel (requête, transport, conteneur ou réseau de l'hôte), ou sur une différence entre AI Studio et l'API avec notre clé. Aucune de ces pistes n'est prouvée.
2. **Piste n° 1 (relevée dans le code, `ClientGemini.generer`)** : notre requête fixe `"temperature": 0`. La page « Gemini 3 developer guide » (lue le 01/11/2026) dit : « we strongly recommend keeping the temperature parameter at its default value of 1.0 », et que descendre sous 1,0 « may lead to unexpected behavior, such as looping or degraded performance ». AI Studio utilise le défaut. Le palier 1 (très court) a réussi avec température 0 ; les deux prompts longs ont échoué. C'est **compatible** avec la piste, sans la prouver.
3. Piste n° 2 : taille de la requête dans le conteneur (le palier 1 faisait environ 14 fois moins). Piste n° 3 : quota ou limite du projet de la clé, différente de celle d'AI Studio. Ne les privilégie pas avant la mesure.

## 1. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 scellé ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée. Branche : `AGRO-38-US25-temperature` à partir de `AGRO-38-US25-diagnostic-gemini` (cf3a3b9).
**Tout appel réel exige l'autorisation EXPLICITE de Saliou dans le message de lancement.** Budget : **12 appels HTTP au total pour cette consigne** (compteur à zéro : la consigne 18 est close). Arrêt à la première réponse non-200 ou au premier dépassement de délai, sauf indication contraire. Aucune relance automatique. Le script de la consigne 18 « refuse une seconde exécution » : prévois un identifiant de série passé en argument (par exemple `--serie consigne19`), journalisé, pour qu'une nouvelle série soit une décision explicite de Saliou et non un contournement.

## 2. Étape A — décision et correction (sans réseau)
1. **D-74** (PROPOSÉE à Saliou, à marquer comme telle) : le client Gemini **n'envoie plus `temperature`** ; le défaut de Google s'applique (recommandation de la documentation pour la famille Gemini 3). Écris la conséquence : les réponses ne sont plus rigoureusement reproductibles d'un appel à l'autre ; la reproductibilité de l'ÉVALUATION repose donc sur l'enregistrement des réponses et des jetons, pas sur la graine. N'envoie aucun autre champ de `generationConfig` que `thinkingConfig` quand un niveau est demandé.
2. **Niveau de réflexion par défaut en production** : `low`. Mets-le dans la configuration du service (`docker-compose.yml`, variable `AGRO_GEMINI_REFLEXION=low`, valeur non secrète) et dans `.env.example` avec un commentaire ; l'utilisateur peut la changer.
3. Tests (faux transport) : le corps ne contient pas `temperature` ; le corps contient `thinkingConfig.thinkingLevel` seulement quand un niveau est configuré ; rien d'autre n'a changé dans le corps ; toujours aucune clé dans les erreurs et le journal.
4. Nettoie, dans le prompt envoyé, les césures invisibles (U+00AD) héritées de l'extraction du PDF S08 (19 relevées) : c'est une correction de l'EXTRACTION (`rag/corpus.py`), à faire proprement avec test, puis réindexation hors ligne (index identique sauf ces caractères ; rapporte le nombre de passages touchés). Ce n'est pas une explication du délai : ne la présente pas comme telle.
Commits `AGRO-37 US24: plus de température imposée (D-74), réflexion low par défaut` et `AGRO-33 US23: césures invisibles retirées à l'extraction`.

## 3. Étape B — nouvelle série de diagnostic (appels réels, si autorisés)
Réutilise `scripts/diagnostic_gemini.py` (nouvelle série). **Chaque palier n'a lieu que si le précédent a réussi.**
- **Palier 2 bis** : la question F1 complète (même chemin que l'assistant : 3 passages, alias, journal), niveau `low`, **sans température**, délai de lecture 90 s. Enregistre code HTTP, temps total, jetons (entrée, sortie, réflexion), et recopie la réponse. **Compare au repère externe de 3,5 s** (AI Studio) en rappelant que ce n'est pas la même mesure.
- **Palier 3** : même question, niveau `medium`, même délai, SEULEMENT si le palier 2 bis a réussi. Un appel par niveau : mesures isolées.
- **Si le palier 2 bis ÉCHOUE encore** : STOP. Ne lance rien d'autre. Dans le rapport, liste les pistes restantes SANS en privilégier une (taille de requête dans le conteneur, réseau de l'hôte, quota ou projet de la clé, en-têtes ou protocole du client HTTP), et propose à Saliou un test sans appel payant en quota : la même requête envoyée depuis l'hôte, hors Docker, ou la clé testée dans AI Studio.
Écris `docs/resultats/diagnostic_gemini_serie2.md` : un tableau, un palier par ligne, valeurs mesurées uniquement ; ce que chaque palier prouve et ne prouve pas.
Commits `AGRO-38 US25: série 2 du diagnostic Gemini`, `AGRO-38 US25: résultats de la série 2`.

## 4. Étape C — reprise de l'essai de fumée (seulement si le palier 2 bis a réussi en moins de 30 s)
Lance les 5 questions de `docs/rag/questions_fumee.csv` avec les vérifications automatiques de la consigne 17 (français, au plus 3 citations réelles, refus de la question hors corpus, chiffre = gabarit D-70, aucun identifiant ni mot « coopérative » ou « département » dans le prompt envoyé, aucune trace de la clé). Budget : ce qui reste des 12 appels. Si une question échoue, arrête à ce point et rends compte ; ne relance pas.
Écris les sorties réelles dans `docs/resultats/essai_fumee_gemini.md` (ou un fichier daté de la série 2). Les identifiants de parcelle restent des alias.
Commit `AGRO-38 US25: résultats de l'essai de fumée, série 2`.

## 5. Étape D — matrice, calendrier
Matrice selon les preuves réelles. **Ne coche conforme AUCUNE exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08** sur cette série (5 questions, appels isolés). Écris ce qui est prouvé (le circuit fonctionne avec un vrai LLM) et ce qui ne l'est pas (médiane de 25 questions, délai du premier jeton, qualité, 20 questions de référence). Calendrier : état réel du lot G. Statuts Jira à changer pour Saliou, si besoin.

## 6. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : si la température est bien la cause (n'affirme que ce qui est mesuré : un palier 2 bis réussi après suppression de `temperature` est une COÏNCIDENCE POSSIBLE avec d'autres différences, par exemple l'ordre et l'heure) ; la qualité des réponses réelles (relis-les contre leur passage) ; le temps réel par question et la marge pour ENF-02 ; ce que coûte la réflexion `low` en jetons ; ce qui reste pour l'évaluation sur les 20 questions ; tout ce que l'agent ne sait toujours pas faire seul sans le LLM (repli).

## 7. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -10`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_19.md`, puis arrête-toi.
