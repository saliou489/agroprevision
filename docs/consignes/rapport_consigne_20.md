# Rapport d'exécution — consigne 20 (D-72, D-73, D-74, repli sans LLM, série 3 du diagnostic)

> Exécutée du 01/11/2026 au 02/11/2026 (UTC) sur la branche locale `AGRO-38-US25-repli`, créée à partir de `AGRO-38-US25-temperature` (d931eba). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise les appels réels de la série 3 (étape C), 12 appels HTTP au plus, avec les règles d'arrêt de la consigne. Aucun push, aucune PR. » La valeur de la clé n'a été ni lue, ni affichée, ni journalisée : seule sa présence a été vérifiée (« AGRO_GEMINI_CLE définie : oui »).

## Résumé

- **D-72 à D-75 sont validées et appliquées.** Avant de commencer, j'ai relu les consignes 16 et 17 : D-72 et D-73 n'existaient ni dans le fichier des décisions ni dans le code. La dernière décision était D-74, donc le repli est numéroté **D-75**.
- **Relance unique puis repli** : en cas d'erreur 503, 500, 504, 429 ou de délai dépassé, l'assistant relance une fois après 8 s, puis passe en mode de secours affiché. Il n'y a ni relance ni repli sur une erreur 400, 401, 403 ou 404. La chaîne et l'agent sont couverts, avec des tests sur un faux transport.
- **Pages** : l'étiquette « page 1 » venait du prompt, pas de l'index. Elle est corrigée, sans réindexation.
- **Série 3 réelle, 8 appels HTTP sur 12** :
  - `gemini-3.8-flash` n'a rien renvoyé en 90 s (ReadTimeout) ;
  - après 60 s de pause, `gemini-3.6-flash` a répondu au même prompt en **1,393 s** ;
  - essai de fumée sur ce modèle : **F1, F2, F3 réussis**, toutes vérifications « oui » ;
  - F4 a été refusée par Google (**429, quota gratuit de 5 requêtes par minute**) et F5 n'a pas été posée.
- **C'est la première réponse réelle d'un LLM à une question du corpus**, mais sur un modèle de repli : le modèle de l'assistant reste `gemini-3.8-flash` (`.env`) tant que Saliou n'a pas décidé.
- **Matrice : 38 P1 conformes sur 144, inchangé.** Seuls les commentaires sont mis à jour.

## Étape A — décisions (`docs/decisions_et_ambiguities.md`, commit dd15262)

- **D-72** (validée le 31/10, appliquée le 01/11) :
  - « un/une » ne compte comme un nombre que devant une unité ou une quantité ;
  - toute unité de rendement (tonne, t/ha, kg, kilo, quintal, sac) écarte le commentaire du LLM ;
  - le reste de D-70 est inchangé ;
  - la limite est écrite : une quantité sans unité ni chiffre (« très élevé ») n'est pas détectable.
- **D-73** (validée le 31/10, appliquée le 01/11) :
  - refus, en mode Gemini, de toute suite de 9 chiffres ou plus, une fois retirés les espaces, points, tirets et parenthèses ;
  - les identifiants PAR, OBS, COOP et les dates AAAA-MM-JJ sont neutralisés avant le calcul ;
  - limites écrites : une référence de 9 chiffres est refusée aussi, et des années séparées seulement par des espaces se collent (« campagnes 2022 2023 2024 » est refusé, alors que « 2022, 2023 et 2024 » passe).
- **D-74** passe à **VALIDÉE le 01/11/2026**. Ajout : la cause du délai n'est **pas prouvée** (surcharge de Google, température ou autre).
- **D-75** (numéro libre suivant, VALIDÉE le 01/11/2026) : le texte de la consigne, plus la limite « au moins 8 s de plus quand Google est indisponible ».

## Étape B — code (sans réseau, faux transport)

### B.1 — D-72 (`agent.py`, commit 7d35953)

- `contient_un_nombre` :
  - « un » et « une » sont retirés de la liste des nombres ;
  - nouvelle liste `UNITES_APRES_ARTICLE` : « un/une » compte seulement si le mot suivant en fait partie ;
  - nouveau motif `UNITE_DE_RENDEMENT` : toute unité de rendement compte, ce qui couvre « quelques/plusieurs/beaucoup de/peu de » suivis d'une unité.
- Tests, 16 cas unitaires et 4 dans l'agent :
  - conservés : « une bonne récolte », « plusieurs parcelles » ;
  - écartés : « une tonne », « quelques tonnes », « environ 1,2 », « deux tonnes », « une tonne et demie », « 1 200 kg ».
- `docs/limites_et_perspectives.md` : nouvelle section sur la limite de D-72.

### B.2 — D-73 (`chaine.py`, commit 000055a)

- `suite_de_neuf_chiffres` est branchée dans `refus_donnees_personnelles`, le point d'entrée unique, avant la pseudonymisation, le journal et le transport.
- Tests :
  - refusés : fixe 33…, +33, 0044, numéro entre parenthèses, référence à points ;
  - admis : `PAR0223`, « 1,2 t/ha », « PAR0223 2023-09-15 1 200 kg », `OBS00012` ;
  - le texte refusé n'est jamais journalisé (le fichier du journal n'est pas créé), et le message est en français.

### B.3 — D-75, relance et repli (commits 26462d8 et 256678d)

**Client Gemini** :
- nouvelles erreurs `ErreurDisponibilite` (503, 500, 504, 429, délai dépassé : classe `TimeoutError` ou nom contenant « Timeout ») et `ErreurConfiguration` (400, 401, 403, 404) ;
- `PAUSE_RELANCE_S = 8.0`, relance unique (`relance=True` par défaut) ;
- pause injectable pour les tests.

**Chaîne (`repondre`)** :
- au second échec de disponibilité, renvoie `mode = "sans_llm"` et `raison = "indisponibilite_llm"` ;
- le texte commence par « Mode de secours : le service de génération est momentanément indisponible. Voici les passages trouvés dans les documents. », suivi des 3 passages et de leurs citations.

**Agent (`executer`)** :
- si une prévision a déjà été obtenue dans la conversation, elle est réutilisée ;
- sinon, avec exactement un `PAR\d{4}` et une seule date AAAA-MM-JJ, l'API est appelée avec le jeton de l'utilisateur et la réponse est le gabarit seul ;
- sinon, un message français dit qu'il faut le service de génération ;
- l'explication en 3 points est dans `docs/rag/conception.md`.

**Scripts** : le drapeau `RELANCE_ET_REPLI = False` est défini dans `essai_fumee_gemini.py` et utilisé aussi par `diagnostic_gemini.py`.

**Tests** :
- 503 puis 200 : 1 relance et la réponse du LLM ;
- 503 puis 503, délai deux fois, 429, 500 puis délai, 504 puis 503 : repli avec bandeau, **2 appels HTTP exactement** ;
- 400, 401, 403, 404 : 1 appel, aucune pause, `ErreurConfiguration` visible, sans la clé ;
- 418 et ConnectError : ni relance ni repli ;
- parcelle : gabarit sans LLM, avec le jeton de l'utilisateur ;
- producteur sur la parcelle d'un autre : « Prévision impossible : accès refusé à cette parcelle. » ;
- zéro ou deux identifiants, ou pas de date : message « il faut le service de génération » ;
- `repli=False` : l'erreur remonte ;
- la clé n'apparaît ni dans le journal ni dans les erreurs.

### B.4 — pagination (commit adbd433)

- Le numéro de page d'un passage est calculé **mot par mot** (`corpus.decouper`) : `page_debut` est la page du premier mot, `page_fin` celle du dernier. Les deux sont **justes** dans l'index.
- Relevé réel sur S08 avec pymupdf :
  - S08-001 couvre les pages 1 à 4 (la page 2 est vide) ;
  - le test de germination commence en page 3 ;
  - « au moins 85% » est en **page 4** du PDF.
- La citation affichée était déjà « S08 p. 1-4 », ce qui est juste.
- **Défaut trouvé** : le prompt envoyé au LLM n'annonçait que `page {page_debut}`, soit « page 1 », et l'outil `rechercher_documents` de l'agent renvoyait `"page": page_debut`.
- Correction : le prompt annonce maintenant « pages 1-4 » (`etiquette_pages`) et l'outil renvoie `"pages": "1-4"`. Un test a été ajouté et `docs/rag/champs_envoyes.md` est mis à jour.
- **Aucune réindexation** : l'index n'a pas changé, donc 0 passage touché.

## Étape C — série 3 du diagnostic (appels réels, commits 1542ad4, de83e0b, ad1b282)

- **Commande** : `docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py --appel-reel-diagnostic-confirme-par-saliou --serie consigne20 --modele gemini-3.8-flash`.
- Lancée de 00:11:03Z à 00:14:09Z le 02/11/2026 ; code de sortie 1 (arrêt sur erreur pendant la fumée).
- Les appels sont recopiés de `docs/resultats/diagnostic_gemini_serie3.md` :

| N° | Début (UTC) | Palier | Modèle | Réflexion | Code | Temps | Jetons entrée / sortie / réflexion |
|---|---|---|---|---|---|---|---|
| 1 | 00:11:28 | 2 ter | `gemini-3.8-flash` | low | aucun (ReadTimeout) | 90,401 s | — |
| — | 00:12:59 | pause de 60 s | | | | | |
| 2 | 00:13:59 | 2 ter, repli 1 | `gemini-3.6-flash` | low | 200 | 1,393 s | 2 572 / 58 / — |
| 3 | 00:14:00 | fumée F1 | `gemini-3.6-flash` | low | 200 | 1,335 s | 2 572 / 60 / — |
| 4 | 00:14:02 | fumée F2 | `gemini-3.6-flash` | low | 200 | 1,03 s | 3 584 / 23 / — |
| 5 | 00:14:03 | fumée F3, tour 1 | `gemini-3.6-flash` | low | 200 | 0,854 s | 532 / 41 / — |
| 6 | 00:14:04 | fumée F3, tour 2 | `gemini-3.6-flash` | low | 200 | 1,132 s | 758 / 87 / — |
| 7 | 00:14:05 | fumée F4, tour 1 | `gemini-3.6-flash` | low | 200 | 0,889 s | 532 / 41 / — |
| 8 | 00:14:06 | fumée F4, tour 2 | `gemini-3.6-flash` | low | **429** | 0,35 s | — |

- **Comparaison avec le repère AI Studio** (3,5 s, une mesure, prompt voisin) : `gemini-3.6-flash` répond en 1,4 s par notre chemin. `gemini-3.8-flash` ne répond pas en 90 s par notre chemin, alors qu'AI Studio avait répondu en 3,5 s le 01/11 vers 19:10 UTC. Ce ne sont ni les mêmes heures ni le même chemin.
- **Corps de l'erreur 429**, recopié dans le fichier de résultats : `RESOURCE_EXHAUSTED`, « limit: 5, model: gemini-3.6-flash, … per minute … Free Tier », « retry in 54 s ». Il ne contient ni la clé, ni un nom, ni un identifiant de parcelle (seulement le quota, le modèle et des liens vers la documentation).
- **Essai de fumée** (`docs/resultats/essai_fumee_gemini_serie3.md`), modèle `gemini-3.6-flash` :
  - **F1** : « au moins 85 % [3] », plus un second chiffre cité de S09 (70 %, normes de laboratoire). Mode `gemini`, citations S09 p. 6-8 et S08 p. 1-4, 1,379 s.
  - **F2** : « 85 jours [1] ». Citation S10 p. 1-2, 1,082 s.
  - **F3** : l'outil a été appelé avec l'alias et la bonne date ; le gabarit est affiché (0,89 t/ha, intervalle 0,71 à 1,03), l'alias est restauré localement, le commentaire du LLM a été écarté (mode `gabarit`), 2 appels, 2,173 s.
  - **F4** : non traitée (429). **F5** : non posée.
- **Vérifications globales** : aucune température envoyée, au plus 12 appels, clé absente du journal, des erreurs, des résultats et des rapports. Aucun identifiant réel ni mot « coopérative » ou « département » dans les prompts.
- **Palier 3** (medium) non lancé : la consigne n'enchaîne que la fumée sur un modèle de repli.
- **Ce que la série prouve** : la clé, le conteneur, le client httpx, le format et la taille du prompt sont acceptés, puisque `gemini-3.6-flash` répond au prompt identique (11 094 octets). Le blocage est propre à `gemini-3.8-flash` aux heures testées.
- **Ce qu'elle ne prouve pas** : la cause chez Google, un effet de la température, une médiane, la qualité des réponses.

## Étape D — matrice, calendrier, Jira (commit deb1655)

- **Matrice** (`docs/sources/exigences.py`, bloc « consigne 20 ») : **38 P1 conformes / 44 partielles / 57 à réaliser** sur 144, inchangé.
  - Aucune exigence EF-30 à 33, EVA-01 à 05, LLM-01, LLM-02, ENF-02, ENF-08 n'est cochée.
  - Commentaires mis à jour : LLM-00, AGT-01, RAG-06, GF-02, ENV-01.
- **Ce que le repli fait avancer, sans changer de statut** :
  - ENV-01 et L9 (démonstration) : la démonstration ne dépend plus de la disponibilité de Gemini ;
  - GF-02 et ENF-08 : aucun envoi externe en mode de secours, plus D-73.
  - Ce qui reste à prouver : l'installation sur une machine vierge (ENV-01), le bandeau visible dans l'interface (US26), et les 20 questions de référence (EVA).
- **Calendrier** (`docs/plan_calendrier_09-11.md`) : nouvelle ligne « 02/11, J-4 du gel ».
  - Le lot G (23 P1) n'est **toujours pas conforme**.
  - Il lui faut un modèle choisi par Saliou, un quota suffisant et les 20 questions de référence. Il en manque 63 pour l'objectif.
- **Jira, à changer par Saliou si tu le souhaites** :
  - AGRO-37 (US24) et AGRO-38 (US25) peuvent rester « En cours » : il y a une première réponse réelle, mais pas d'évaluation ;
  - aucun ticket n'est à fermer.

## Commits (10, tous après un contrôle Docker vert)

| Commit | Message |
|---|---|
| dd15262 | AGRO-35 US21: décisions D-72 à D-75 |
| 7d35953 | AGRO-38 US25: règle des chiffres affinée (D-72) |
| 000055a | AGRO-37 US24: refus des numéros de 9 chiffres (D-73) |
| 26462d8 | AGRO-37 US24: relance unique et repli sans LLM (D-75) |
| 256678d | AGRO-38 US25: repli de l'agent pour les questions de parcelle |
| adbd433 | AGRO-33 US23: pages des citations |
| 1542ad4 | AGRO-38 US25: série 3 du diagnostic Gemini |
| de83e0b | AGRO-38 US25: résultats de la série 3 du diagnostic Gemini |
| ad1b282 | AGRO-38 US25: résultats de l'essai de fumée, série 3 |
| deb1655 | AGRO-35 US21: matrice et calendrier après la consigne 20 |

Le script et les résultats de la série 3 sont en deux commits, comme en série 2 : le script a été commité **avant** l'appel réel.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=essai_fumee_gemini --cov=diagnostic_gemini --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/diagnostic_gemini.py                      479      0   100%
scripts/essai_fumee_gemini.py                     201      0   100%
src/agroprevision/rag/agent.py                    176      1    99%
src/agroprevision/rag/chaine.py                   202      0   100%
src/agroprevision/rag/corpus.py                    86      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            2721     19    99%
448 passed in 402.09s (0:06:42)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

- 448 tests, soit 69 de plus qu'à la consigne 19 (379).
- La ligne non couverte d'`agent.py` (151, `nombres_admis` d'un booléen) existait déjà.

## Observations et questions

1. **Le modèle de l'assistant ne répond pas, un autre si** (`.env` : `gemini-3.8-flash`).
   - Faits : trois séries sans réponse traitée (ReadTimeout à 30 s, ReadTimeout à 90 s, puis 503) ; `gemini-3.6-flash` répond au **même** prompt en 1,4 s.
   - Problème : tant que le modèle n'est pas changé, toute vraie question part vers un modèle qui ne répond pas, et l'assistant passe en mode de secours après 90 s + 8 s + 90 s.
   - Option recommandée : décision de Saliou (D-76) de passer `AGRO_GEMINI_MODELE` à `gemini-3.6-flash` pour la démonstration et l'évaluation, avec la fiche LLM (LLM-02) remplie sur ce modèle. Je n'ai rien changé en attendant.
2. **Le quota gratuit (5 requêtes par minute) casse la démonstration et l'évaluation.**
   - Une question de parcelle coûte au moins 2 appels, et l'appel 8 a reçu un 429 « retry in 54 s ».
   - D-75 range le 429 parmi les erreurs de disponibilité : la relance de 8 s échouera presque sûrement. L'utilisateur attend environ 8 s de plus avant le mode de secours (coût ENF-02), pour rien.
   - Options : (a) passer le projet Google en palier payant ; (b) ne pas relancer un 429 dont le `retryDelay` dépasse la pause, et aller directement au repli (modification de D-75, à décider) ; (c) espacer les 20 questions de référence d'au moins 12 s entre deux appels.
   - Recommandé : (b) plus (c) si (a) n'est pas possible.
3. **Ce que le repli ne couvre pas, et sa visibilité.**
   - Une erreur réseau (`ConnectError`, poste sans connexion) et une réponse 200 illisible ne déclenchent **ni relance ni repli** : l'erreur remonte, alors que c'est le cas typique d'une démonstration sans réseau. Les erreurs 400 à 404 restent bien visibles (testé), donc une clé fausse n'est pas masquée.
   - Le bandeau n'est qu'une phrase au début du texte, sans interface (US26) pour le mettre en évidence auprès d'un producteur.
   - Faute de règle dans la consigne, j'ai choisi deux points : la seconde phrase du bandeau dit « Voici la prévision calculée localement, sans commentaire » pour une parcelle, et une date AAAA-MM-JJ est exigée en plus de l'identifiant.
   - Option recommandée : ranger `ConnectError` parmi les erreurs de disponibilité, et afficher le bandeau dans un cadre distinct dans l'interface.
4. **Formes de chiffres que D-72 ne couvre pas, et effet de bord du contrôle de langue.**
   - Ni « q/ha », ni « quintaux par hectare » abrégé, ni une quantité sans unité (« le double de l'an passé » est bien couvert, mais pas « très élevé ») ne déclenchent la règle.
   - En test, la phrase française « Plusieurs parcelles voisines semblent favorables. » a été jugée non française par `est_francais` (aucun mot-outil, aucun accent), donc écartée.
   - En F3 réel, le commentaire du LLM a été écarté, mais le script ne conserve pas son texte : on ne sait pas quelle règle a joué.
   - Option recommandée : conserver le texte brut écarté dans le journal local (jamais affiché), pour juger D-70/D-72 sur les 20 questions.
5. **Mesures encore isolées.**
   - Temps par question quand Google répond : 1,08 à 2,17 s (3 questions, un passage chacune). Aucune médiane, aucun premier jeton.
   - Le refus hors corpus (F5) et la seconde question de parcelle (F4) ne sont pas vérifiés avec un vrai LLM.
   - Rien de nominatif dans le journal ni dans l'erreur de Google (relecture automatique et lecture du corps 429).
   - Option recommandée : une série 4 sur le modèle choisi, avec les 20 questions de référence, un appel toutes les 12 s au moins, F4 et F5 comprises.

**Questions pour Saliou** :
1. Change-t-on le modèle principal pour `gemini-3.6-flash` (D-76) ?
2. Pour le 429 : palier payant, ou modification de D-75 (pas de relance quand Google demande d'attendre plus que la pause) ?
3. `ConnectError` doit-il déclencher le repli ?
4. Valides-tu mes deux choix pour le repli de l'agent : la date obligatoire et la seconde phrase du bandeau ?
5. Toujours en attente : la confirmation écrite de l'enseignant (D-02), les 20 questions de référence et l'ordre pour l'évaluation sur 2025.

## État final

```
## AGRO-38-US25-repli
?? docs/consignes/consigne_20_chiffres_numeros_repli_serie3.md
```

La consigne 20 et ce rapport sont commités ensemble juste après (commit `AGRO-38 US25: consigne 20 et rapport d'exécution`). Aucun push.
