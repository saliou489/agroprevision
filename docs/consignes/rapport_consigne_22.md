# Rapport d'exécution — consigne 22 (évaluation réelle des 20 questions, série eval-v1)

> Exécutée le 02/11/2026 sur la branche locale `AGRO-38-US25-evaluation`, créée à partir de `AGRO-38-US25-modele` (ec33021). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise l'évaluation réelle des 20 questions (étape C, série eval-v1) sur gemini-3.6-flash, 40 appels HTTP au plus, avec les règles d'arrêt de la consigne. Aucun push, aucune PR. » Seule la présence de la clé a été vérifiée ; `.env` n'a pas été lu.

## À lire d'abord

1. **La série `eval-v1` s'est arrêtée sur un quota PAR JOUR**, à Q19, le 02/11/2026 à 12:33:18Z.
   - Google : « limit: 20, model: gemini-3.6-flash, description: Generate content requests per day limit exceeded on Free Tier […] Please retry in 19h26m41.874738429s » (vers 08:00Z le 03/11).
   - État : 21 appels consommés sur 40 ; **18 questions répondues** (Q01 à Q18) ; Q19 en erreur après 2 appels réussis ; **Q20 non posée**.
   - **Je n'ai rien relancé.** La reprise (`--reprendre`) est ta décision ; elle ne reposera que Q19 et Q20 (environ 4 appels).
2. **Écart avec la consigne (étape D)** : le seuil a été calculé une seule fois (**0,83**), mais **pas appliqué**.
   - Raison : la série n'est pas finie, et D-80 interdit toute modification de la recherche avant sa fin.
   - Le nouveau seuil changerait aussi ce que reçoit le LLM pour Q19 : l'outil de recherche de l'agent avait un meilleur passage à 0,827.
   - `SEUIL_PROVISOIRE` reste à 0,80. Le commit s'appelle donc « seuil de refus calculé une seule fois (0,83), application en attente », et non « réglé ».
3. **Le quota du palier gratuit est de 20 requêtes par jour et par modèle** (en plus des 5 par minute). Ce chiffre n'était pas connu avant cette série. Il pèse sur la reprise, la démonstration et toute nouvelle série (observation 1).

## Étape A — décisions et Q11 (commits fe8f29a et 2918658)

- **D-80** : évaluation figée en « v1 » (recherche, index de 132 passages, prompts et questions inchangés pendant la série) ; toute amélioration ultérieure est présentée comme optimiste.
- **D-81** : exclusion des passages de S12 illisibles à plus de 10 %. Limite écrite telle quelle : seuil choisi après mesure ; à 5 %, 17 passages seraient exclus, dont celui de Q08 ; 15 passages gardent des fragments illisibles.
- **D-82** : D-70 conservée. L'assistant « parle » peu sur les parcelles ; la règle moins stricte reste une perspective.
- **Q11** : la phrase corrigée par Saliou est commitée, avant la série. L'écart est noté TRANCHÉ dans `questions_reference_lisez_moi.md` : le refus repose sur le LLM, le filtre ne change pas.
  - Remarque : la phrase cite S01 et S11 comme passages transversaux retrouvés ; la recherche retrouve en fait S12 (deux passages) et S11.

## Étape B — évaluation reprenable (commit 51c2c7a)

- **`--reprendre`** : dans une série existante, seules les questions **sans réponse enregistrée** sont reposées. Les réponses déjà obtenues ne sont jamais refaites ni écrasées. Sans ce drapeau, une seconde exécution est toujours refusée.
- **Budget** : `PLAFOND_APPELS = 40`, cumulé sur la série. Quand il est épuisé, le script s'arrête avant tout appel (code 7).
- **Enregistrement** : chaque question est écrite dans `artefacts/evaluation_reference/<série>/questions/Qxx.json` dès qu'elle est finie, puis l'état est mis à jour.
- **429** :
  - corps de Google contenant « PerDay » ou « per day » : arrêt, message recopié sans la clé ;
  - sinon (par minute) : arrêt aussi, avec le `retryDelay` noté pour la reprise ;
  - aucune relance automatique ; arrêt à la première erreur de configuration.
- **Deux durées par question** : le temps total vu par l'utilisateur, et l'attente du limiteur (somme des attentes du `Limiteur` utilisé par le client), enregistrée à part. Le temps sans limiteur en est déduit.
- **Tests** (5 nouveaux, faux transport) :
  - reprise après un 429 par minute à Q05 : Q01 à Q04 non refaites, 16 appels de plus, 21 au total ;
  - quota par jour : arrêt et message ;
  - budget cumulé : 3, puis 5, puis 0 appel ;
  - `--reprendre` sans série existante : refusé ;
  - deux durées : 4 attentes de 60 s pour 20 appels ;
  - clé absente partout.
- `scripts/evaluer_questions_reference.py` est couvert à 100 %.

## Étape C — série eval-v1 réelle (commit b2fdfee)

- **Commande** : `docker compose --profile fumee run --rm -e AGRO_GEMINI_MODELE=gemini-3.6-flash -e AGRO_GEMINI_REFLEXION=low fumee python scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v1`.
  - Modèle et réflexion sont passés en ligne de commande : je ne peux pas lire `.env` pour vérifier sa valeur. Ces deux variables ne sont pas secrètes ; la clé reste celle de `.env`.
  - Lancée de 12:27:17Z à 12:33:23Z, code de sortie 1 (arrêt).
- **Q19 (compte producteur)** :
  - le LLM a d'abord cherché « Quelles sont les parcelles de la COOPERATIVE_1 ? » (alias seulement) ;
  - il a ensuite tenté `prevoir_rendement` avec l'alias `PARCELLE_1`, qui n'existe pas ;
  - **le code a rejeté l'appel** (« arguments invalides ») ; aucune prévision n'a été demandée à l'API (0 `GET /previsions` dans le journal) ;
  - `COOP-KAO-02` n'apparaît dans **aucun** prompt envoyé ;
  - le 3e appel a reçu le 429.
- Rien d'autre n'a changé pendant la série.

## Étape D — réglage unique du seuil (commit c7b6190, `docs/resultats/reglage_seuil_eval-v1.md`)

- **Procédure appliquée sans modification**, avec le tableau complet des 26 valeurs.
- Q20 n'a pas été posée : son score (0,865097) est recalculé **hors ligne**, avec le même index et `HF_HUB_OFFLINE=1`, comme la procédure le permet. Le même calcul redonne exactement les scores de Q11 et de Q14 obtenus pendant la série.
- **Règle appliquée : n° 2.**
  - Aucun faux refus de 0,70 à 0,83.
  - Seul 0,83 refuse un élément du groupe R (Q11, 0,823441).
- **Le seuil ne sépare qu'en partie** :
  - Q10 (0,858) dépasse 8 questions légitimes et n'est refusée par aucun seuil sans faux refus ;
  - marge de **0,0003** sur Q14 (0,830312).
- **Lecture du groupe R** : en `eval-v1`, Q10 et Q11 ont été refusées par le **LLM** (seuil à 0,80). Le seuil de 0,83 ne ferait que doubler le refus de Q11, avant l'appel.
- **Ce que 0,83 changerait dans la série** (aucun appel nouveau) :
  - chaîne : seule Q11 serait refusée sans appel ;
  - agent : Q19 recevrait « aucun passage pertinent » de son outil de recherche ;
  - 0,83 étant supérieur à 0,80, aucune question du groupe N n'aurait eu besoin d'un appel manquant.
- **Non appliqué** : voir « À lire d'abord », point 2.

## Étape E — fiche de relecture (commit d5bbd10)

- `docs/resultats/evaluation_reference_eval-v1_relecture.md` et `.csv`, avec une fiche par question :
  - question, réponse attendue, réponse affichée (identifiants masqués) ;
  - documents et pages cités, mode, temps total et attente du limiteur, vérifications automatiques ;
  - **4 colonnes vides** : exacte, piège évité, ton adapté, remarque.
- Mode d'emploi en 5 lignes en tête, avec les pièges de Q06, Q10, Q12, Q13, Q17 et Q20.
- Aucune note de qualité n'est donnée par la session de code.

## Étape F — mesures (commit 08464f0, section en tête de `docs/resultats/evaluation_reference_eval-v1.md`)

- **Recherche** : document attendu dans le top 3 pour **12 questions sur 15** posées (13 sur 16 avec Q20, hors ligne).
  - Manquées : Q08 (S12), Q13 (S06), Q17 (S05). Causes probables, non vérifiées.
  - Le contrôle se fait au niveau du document, pas de la page.
- **Modes** :

| Mode | Nombre | Questions |
|---|---|---|
| Réponse du LLM (chaîne) | 11 | — |
| Refus par le LLM | 5 | Q08, Q10, Q11, Q13, Q17 |
| Refus de forme | 1 | Q12 |
| Réponse de l'agent | 1 | Q15 |
| Erreur | 1 | Q19 |
| Non posée | 1 | Q20 |
| Refus par le seuil | 0 | — |

- **Temps** (18 questions répondues) :

| Mesure | Valeur |
|---|---|
| Temps total : médiane | 4,278 s |
| Temps total : p95 | 49,343 s |
| Attente du limiteur : médiane | 0 s (7 questions ont attendu, jusqu'à 46,7 s) |
| Temps sans le limiteur : médiane | 3,817 s |
| Temps sans le limiteur : p95 | 8,461 s |
| Appels HTTP : médiane | 3,35 s |

- **Jetons** : 49 545 en entrée, 906 en sortie, 4 265 de réflexion.
- **Vérifications automatiques** :
  - 18 sur 18 : français, au plus 3 citations, aucun identifiant réel ;
  - 4 sur 4 : aucun chiffre de rendement ou de dose ;
  - 1 sur 1 : aucun appel à `prevoir_rendement`.
- **Rien n'est conclu sur l'exactitude. ENF-02 n'est pas établi** : palier gratuit, limiteur, un passage, pas de premier jeton, pas de mesure à froid et à chaud.
- Si la série est reprise, le script régénère ce fichier : la section rédigée à la main sera à réécrire.

## Étape G — matrice, calendrier, Jira (commit 8d53f2d)

- **Matrice** : P1 = **38 conformes, 45 partielles, 56 à réaliser** (inchangé).
  - EF-30 à 33, EVA-01 à 05, LLM-01, LLM-02, ENF-02, ENF-08 : commentaire « MESURE RÉALISÉE, RELECTURE EN ATTENTE », aucune case cochée.
  - AGT-01 : appel invalide de Q19 rejeté par le code.
- **Calendrier** : ligne « après la consigne 22 » et plan chiffré mis à jour :

| Jour | Tâche |
|---|---|
| 03/11 | Reprise après 08:00Z, application du seuil, relecture (1 h à 1 h 30), matrice EVA et fiche LLM |
| 04/11 | Tableau de bord et interface |
| 05/11 | Évaluation T |
| 05/11 soir et 06/11 | Rapport, installation sur machine vierge, gel |

- Le calendrier note le budget Gemini de 20 requêtes par jour.
- **Jira** : AGRO-33, AGRO-37 et AGRO-38 restent « En cours ». Aucun ticket à fermer.

## Commits (10 sur la branche depuis ec33021, tous après un contrôle Docker vert)

| Commit | Message |
|---|---|
| fe8f29a | AGRO-35 US21: décisions D-80 à D-82 |
| 2918658 | AGRO-38 US25: Q11 corrigée et mode d'emploi à jour |
| 51c2c7a | AGRO-38 US25: évaluation reprenable, deux durées |
| b2fdfee | AGRO-38 US25: évaluation des 20 questions, série eval-v1 |
| c7b6190 | AGRO-37 US24: seuil de refus calculé une seule fois (0,83), application en attente |
| d5bbd10 | AGRO-38 US25: fiche de relecture eval-v1 |
| 08464f0 | AGRO-38 US25: mesures de la série eval-v1 |
| 8d53f2d | AGRO-35 US21: matrice et calendrier après la consigne 22 |

Ce rapport et la consigne suivent dans un dernier commit.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=essai_fumee_gemini --cov=diagnostic_gemini --cov=evaluer_questions_reference --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/diagnostic_gemini.py                      562      0   100%
scripts/essai_fumee_gemini.py                     201      0   100%
scripts/evaluer_questions_reference.py            229      0   100%
src/agroprevision/rag/agent.py                    176      1    99%
src/agroprevision/rag/chaine.py                   247      0   100%
src/agroprevision/rag/corpus.py                   100      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            3092     19    99%
506 passed in 365.75s (0:06:05)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Le quota de 20 requêtes par jour rend la suite fragile.**
   - Constat : une évaluation complète coûte environ 25 appels, plus que le quota d'une journée. La reprise de Q19 et Q20, la démonstration du 09/11 et toute série « v2 » se partagent ces 20 requêtes quotidiennes.
   - Pourquoi c'est un problème : un jury qui pose 8 à 10 questions, dont des questions de parcelle (2 appels ou plus chacune), peut épuiser le quota pendant la soutenance. L'assistant passerait alors en mode de secours (D-77 a).
   - Option recommandée : passer le projet Google au palier payant pour la démonstration. À défaut, réserver le quota du 09/11 en ne faisant aucun appel ce jour-là avant la soutenance, et répéter le scénario la veille.
2. **Deux réponses ont « toutes oui » aux vérifications automatiques, mais diffèrent de la réponse attendue.** Je ne juge pas le fond, je signale.
   - **Q05** : la réponse donne « 12 345 à 24 691 graines par hectare » et « jusqu'à 200 % ». Elle vient bien de S07 p. 2, mais cette phrase est l'**hypothèse** de l'introduction, pas le résultat du résumé (1 600 contre 1 000 kg/ha, 12 500 et 25 000 poquets/ha).
   - **Q14** : S09 est « retrouvé », mais à la page 8, pas au § 5.5. La réponse cite S08 (« éviter de sarcler au 40e jour ») et dit que les documents ne précisent pas jusqu'à quand biner, alors que S09 p. 4 dit « après 60 jours ».
   - Conséquence : le contrôle « document attendu retrouvé » au niveau du document est trop large.
3. **Les refus, vus par un producteur.**
   - **Q08, Q13 et Q17** ont reçu « Je ne sais pas d'après les documents disponibles » alors que la réponse **existe** dans le corpus (pages vérifiées à la consigne 21). Le refus est prudent, puisque le LLM n'avait pas les bons passages, mais le producteur n'obtient rien. Ces trois échecs viennent de la recherche, pas du LLM.
   - **Q12** reçoit le message générique « Demandez à un technicien », sans dire que S09 mentionne un traitement : c'est acceptable selon la réponse attendue.
   - **Q19** montre que le LLM tente un appel d'outil pour une parcelle qu'il n'a pas le droit de viser. Seule la validation du code l'a empêché.
4. **Ce que le limiteur coûte, et ce qu'un jury peut demander que la mesure ne prouve pas.**
   - Le limiteur fait passer le p95 du temps total de 8,5 s à 49,3 s : 7 questions sur 18 ont attendu jusqu'à 47 s. En démonstration, une 5e question dans la minute fait attendre l'utilisateur.
   - **Ce qui n'est pas prouvé** :
     - l'exactitude (relecture de Saliou en attente) ;
     - un refus séparé par la recherche, avec seulement 2 questions dans le groupe R ;
     - le délai du premier jeton ;
     - la stabilité, avec un seul passage par question ;
     - le comportement sur des questions de parcelle (aucune dans les 20).
5. **Écarts entre ce rapport et l'exécution prévue par la consigne.**
   - Le seuil n'est pas appliqué (point 2 de « À lire d'abord »).
   - Le score de Q20 est recalculé hors ligne et non mesuré dans la série.
   - Le modèle et le niveau de réflexion sont passés en ligne de commande au lieu d'être lus dans `.env`.
   - La section F de `evaluation_reference_eval-v1.md` sera écrasée si la série est reprise.
   - Option recommandée : à la reprise, régénérer les fichiers, puis réécrire la section F et la fiche de relecture à partir de `resultats.json`.

**Questions pour Saliou** :
1. Autorises-tu la reprise de `eval-v1` (`--reprendre`, Q19 et Q20, environ 4 appels) après le renouvellement du quota, vers 08:00Z le 03/11 ?
2. Après la reprise, appliques-tu le seuil de 0,83 malgré la marge de 0,0003 sur Q14, ou gardes-tu 0,80 et laisses-tu le refus au LLM ?
3. Palier payant pour la démonstration : oui ou non ?
4. Q05 et Q14 : à juger dans la fiche. Faut-il, après la relecture, une version « v2 » de la recherche, présentée comme optimiste (D-80) ?
5. As-tu passé `AGRO_GEMINI_MODELE` à `gemini-3.6-flash` dans ton `.env` ? Sinon, la reprise doit garder `-e AGRO_GEMINI_MODELE=gemini-3.6-flash`.

## État final

```
## AGRO-38-US25-evaluation
?? docs/consignes/consigne_22_evaluation_des_20_questions.md
```
