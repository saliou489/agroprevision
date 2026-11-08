# Rapport d'exécution — consigne 19 (température, série 2 du diagnostic, reprise de l'essai de fumée)

> Exécutée le 01/11/2026 sur la branche locale `AGRO-38-US25-temperature`, créée à partir de `AGRO-38-US25-diagnostic-gemini` (cf3a3b9). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise la nouvelle série de diagnostic réel de la consigne 19, 12 appels HTTP au plus, avec ma clé Gemini du .env ». La valeur de la clé n'a été ni lue, ni affichée, ni journalisée : seule sa présence a été vérifiée.

## 0. Faits nouveaux (recopiés de la consigne 19, avec leur source)

1. **Test manuel de Saliou, 01/11/2026 vers 19:10 UTC, Google AI Studio** : `gemini-3.8-flash`, réflexion `low`, outils désactivés, mêmes instructions système et même message que le palier 2 de la consigne 18 (2 585 jetons annoncés par AI Studio). Réponse correcte en 3,5 s (« …au moins 85 % [2] »). Une seule mesure, lue sur l'interface : ni une médiane, ni une mesure de notre chemin.
2. **Piste n° 1** (relevée dans `ClientGemini.generer`) : la requête imposait `"temperature": 0`. La page « Gemini 3 developer guide » (lue le 01/11/2026 par la session « vérification ») recommande de garder la valeur par défaut de 1,0. Compatible avec les échecs de la consigne 18, sans les prouver.
3. Pistes n° 2 (taille de la requête dans le conteneur) et n° 3 (quota ou projet de la clé) : non privilégiées avant mesure.

## Résumé

**L'appel de la série 2 n'a pas été traité par Google : code HTTP 503 « high demand » en 3,9 s.**
- Étape A, faite et testée sans réseau : plus de `temperature` dans la requête (D-74, **proposée**), réflexion `low` par défaut dans le service `fumee`, césures invisibles retirées à l'extraction du corpus (index reconstruit hors ligne).
- Étape B : palier 2 bis (question F1 complète, `low`, sans température) → **503** avec le message « This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later. ». Arrêt, comme la consigne l'exige ; palier 3 non lancé.
- Étape C : **essai de fumée non lancé** (condition : palier 2 bis réussi en moins de 30 s).
- **1 appel HTTP utilisé sur 12.** La cause du blocage de la consigne 18 n'est **pas établie** : la requête n'a pas été traitée, donc rien ne dit si la température comptait. Aucun statut de la matrice ne change : **38 P1 conformes sur 144**.

## Étape A — décision et correction (sans réseau)

**D-74, PROPOSÉE à Saliou** (`docs/decisions_et_ambiguities.md`) :
- `ClientGemini.generer` n'envoie plus `temperature` ; `generationConfig` ne contient que `thinkingConfig.thinkingLevel`, et seulement quand un niveau est configuré. Sans niveau, `generationConfig` n'est pas envoyé du tout.
- Conséquence écrite : les réponses ne sont plus rigoureusement reproductibles. La reproductibilité de l'évaluation repose sur l'enregistrement des prompts, des réponses et des jetons, pas sur une graine.
- Le protocole des petits modèles locaux (Ollama, `temperature = 0`) n'est pas touché.

**Réflexion `low` par défaut** :
- dans `docker-compose.yml`, service `fumee` : `AGRO_GEMINI_REFLEXION: ${AGRO_GEMINI_REFLEXION-low}`. Si la variable est absente de `.env`, `low` s'applique ; si elle est définie vide, le champ n'est pas envoyé ;
- dans `.env.example` : `AGRO_GEMINI_REFLEXION=low`, avec un commentaire ;
- seul le service `fumee` reçoit la clé, donc lui seul utilise Gemini aujourd'hui.

**Tests** (`tests/test_chaine.py`, faux transport) :
- le corps ne contient jamais `temperature` ;
- `system_instruction` et `contents` sont inchangés ;
- l'ensemble des clés du corps est exactement `{system_instruction, contents}` sans niveau, plus `generationConfig = {thinkingConfig: {thinkingLevel}}` avec un niveau ;
- les tests existants sur la clé absente des erreurs et du journal passent toujours.

**Césures invisibles (U+00AD)** :
- correction dans `src/agroprevision/rag/corpus.py` : `sans_cesures()` et `CESURE`, appliqués dans `extraire`. La césure, le saut de ligne qui la suit et les blancs autour sont retirés, ce qui recolle le mot (« ger‧mination » → « germination ») ;
- 6 tests ajoutés dans `tests/test_rag.py` (cinq cas unitaires, dont un texte sans césure inchangé, et l'extraction par un faux PDF) ;
- relevé avant correction : la césure est **toujours en fin de ligne** (`\xad\n`) dans S08 (23 occurrences, pages 3 à 6) et S09 (environ 45), plus 2 dans la page illisible 28 de S12.

**Réindexation hors ligne** (`scripts/indexer_corpus.py`, e5-small en cache, `HF_HUB_OFFLINE=1`), comparée à une copie de l'index prise avant :
- 140 passages, **mêmes identifiants, mêmes métadonnées, mêmes pages** ; plus aucune césure (11 passages en contenaient) ;
- **11 passages modifiés** : S08-001 à 004, S09-001 à 006, S12-026 ;
- **l'index n'est PAS « identique sauf ces caractères »**. Seul S12-026 ne diffère que par la césure. Pour S08 et S09, recoller les mots réduit le nombre de mots, donc les limites des passages se décalent : S08-004 passe de 240 à 217 mots, S09-006 de 132 à 88 ;
- nouvelle empreinte du contenu : `17879df7…5383f` ; mots par passage : 88 à 500, moyenne 480,1 (`docs/resultats/US23_ingestion.json` et `.md`).

Ce n'est pas présenté comme une explication du délai.

## Étape B — série 2 du diagnostic

`scripts/diagnostic_gemini.py`, argument `--serie consigne19` :
- la série est journalisée (« Série : consigne19 »), avec un état séparé dans `artefacts/diagnostic_gemini/consigne19/` ;
- une série inconnue ou absente est refusée (code 6) ; une seconde exécution de la même série est refusée (code 4) ;
- la série 1 (consigne 18) reste refusée sans `--serie` ;
- la taille de chaque corps envoyé (JSON local, octets UTF-8) et son `generationConfig` sont notés.

Les paliers s'enchaînent ainsi : 2 bis (F1, `low`, 90 s), puis 3 (F1, `medium`, 90 s) si 2 bis réussit, puis l'essai de fumée si 2 bis réussit en moins de 30 s et que 3 réussit. Le plafond est de 12 appels, avec arrêt à la première réponse non-200 ou au premier dépassement.

Tests (`tests/test_diagnostic_gemini.py`, 9 nouveaux, faux transport) :
- série absente, inconnue ou sans drapeau ; réseau impossible ;
- série complète : 8 appels, niveaux, aucune température, rapports, clé absente partout, seconde exécution refusée ;
- échec de 2 bis (STOP, pistes listées) ; échec du palier 3 ;
- 2 bis à 30 s ou plus (pas d'essai de fumée) ; erreur pendant l'essai de fumée.

Couverture du script : 100 %.

### Exécution réelle (une fois)

Commande : `docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py --appel-reel-diagnostic-confirme-par-saliou --serie consigne19`. Lancement à 19:48:31 UTC, appel à 19:49:06, fin à 19:49:13, code de sortie 1.

```
AGRO_GEMINI_CLE définie : oui
AGRO_GEMINI_MODELE définie : oui
Série : consigne19
```

| Palier | Réflexion | Délai | Code HTTP | Temps total | Appels | Taille du corps | generationConfig envoyé | Jetons | Résultat |
|---|---|---|---|---|---|---|---|---|---|
| 2 bis | low | 90 s | **503** | 3,903 s | 1 | 11 085 octets | `{"thinkingConfig": {"thinkingLevel": "low"}}` | non renvoyés | échec : « This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later. » |
| 3 | medium | 90 s | — | — | — | — | — | — | non lancé : palier 2 bis en échec (STOP) |
| fumée | low | 90 s | — | — | — | — | — | — | non lancé : palier 2 bis en échec (STOP) |

Vérifications globales : `aucune_temperature_envoyee` oui ; `cle_absente_du_journal` oui ; `cle_absente_des_erreurs` oui ; `cle_absente_des_resultats_et_des_rapports` oui.

Relecture du journal local de l'unique envoi :
- 10 409 caractères, 1 669 mots, 3 passages : S09 p. 3, **S09 p. 6**, S08 p. 1 ;
- 0 césure ; 0 identifiant de parcelle, d'observation ou de coopérative ; 0 mot « coopérative » ou « département ».

En série 1 (et dans AI Studio), le prompt envoyait S09 p. 3, S08 p. 1 et S08 p. 4 (10 129 caractères, 19 césures). **La réindexation a donc changé les passages retrouvés pour F1** : le prompt n'est plus exactement celui d'AI Studio. Le passage qui contient « au moins 85 % » (S08-001) est toujours envoyé.

Comparaison avec le repère de 3,5 s : sans objet, l'appel n'a pas été traité. Le temps de 3,9 s est celui d'un refus, pas d'une réponse. Ce n'est de toute façon pas la même mesure (AI Studio n'a ni notre recherche, ni le conteneur, ni httpx).

Ce que le 503 prouve : la requête sans température, de 11 085 octets, atteint Google depuis le conteneur et reçoit une réponse HTTP en moins de 4 s.

Ce qu'il ne prouve pas :
- que la température était la cause ;
- que la taille, le réseau, le quota ou le client HTTP soient hors de cause pour une requête **traitée** ;
- que la surcharge explique la série 1 (un `ReadTimeout` n'est pas un 503).

**Pistes restantes, aucune privilégiée** (écrites dans `docs/resultats/diagnostic_gemini_serie2.md`) :
- taille de la requête dans le conteneur ;
- réseau de l'hôte ;
- quota ou projet de la clé ;
- en-têtes ou protocole du client HTTP ;
- et, nouvelle, la surcharge du modèle annoncée par Google.

Test proposé à Saliou, sans appel compté ici : la même requête depuis l'hôte, hors Docker, ou la clé du projet testée dans AI Studio.

## Étape C — essai de fumée

Non lancé, car le palier 2 bis a échoué. Aucun fichier `essai_fumee_gemini_serie2.md` n'est produit, et le commit « résultats de l'essai de fumée, série 2 » n'a pas lieu.

## Étape D — matrice, calendrier, Jira

- `docs/sources/exigences.py`, bloc « consigne 19 », commentaires seulement :
  - EF-30 à EF-33, LLM-01, LLM-02, AGT-01, ENF-02 et ENF-08 reçoivent le constat de la série 2 ;
  - RAG-01 reçoit la correction des césures, en gardant sa raison de « partiel » (date de publication vide pour 4 documents).
- Matrice régénérée : **P1 inchangé, 38 conformes / 44 partiels / 57 à réaliser / 2 bloqués / 1 non conforme / 2 en cours** (182 exigences au total).
- **Aucune** exigence EF-30 à 33, EVA-01 à 05, LLM-01/02, ENF-02, ENF-08 n'est cochée conforme.
- Ce qui est prouvé à ce jour : la clé, le modèle, le format et le réseau sont acceptés pour un appel minimal (consigne 18), et une requête complète sans température atteint Google.
- Ce qui ne l'est pas : une seule réponse réelle d'un LLM à une question du corpus ; le circuit agent ; la médiane sur 25 questions ; le délai du premier jeton ; la qualité ; les 20 questions de référence.
- `docs/plan_calendrier_09-11.md` : ligne « 01/11 (après la consigne 19) », **lot G (23 P1) toujours bloqué**.
- Jira : aucun statut à changer. AGRO-37 (US24), AGRO-38 (US25) et AGRO-33 (US23) restent en cours.

## Commits

| Commit | Message |
|---|---|
| 2095a0d | `AGRO-37 US24: plus de température imposée (D-74), réflexion low par défaut` |
| 30a8506 | `AGRO-33 US23: césures invisibles retirées à l'extraction` |
| 033c3b2 | `AGRO-38 US25: série 2 du diagnostic Gemini` |
| c350d63 | `AGRO-38 US25: résultats de la série 2` |
| af93b97 | `AGRO-35 US21: matrice et calendrier après la consigne 19` |
| (ce rapport) | `AGRO-38 US25: consigne 19 et rapport d'exécution` |

Chaque commit a suivi un contrôle Docker complet au code de sortie 0.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=essai_fumee_gemini --cov=diagnostic_gemini --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
```

```
CODE=0
scripts/diagnostic_gemini.py                      281      0   100%
scripts/essai_fumee_gemini.py                     200      0   100%
src/agroprevision/rag/chaine.py                   158      0   100%
src/agroprevision/rag/corpus.py                    86      1    99%
TOTAL                                            2449     19    99%
379 passed in 623.55s (0:10:23)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

379 tests (364 avant la consigne ; +6 dans test_rag, soit 370 au commit 30a8506 ; +9 dans test_diagnostic_gemini, cas paramétrés compris ; test_chaine modifié sans ajout), couverture totale 99 % (≥ 98 % exigé).

## Observations et questions

1. **Aucune réponse réelle d'un LLM à une question du corpus, à 5 jours du gel** (`docs/resultats/diagnostic_gemini_serie2.md`). Après trois tentatives (31/10 et deux le 01/11), la seule question complète envoyée a fini deux fois sans réponse et une fois sur un 503. Le lot G (23 P1) reste bloqué, et EVA-01 à 05 exigent en plus les 20 questions de référence, toujours non écrites. Pourquoi c'est grave : rien ne garantit que la démonstration du 09/11 pourra montrer Gemini. **Option recommandée** : décider maintenant d'une série 3 (même script, nouvelle série déclarée, par exemple `consigne20`), lancée à une autre heure, avec 10 appels au plus, et préparer en parallèle la démonstration avec le mode minimal.
2. **La température n'est ni confirmée ni écartée comme cause** (`chaine.py`, D-74). Le 503 signifie que la requête n'a pas été traitée. La surcharge annoncée par Google est une piste nouvelle, compatible avec les deux séries, mais **non démontrée** : un `ReadTimeout` n'est pas un 503. D-74 reste justifiée par la documentation seule. **Option recommandée** : valider D-74 sur la foi de la documentation, sans lui attribuer la résolution du délai.
3. **Le client n'a aucune réaction prévue à un 503 ni à un dépassement de délai** (`ClientGemini.generer` lève `ErreurLLM`, que ni `repondre` ni l'agent n'attrapent). Pendant la démonstration, une surcharge de Google se traduirait par une erreur, alors que le mode minimal (passages et citations, `ModeMinimal`, déjà testé) existe. **Option recommandée** (à décider par Saliou, rien n'est codé) : sur `ErreurLLM`, basculer automatiquement vers le mode minimal avec un message clair (« assistant IA indisponible, voici les passages »), sans relance automatique, ou avec une seule relance espacée si Saliou l'autorise.
4. **La réindexation a changé ce que la recherche renvoie pour F1** (`US23_ingestion.md`, 11 passages modifiés, limites décalées dans S08 et S09). La consigne attendait un index « identique sauf ces caractères ». Ce n'est pas le cas, et le prompt de la série 2 n'est plus celui testé dans AI Studio (S09 p. 6 remplace S08 p. 4). Le texte est plus propre, et le bon passage est toujours envoyé. **Option recommandée** : garder la correction, et ne plus comparer une mesure de notre chemin au repère d'AI Studio sans renvoyer le prompt exact (journal local) dans AI Studio.
5. **Numérotation des décisions** : la consigne demande D-74, mais D-72 et D-73 n'existent dans aucun fichier du dépôt (`docs/decisions_et_ambiguities.md` s'arrête à D-71). J'ai écrit D-74 comme demandé. **Question** : D-72 et D-73 ont-elles été prises ailleurs (session « vérification »), et faut-il les reporter ?

**Questions pour Saliou** :
- autorises-tu une série 3, à quelle heure et avec combien d'appels ?
- valides-tu D-74 ?
- veux-tu la bascule automatique vers le mode minimal sur erreur de Gemini (point 3) ?
- peux-tu envoyer dans AI Studio le prompt exact de la série 2 (je peux t'en préparer une copie depuis le journal local, sans la clé) ?
- toujours en attente : la confirmation écrite de l'enseignant (D-02), les 20 questions de référence, l'ordre pour l'évaluation sur 2025.

## État final

Relevé juste avant le dernier commit (qui ajoute la consigne 19 et ce rapport) :

```
## AGRO-38-US25-temperature
?? docs/consignes/consigne_19_temperature_et_reprise_essai_de_fumee.md
?? docs/consignes/rapport_consigne_19.md
```

```
af93b97 AGRO-35 US21: matrice et calendrier après la consigne 19
c350d63 AGRO-38 US25: résultats de la série 2
033c3b2 AGRO-38 US25: série 2 du diagnostic Gemini
30a8506 AGRO-33 US23: césures invisibles retirées à l'extraction
2095a0d AGRO-37 US24: plus de température imposée (D-74), réflexion low par défaut
cf3a3b9 AGRO-38 US25: consigne 18 et rapport d'exécution
2d4bedc AGRO-35 US21: matrice et calendrier après la consigne 18
fd48024 AGRO-38 US25: résultats du diagnostic
19e2232 AGRO-38 US25: script de diagnostic Gemini
c01368a AGRO-37 US24: délai et niveau de réflexion configurables
```
