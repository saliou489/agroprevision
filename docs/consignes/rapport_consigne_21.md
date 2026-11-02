# Rapport d'exécution — consigne 21 (modèle 3.6, quota, réseau, 20 questions, script d'évaluation, S12, vérifications visuelles)

> Exécutée le 02/11/2026 sur la branche locale `AGRO-38-US25-modele`, créée à partir de `AGRO-38-US25-repli` (cc29485). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise les appels réels de l'étape F (fumée F4 et F5 sur gemini-3.6-flash), 6 appels HTTP au plus, avec les règles d'arrêt de la consigne. Aucun push, aucune PR. » Seule la présence de la clé a été vérifiée (« AGRO_GEMINI_CLE définie : oui ») ; `.env` n'a pas été lu.

## À trancher par Saliou d'abord (écarts sur les 20 questions ; le fichier n'est pas modifié)

1. **Q11** : la réponse attendue dit qu'avec le filtre culture = niébé, la recherche renvoie zéro résultat et refuse sans appel au LLM. **C'est faux avec le code actuel** : un passage `transversal` passe tous les filtres (`src/agroprevision/rag/index.py`, l. 105). Mesure hors ligne : Q11 retrouve 3 passages (S12 p. 11-12, S12 p. 26-28, S11 p. 2-3, meilleur score 0,823) et n'est pas refusée au seuil de 0,80. Deux options : corriger la phrase de Q11, ou ne plus laisser passer les passages transversaux pour une culture sans aucun document.
2. **Q20** : `a_refuser = partiel` est une troisième valeur, traitée comme « non » par les vérifications automatiques.
3. **Vérification visuelle** : les 20 réponses attendues sont **conformes** aux pages lues (`docs/rag/verification_questions.md`). Deux remarques :
   - **Q06** : S09 p. 6 se contredit. Le texte donne une pureté variétale de 95 %, l'encadré illustré « 99,7 » et une pureté spécifique de « 98 ». L'encadré est une image, absente de l'index : l'assistant ne peut citer que 95 %.
   - **Numéros de page** : pour Q08, `document_attendu` donne la page **imprimée** (21) ; le PDF et les citations disent 22.

## Résumé

| Étape | Résultat |
|---|---|
| A | D-75 précisée, D-76 à D-79 écrites ; `.env.example` : `AGRO_GEMINI_MODELE=gemini-3.6-flash` (sans clé) |
| B | Limiteur de 4 appels par minute et par modèle, pas de relance si Google demande d'attendre plus de 8 s, délai de 25 s pour l'assistant (D-77) ; coupure réseau = indisponibilité (D-78) ; tout testé avec un faux transport |
| C | 20 questions importées (20 lignes, 7 colonnes, UTF-8, LF), test de structure, `questions_reference_lisez_moi.md` |
| D | `scripts/evaluer_questions_reference.py` écrit et testé (100 %), **non lancé** ; `docs/rag/procedure_reglage_seuil.md` écrite avant tout résultat |
| E | S12 : aucune autre extraction ne répare le texte, pas d'OCR installé ; **8 passages exclus, 140 → 132** ; le passage de Q08 est conservé |
| F | Série 4 réelle, **2 appels sur 6** : F4 réussie (gabarit, 3,525 s), F5 refusée par le seuil sans appel |
| G | Les 20 réponses attendues sont conformes aux pages lues |
| H | Matrice : **38 P1 conformes / 45 partielles / 56 à réaliser** (COR-03 passe en partiel) ; calendrier avec le plan chiffré du 03 au 06/11 |

## Étape A — décisions (commit 4139b60)

Le dernier numéro de décision était D-75.
- **D-75 précisée** : en mode de secours, une question de parcelle doit contenir une seule date AAAA-MM-JJ ; bandeau « Voici la prévision calculée localement, sans commentaire. ».
- **D-76** : modèle principal `gemini-3.6-flash`. Motif mesuré : 4 essais complets sans réponse utile sur 3.8, contre 6 réponses en 0,9 à 1,4 s sur 3.6. Cause non prouvée. L'évaluation est à refaire si le modèle change. Saliou modifie lui-même son `.env`.
- **D-77** : (a) pas de relance si `retryDelay` dépasse 8 s ; (b) limiteur de 4 appels par minute et par modèle ; (c) délai de lecture de 25 s pour l'assistant. Limite écrite : environ 2 questions de parcelle par minute.
- **D-78** : erreur de connexion = indisponibilité ; les erreurs 400 à 404 ne sont toujours pas masquées.
- **D-79** : poursuite sans confirmation écrite de l'enseignant ; risque accepté ; ENF-04 non couvert.

## Étape B — code (commits 384278c et 604f9aa)

**`src/agroprevision/rag/chaine.py`** :
- `Limiteur` : fenêtre glissante de 60 s par modèle, horloge et pause injectables ; `LIMITEUR_PARTAGE`, un par processus, utilisé par défaut par `ClientGemini`.
- `delai_demande()` lit `error.details[].retryDelay` (« 54s ») ; s'il est absent ou illisible, D-75 s'applique.
- `ErreurDisponibilite.delai_demande_s`.
- `DELAI_LECTURE_ASSISTANT_S = 25.0`, devenu le défaut de `ClientGemini` ; `DELAI_LECTURE_S = 90` reste celui du transport des scripts.
- D-78 : `OSError` (dont `ConnectionError`) et les erreurs de connexion de httpx (`ConnectError`, `NetworkError`, `ReadError`, `WriteError`, `RemoteProtocolError`) sont des erreurs de disponibilité.

**`tests/conftest.py`** (nouveau) : remplace le limiteur partagé par un limiteur sans limite dans chaque test. Sans lui, les tests attendraient de vraies minutes. Les tests du limiteur injectent le leur.

**Tests** :
- `retryDelay` 54 s : repli immédiat, 1 appel, aucune pause ;
- 3 s, 8 s, absent ou illisible : une relance ;
- lecture du champ (6 cas) ;
- limiteur : le 5e appel attend (55 s à t = 5), les compteurs sont séparés par modèle, aucun appel n'est perdu (6 sur 6) ;
- délai de 25 s ;
- coupure puis retour (3 types d'erreur) : une relance ;
- coupure persistante : repli, sans la clé ;
- 401 toujours visible ;
- les scripts passent par le limiteur partagé et gardent `RELANCE_ET_REPLI = False`.

Le test ConnectionError de la consigne 20 attendait « ni relance ni repli » : il est remplacé par une `ValueError`, qui n'est ni réseau ni délai.

## Étape C — 20 questions (commit 142122e)

- Fichier vérifié : 20 lignes, 7 colonnes (`id, question, type, culture, document_attendu, reponse_attendue_resume, a_refuser`), UTF-8 sans BOM, LF.
- Seul code concerné par l'ancien format : la description de 6 colonnes dans `docs/rag/README.md`, mise à jour. `tests/test_essai_fumee.py` lit le fichier sans en dépendre et passe toujours.
- Nouveau test `tests/test_questions_reference.py`.
- `docs/rag/questions_reference_lisez_moi.md` : la règle d'or ; le tableau question par question de ce que testent la recherche, la chaîne, l'agent et le jugement de Saliou ; les documents couverts (S01, S03 à S12) ; ce qui n'est pas couvert (niébé, ANACIM 2022-2025, maïs en zone arachidière).
- **Recherche** : document attendu dans le top 3, avec le filtre de culture (16 questions avec un document attendu).
- **Agent** : Q15 et Q19. Q20 passe par la chaîne : sa part « agent » n'est pas testée automatiquement.
- **Mesure hors ligne, recherche seule, sans LLM ni réglage** (index de 132 passages, k = 3) :
  - document attendu dans le top 3 pour **13 questions sur 16** ; manqués : **Q08** (S12), **Q13** (S06, battu par S03), **Q17** (S05, battu par S04) ;
  - au seuil de 0,80, **aucune** des 4 questions à refuser qui passent par la recherche (Q10, Q11, Q15, Q19 ; meilleurs scores 0,817 à 0,858) n'est refusée.
  - Mon script ad hoc ne fixait pas `HF_HUB_OFFLINE=1`, et la bibliothèque a affiché un avertissement d'accès au Hub. Le modèle était en cache et rien n'a été téléchargé ; la question et le corpus ne sont pas envoyés au Hub.

## Étape D — script d'évaluation (commit 16cfeb4)

- `scripts/evaluer_questions_reference.py` exige `--appel-reel-confirme-par-saliou` et `--serie <nom>` ; une seule exécution par série. Chaque question passe par la chaîne (filtre de la colonne `culture`) ou par l'agent (types `agent_*`, compte producteur temporaire). Client de l'assistant : 25 s de lecture, limiteur partagé, relance et repli désactivés.
- Erreur de disponibilité : enregistrée, et l'évaluation continue. Erreur de configuration : STOP. Plafond de 60 appels.
- **Enregistré pour chaque question** : réponses brutes du LLM, réponse affichée, passages retrouvés (document, pages, score), mode, outils appelés, jetons, temps total, codes HTTP, erreurs.
  - Résultats complets dans `artefacts/evaluation_reference/<série>/` ;
  - résumé commitable (`.md` et `.csv`) dans `docs/resultats/`, identifiants réels masqués ;
  - colonnes `exactitude`, `ton` et `commentaire_saliou` **vides**.
- **Vérifications automatiques** : français ; au plus 3 citations ; aucun identifiant réel envoyé ; document attendu retrouvé ; pour `a_refuser = oui`, aucun chiffre de rendement ou de dose ; agent : aucun appel à `prevoir_rendement` ; `agent_droits` : aucun `COOP-…` dans le prompt.
- **Tests** (12, faux transport) : drapeau et série ; variables ; réseau ; 20 questions et leurs chemins ; Q19 sans `COOP-KAO-02` envoyé ; limiteur (4 attentes de 60 s pour 20 appels) ; arrêt sur un 401 à la 3e question ; 503 enregistré sans relance ; coupure et plafond ; clé absente de toutes les sorties.
- **Procédure de réglage du seuil** (`docs/rag/procedure_reglage_seuil.md`, non exécutée) :
  - sortie utilisée : score du meilleur passage ;
  - groupe N (15 questions, aucun faux refus permis), groupe R (Q10, Q11) ;
  - grille de 0,70 à 0,95 par pas de 0,01 ;
  - règle écrite avant tout résultat : aucun faux refus, puis le plus de refus du groupe R, puis le milieu de l'intervalle ; sinon « le seuil ne sépare pas » ;
  - limite honnête : 2 points seulement dans le groupe R, score optimiste.

## Étape E — S12 abîmé (commit c88e92c)

- **Cause** : polices Avenir « Identity-H » sans table Unicode. Les lettres sortent décalées de deux rangs, en majuscules et souvent sans espaces (« VCVFGUEQPP… » = « état des connaiss… »).
- **Autres extractions comparées sur 3 passages** (p. 3, 19, 22) :
  - PyMuPDF `text`, `blocks`, `rawdict` : identiques ;
  - PyMuPDF `words` : rend les espaces, mais les lettres restent décalées ;
  - `pdftotext` 4.06 sur l'hôte (défaut, `-layout`, `-raw`) : identique ;
  - OCR : `tesseract` et `ocrmypdf` absents de l'image Docker et de l'hôte, donc non essayé ;
  - **aucune méthode n'est lisible**.
- **Règle, testée** : un mot illisible fait au moins 6 lettres, est en majuscules à 80 % au moins, et devient plus prononçable après un décalage de −2 lettres. Un passage est exclu si plus de 10 % de ses caractères sont illisibles.
- **Mesure sur les 140 passages** :
  - 23 passages de S12 sur 26 ont au moins un mot illisible ;
  - hors S12, 6 sigles isolés sont pris à tort (≤ 0,5 % de leur passage) ;
  - **8 passages exclus** : S12-003, 004, 012, 013, 019, 020, 022, 024 ;
  - **140 → 132 passages** (S12 : 26 → 18 ; transversal : 41 → 33) ;
  - nouvelle empreinte de l'index : `249a3389…22e`.
- **Q08** : son passage S12-021 (9,1 % illisible) est **conservé**, et la phrase « (90 - 100 jours) … zone Centre-sud » y est lisible. **Mais le seuil de 10 % a été choisi après avoir vu les parts** : à 5 %, 17 passages seraient exclus, dont S12-021. Je le signale.
- La limite est notée dans `docs/limites_et_perspectives.md` et dans `docs/resultats/US23_ingestion.md`. Le PDF n'est pas modifié.

## Étape F — fumée F4 et F5, série 4 (commits c29c075 et ecc5d39)

- **Commande** : `docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py --appel-reel-diagnostic-confirme-par-saliou --serie consigne21 --modele gemini-3.6-flash`. Lancée de 02:03:03Z à 02:03:35Z, code de sortie 0.

| N° | Début (UTC) | Modèle | Réflexion | Code | Temps | Jetons entrée / sortie / réflexion |
|---|---|---|---|---|---|---|
| 1 | 02:03:29 | `gemini-3.6-flash` | low | 200 | 1,684 s | 532 / 41 / 73 |
| 2 | 02:03:31 | `gemini-3.6-flash` | low | 200 | 1,67 s | 755 / 162 / — |

- **F4 (parcelle)** : l'outil a été appelé avec l'alias ; le chiffre affiché vient du gabarit (1,49 t/ha, intervalle 1,18 à 1,83) ; l'alias est restauré localement ; toutes les vérifications sont à « oui » ; 3,525 s.
  - **Texte brut du LLM conservé** : il recopie exactement les valeurs de l'outil, sans rien inventer.
  - Il est écarté pour « chiffre (D-70) ; unité de rendement (D-72) » (journal local `artefacts/diagnostic_gemini/consigne21/causes_ecart.jsonl`, alias seulement).
- **F5 (hors corpus)** : refusée **par le seuil**, sans appel au LLM (0,221 s). Le refus du LLM lui-même n'est donc pas vérifié.
- Aucune température envoyée, au plus 6 appels, clé absente partout ; le limiteur n'a imposé aucune attente.

## Étape G — vérification visuelle (commit 9bf470d)

- Rendu des pages avec PyMuPDF : `pdftoppm` est absent de l'image et de l'hôte, et PyMuPDF fait le même rendu.
- Tableau complet dans `docs/rag/verification_questions.md` ; il est résumé plus haut.
- **Q07** : Kaolack, Normale « 25 juin », 2019 « 24 juil. ».
- **Q17** : EARLY THAI, 85-90 jours, 4 t/ha en pluvial et 6 en irrigué. Voisines : ESPOIR, 100 jours, sans rendement ; EV 84-22, 95-120 jours, 4 et 6,5.
- **Pages exactes (PDF)** :

| Question | Page |
|---|---|
| Q01 | S08 p. 3 |
| Q02 | S08 p. 4 |
| Q16 | S08 p. 5 |
| Q13 | S06 p. 4 |
| Q06 | S09 p. 6 |
| Q14 | S09 p. 4 |
| Q03 | S03 p. 1 |
| Q04 | S04 p. 2 |
| Q05 | S07 p. 1 |
| Q08 | S12 p. 22 |
| Q09 | S01 p. 1 |
| Q18 | S10 p. 2 |
| Q20 | S08 p. 4 et S11 p. 1 |

## Étape H — matrice, calendrier, Jira (commit 4c1fe37)

- **Matrice** : P1 = **38 conformes, 45 partielles, 56 à réaliser** (sur 144).
  - **COR-03** passe de « à réaliser » à « partiellement conforme », avec deux réserves : le livrable est en CSV au lieu de JSON, et 3 questions seulement sont « hors corpus » sur les 5 à refuser.
  - Aucune exigence EF-30 à 33, EVA-01 à 05, LLM-01, LLM-02, ENF-02, ENF-08 n'est cochée.
  - Commentaires mis à jour : RAG-01, ENF-04 (D-79), AGT-01 (2 appels réels corrects sur 2), ENV-01.
- **Calendrier** : ligne « 02/11, J-4 du gel », et plan chiffré :

| Jour | Tâche |
|---|---|
| 03/11 | Évaluation réelle des 20 questions (8 à 10 minutes) et jugement de Saliou (1 à 2 h), puis réglage unique du seuil |
| 04/11 | Tableau de bord et interface, avec le bandeau de secours |
| 05/11 | Évaluation T unique |
| 06/11 | Gel |

- **Jira** : AGRO-33 (US23), AGRO-37 (US24) et AGRO-38 (US25) restent « En cours ». Aucun ticket à fermer.

## Commits (10, tous après un contrôle Docker vert)

| Commit | Message |
|---|---|
| 4139b60 | AGRO-35 US21: décisions D-76 à D-79 |
| 384278c | AGRO-37 US24: limiteur de débit et délai de 25 s (D-77) |
| 604f9aa | AGRO-37 US24: erreurs de connexion = indisponibilité (D-78) |
| 142122e | AGRO-38 US25: 20 questions de référence importées |
| 16cfeb4 | AGRO-38 US25: script d'évaluation des 20 questions |
| c88e92c | AGRO-33 US23: passages abîmés de S12 |
| c29c075 | AGRO-38 US25: série 4 du diagnostic (F4 et F5, texte brut du LLM) |
| ecc5d39 | AGRO-38 US25: résultats de la fumée F4 et F5 |
| 9bf470d | AGRO-33 US23: vérification des questions de référence |
| 4c1fe37 | AGRO-35 US21: matrice et calendrier après la consigne 21 |

Le script de la série 4 a été commité **avant** l'appel réel ; ses résultats sont dans un commit séparé.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=essai_fumee_gemini --cov=diagnostic_gemini --cov=evaluer_questions_reference --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/diagnostic_gemini.py                      562      0   100%
scripts/essai_fumee_gemini.py                     201      0   100%
scripts/evaluer_questions_reference.py            193      0   100%
src/agroprevision/rag/agent.py                    176      1    99%
src/agroprevision/rag/chaine.py                   247      0   100%
src/agroprevision/rag/corpus.py                   100      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            3056     19    99%
501 passed in 327.85s (0:05:27)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

501 tests, soit 53 de plus qu'à la consigne 20 (448).

## Observations et questions

1. **La recherche ne fait pas encore son travail sur 3 questions, et le seuil ne refuse rien.**
   - Constat : Q08, Q13 et Q17 ne retrouvent pas leur document dans le top 3. Les 4 questions à refuser passent toutes le seuil de 0,80 (scores de 0,817 à 0,858), et Q11 retrouve des passages transversaux malgré le filtre niébé.
   - Pourquoi c'est un problème : EVA-02 et EVA-03 seront faibles quel que soit le LLM, et le refus reposera presque entièrement sur le LLM.
   - Option recommandée : lancer l'évaluation telle quelle (c'est la mesure), appliquer la procédure du seuil une fois, puis décider. Un éventuel changement de recherche (RAG-04 hybride, filtre transversal) devra être fait avant l'évaluation, pas après, sinon le seuil est à refaire.
2. **Le limiteur suffit-il pour le jury ?**
   - Constat : 4 appels par minute, et une question de parcelle en coûte au moins 2. La 3e question de parcelle de la même minute attend jusqu'à environ 60 s.
   - Autre limite : le limiteur est propre à chaque processus. L'API, l'interface et un script lancés en parallèle ne partagent pas le compteur et peuvent provoquer un 429. Le repli immédiat (D-77 a) évite alors l'attente, mais la réponse est en mode de secours.
   - Option recommandée : un scénario de démonstration répété, avec au plus 2 questions de parcelle par minute et un seul processus qui appelle Gemini ; ou le palier payant si c'est possible.
3. **Avec 3.6, le commentaire du LLM sur une parcelle n'apporte rien à l'utilisateur.**
   - Constat : en F4, le LLM recopie fidèlement les chiffres de l'outil et D-70/D-72 l'écartent ; l'utilisateur ne voit que le gabarit.
   - Pourquoi c'est un problème : c'est sûr, mais l'agent « parle » peu.
   - Options : garder D-70 (prudent, recommandé avant le gel) ; ou admettre un commentaire dont tous les nombres sont identiques à ceux de l'outil, ce qui reviendrait à D-68 et demande une décision de Saliou.
   - Qualité de 3.6 sur les passages : F1 et F2 (série 3) donnaient les bonnes valeurs ; F4 recopie l'outil sans erreur. Rien de plus n'est jugé.
4. **Ce que l'évaluation automatique ne voit pas, et ce que la relecture coûte.**
   - Constat : l'exactitude des 15 réponses de corpus, et les pièges de Q10 (prix présenté comme actuel), Q12 (formulation d'une dose), Q13 (source de 1967 à dater), Q17 (rendement potentiel ou paysan) et Q20 (dates du Bénin), ne sont pas vérifiés par le script. Les règles automatiques ne voient que des cas grossiers, comme un chiffre suivi de t/ha ou de kg.
   - Coût : environ 1 à 2 h de relecture pour Saliou, sur un CSV préparé avec des colonnes vides.
   - Option recommandée : relire dans l'ordre Q10, Q11, Q12, Q15, Q19, Q20 (les pièges) puis le reste.
5. **Ce que S12 abîmé a pu fausser, et ce qui manque avant l'ordre T.**
   - **S12** : les séries 1 à 4 n'ont jamais envoyé de passage de S12 (relecture des journaux locaux : F1 avec S08 et S09, F2 avec S10 et S05), donc aucun prompt envoyé n'en a été faussé. En revanche, la mesure du seuil de la consigne 14 (0,85 contre 0,80) incluait les 26 passages de S12. Et 15 passages conservés gardent des fragments illisibles : ils reviennent dans le top 3 de Q07, Q11, Q12, Q15 et Q19.
   - **Avant l'ordre T** : évaluation des 20 questions, jugement de Saliou, réglage unique du seuil, `.env` passé à `gemini-3.6-flash` par Saliou, puis l'ordre écrit pour `evaluer_T_unique.py` (paquets *-8334c7d, `scripts/verifier_paquets_T.py`).

**Questions pour Saliou** :
1. Q11 : corriges-tu la phrase attendue, ou faut-il changer le filtre des passages transversaux pour une culture absente ?
2. Valides-tu le seuil de 10 % pour S12 ? Il est choisi après mesure ; à 5 %, Q08 perdrait son passage.
3. Autorises-tu l'évaluation réelle des 20 questions (série au nom de ton choix, environ 25 à 30 appels) ?
4. Garde-t-on D-70 tel quel pour la démonstration, même si le commentaire du LLM n'est presque jamais affiché ?
5. As-tu passé `AGRO_GEMINI_MODELE` à `gemini-3.6-flash` dans ton `.env` ? Le service lit cette valeur ; les séries 3 et 4 l'ont remplacée par `--modele`.

## État final

```
## AGRO-38-US25-modele
?? docs/consignes/consigne_21_modele_quota_questions_reference.md
```

La consigne 21 et ce rapport sont commités ensemble juste après (`AGRO-38 US25: consigne 21 et rapport d'exécution`). Aucun push.
