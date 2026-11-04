# Rapport d'exécution — consigne 23 (cache local, modèles de relais, reprise de eval-v1, plan de démonstration)

> Exécutée le 04/11/2026, de 14:28Z à environ 16:10Z, sur la branche locale `AGRO-38-US25-cache`, créée à partir de `AGRO-38-US25-evaluation` (c3e0fd2). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise les appels réels des étapes D et E, 10 appels HTTP au plus, uniquement après 08:00Z le 03/11/2026 (vérifie l'heure avec date -u), avec les règles d'arrêt de la consigne. Modèle de relais à essayer : gemini-3.5-flash-lite. » Heure vérifiée : `date -u` donnait 2026-11-04T14:28:48Z au début.

## À lire d'abord

1. **Aucun appel réel n'a eu lieu : 0 sur 10.** Les étapes D.2 (reprise de Q19 et Q20) et E (essai du modèle de relais) n'ont **pas** pu se faire.
   - Au début de la consigne, Docker Desktop était arrêté. Je l'ai démarré.
   - Ensuite, **les conteneurs n'avaient plus d'accès sortant**. À 15:23Z, le script d'évaluation s'est arrêté avant tout appel : « Arrêt : le conteneur ne peut pas joindre generativelanguage.googleapis.com:443 (OSError). Aucun contournement. » (code 5). La série `eval-v1` n'a rien compté : 1 tentative, 21 appels, inchangés.
   - **Diagnostic, connexion TCP seule et sans requête HTTP** :
     - dans un conteneur, la résolution de noms marche, mais `connect` répond `[Errno 101] Network is unreachable`, y compris sur le réseau `bridge` par défaut et avec une image neuve (`python:3.12-slim`) ;
     - le conteneur a bien une route par défaut (via 172.17.0.1) ;
     - depuis l'hôte, la même connexion réussit.
   - Nouveaux essais à 15:3xZ et 15:45:33Z : même erreur.
   - **Je n'ai pas redémarré Docker Desktop.** Les conteneurs d'un autre projet tournent (`project_hospital-*`, dont une base de données) et seraient arrêtés. Ce choix te revient (question 1).
2. **Tes fichiers de relecture ont été modifiés pendant la consigne.**
   - À 14:28Z, `git status` les montrait inchangés ; à 15:23Z, ils étaient modifiés dans l'arbre (90 lignes changées par fichier), sans doute ton remplissage.
   - **Je n'y ai pas touché, je ne les ai ni régénérés ni commités** (vérifié : aucun commit de la consigne ne les contient).
   - Deux sauvegardes hors dépôt : `C:\Users\SERIGN~1\AppData\Local\Temp\claude\a7b4967e68e07a4c\f9d822a3-8def-4bb4-b70b-72f619dc032b\scratchpad\sauvegarde_relecture_20261104` (version de 14:28Z) et `…\scratchpad\sauvegarde_relecture_20261104T152508Z` (version de 15:2xZ).

## Étape A — décisions (commit 2f6829a)

- **D-83** : `SEUIL_PROVISOIRE` reste à 0,80. L'écart avec la procédure (qui donnait 0,83) est écrit tel quel, avec ses motifs :
  - marge de 0,0003 sur Q14 ;
  - le seuil ne sépare que Q11, déjà refusée par le LLM ;
  - un faux refus coûte plus qu'un refus par le LLM.

  La règle d'or est respectée : réglage calculé une fois, non-application documentée.
- **D-84** : cache local (clé, contenu, entrées admises et interdites, alias seulement, mode « cache », jamais dans les scripts de mesure).
- **D-85** : modèles de relais ; leurs réponses n'ont **pas** été évaluées sur les 20 questions, et le rapport comme l'interface doivent le dire.
- **D-86** : un 429 « par jour » n'est ni relancé ni attendu ; on passe au relais, puis au mode sans LLM.

## Étape B — cache local (commit f7a9edb)

- Nouveau module `src/agroprevision/rag/cache.py` (`CacheReponses`, `cle_cache`, `version_prompt`, `normaliser`) :
  - la clé est l'empreinte SHA-256 de la question pseudonymisée et normalisée, de la culture, des identifiants des passages, de la version du prompt (empreinte de `CONSIGNE_SYSTEME`), du modèle et de l'empreinte de l'index ;
  - un fichier JSON par clé, contenant seulement `texte`, `citations`, `modele` et `date_utc` ;
  - la question elle-même n'est jamais stockée.
- `repondre(…, cache=None, empreinte_index="")` :
  - **sans cache (défaut), le comportement est inchangé** ;
  - avec un cache, une clé connue renvoie le mode `cache`, sans appel ;
  - seule une réponse du LLM sans erreur ni refus est écrite. Le mode de secours, les refus, D-71/D-73, le seuil et l'agent n'y entrent jamais.
- Tests (`tests/test_cache.py`, 18) :
  - la clé est stable et normalisée ;
  - un changement de l'index, du modèle, du prompt, de la culture, des passages ou de la question change la clé ;
  - un faux LLM n'est appelé qu'une fois pour deux questions identiques ;
  - les entrées interdites ne sont jamais écrites ;
  - le cache ne contient que des alias et jamais la clé ;
  - les trois scripts de mesure ne contiennent ni `CacheReponses`, ni `cache=`, ni `--avec-cache`.

## Étape C — modèles de relais (commit 5fea8ab)

- `AGRO_GEMINI_MODELES_RELAIS` (vide par défaut) est lue par `ClientGemini` ; un nom invalide arrête le démarrage. Un exemple sans clé est dans `.env.example` (`gemini-3.5-flash-lite`), et la variable est passée au seul service `fumee` (`docker-compose.yml`).
- **Ordre** : modèle principal (relance unique de D-75, sauf 429 par jour ou `retryDelay` de plus de 8 s), puis chaque relais **une fois**, dans l'ordre, puis le mode sans LLM.
  - Une erreur de configuration d'un relais remonte telle quelle.
  - Le limiteur compte par modèle.
  - `relance=False` (scripts de mesure) désactive aussi les relais.
- La réponse (chaîne et agent) porte `modele` et `relais`.
- Tests (`tests/test_relais.py`, 13) :
  - sans relais, rien ne change ;
  - un quota par jour sur le principal passe au relais sans pause ;
  - ordre de la chaîne et chaque relais essayé une fois ;
  - quota par jour partout : mode sans LLM ;
  - erreurs 400 à 404 d'un relais non masquées ;
  - limiteur par modèle ;
  - l'agent porte le modèle du relais ;
  - la clé est absente des erreurs.

## Étape D — reprise de eval-v1

**D.1, code (commit 1d82eae)**, dans `scripts/evaluer_questions_reference.py` :
- l'ancien `evaluation_reference_<série>.md` est archivé sous `…_archive_<horodatage UTC>.md` ;
- une section « Mesures » est **générée** à partir de toutes les réponses de la série (répondues, modes, médiane et p95, attente du limiteur, jetons, vérifications, documents manqués) ;
- si la fiche de relecture existe, les questions posées dans l'exécution vont dans `…_relecture_<ids>.md/.csv` : la fiche de Saliou n'est jamais réécrite.

Tests : reprise avec archive, fiche principale intacte (marqueur conservé), fiche à part pour les questions reposées, mesures sur 20 réponses. Script couvert à 100 %.

**D.2, appel réel : NON FAIT** (voir « À lire d'abord »). Q19 n'a donc pas été reposée : on ne sait pas si l'agent retente une prévision sur un alias inventé. À la première passe, le code l'avait rejetée (« arguments invalides ») et un 429 avait interrompu la réponse : **l'utilisateur n'a rien vu de final**.

## Étape E — modèle de relais

- **Code (commit af9233a)** : nouvelle série courte `consigne23` dans `scripts/diagnostic_gemini.py` : F1 et F2, 3 appels au plus, `--modele` imposé, réflexion low, relance, repli et cache désactivés, limiteur actif, vérifications de la consigne 17. Sortie : `docs/resultats/essai_modele_relais.md`. Tests : série complète, et arrêt sur quota par jour avec le corps recopié sans la clé. Script couvert à 100 %.
- **Appel réel : NON FAIT** (réseau des conteneurs). **`docs/resultats/essai_modele_relais.md` n'existe donc pas.** Les limites de quota de `gemini-3.5-flash-lite` restent « non lues ».

## Étape F — plan de démonstration (commit 9d795b0)

`docs/demo/plan_demonstration.md` et `docs/demo/questions_demo.csv` (en-tête `id,question,culture` seulement, à remplir par Saliou).
- **Budget** : 20 requêtes par jour pour `gemini-3.6-flash` (seul chiffre lu chez Google) ; « non lu » pour les autres modèles.
- **Coût d'une question** : 1 appel pour une question documentaire, au moins 2 pour une question de parcelle, 0 pour une réponse en cache ou en mode de secours.
- **Préchargement du cache la veille** : 1 appel par question documentaire. Rien ne doit changer entre le préchargement et la démonstration.
- **Jour J** : aucun test réel avant la démonstration.
- **Si le quota est épuisé** : relais, puis bandeau de secours, avec la phrase à dire au jury.
- **Tableau** de ce que le cache, le relais et le secours changent et ne changent pas.

## Étape G — matrice, calendrier, Jira (commit 1fa9275)

- **Matrice** : P1 = **38 conformes, 45 partielles, 56 à réaliser**, inchangé.
  - Le lot G est noté « MESURE PARTIELLE (18 questions sur 20), RELECTURE EN ATTENTE ». Aucune exigence interdite n'est cochée.
  - ENF-02, ENF-08 et ENV-01 sont commentés.
- **Calendrier** : ligne « 04/11, J-2 du gel » et plan chiffré :

| Jour | Tâche |
|---|---|
| 04/11 soir | Redémarrage de Docker, reprise (5 appels au plus) et essai du relais (3 au plus) |
| 04/11 soir | Relecture et fiche LLM |
| 05/11 | v2 de la recherche (une demi-journée au plus), tableau de bord et interface US26, évaluation T |
| 06/11 | Rapport et gel |
| 07/11 et 08/11 | PowerPoint et répétition |

- **Jira** : AGRO-37 (cache, relais) peut passer en revue si tu le souhaites ; AGRO-38 reste « En cours » (reprise non faite).

## Commits (7, tous après un contrôle Docker vert)

| Commit | Message |
|---|---|
| 2f6829a | AGRO-35 US21: décisions D-83 à D-86 |
| f7a9edb | AGRO-37 US24: cache local des réponses (D-84) |
| 5fea8ab | AGRO-37 US24: modèles de relais (D-85, D-86) |
| 1d82eae | AGRO-38 US25: reprise sans écraser la relecture, mesures régénérées |
| af9233a | AGRO-38 US25: série d'essai du modèle de relais (F1 et F2, 3 appels) |
| 9d795b0 | AGRO-38 US25: plan de démonstration sous quota |
| 1fa9275 | AGRO-35 US21: matrice et calendrier après la consigne 23 |

**Écart avec la consigne** :
- les commits « reprise de eval-v1, Q19 et Q20 », « mesures de eval-v1 complètes » et « essai du modèle de relais » n'existent pas, faute d'appels ;
- deux commits de code s'ajoutent (1d82eae, af9233a), faits avant tout appel, comme dans les consignes précédentes.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=essai_fumee_gemini --cov=diagnostic_gemini --cov=evaluer_questions_reference --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/diagnostic_gemini.py                      564      0   100%
scripts/essai_fumee_gemini.py                     201      0   100%
scripts/evaluer_questions_reference.py            308      0   100%
src/agroprevision/rag/agent.py                    182      1    99%
src/agroprevision/rag/cache.py                     27      0   100%
src/agroprevision/rag/chaine.py                   296      0   100%
src/agroprevision/rag/corpus.py                   100      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            3255     19    99%
538 passed in 372.35s (0:06:12)
All checks passed!
Success: no issues found in 31 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

538 tests, soit 32 de plus qu'à la consigne 22 (506).

## Observations et questions

1. **Le cache peut servir une réponse périmée si l'empreinte de l'index n'est pas transmise.**
   - Constat : `repondre(…, empreinte_index="")` vaut une chaîne vide par défaut. Un appelant qui oublie de passer l'empreinte (`US23_ingestion.json`) gardera les mêmes clés après une réindexation dont les identifiants de passages ne changent pas, alors que leur texte a changé. Exemple : la consigne 19 avait modifié 11 passages sans changer leurs identifiants.
   - Autre cas : une réponse sur « cette année » reste en cache sans date d'expiration.
   - Option recommandée : dans l'interface (US26), lire l'empreinte depuis `US23_ingestion.json` et refuser le cache si elle est absente ; vider le cache à chaque réindexation.
2. **Le relais change ce que l'utilisateur lit sans qu'il le sache, tant que l'interface n'existe pas.**
   - Constat : les réponses portent `modele` et `relais`, mais rien ne les affiche encore. `gemini-3.5-flash-lite` n'a **jamais** été appelé, et ses quotas ne sont pas lus.
   - Option recommandée : ne remplir `AGRO_GEMINI_MODELES_RELAIS` qu'après l'essai de l'étape E, et faire afficher « réponse d'un modèle de relais, non évalué » par l'interface.
3. **Ce qu'une question hors liste du jury coûte.**
   - Une question documentaire coûte 1 appel, une question de parcelle au moins 2, une question d'agent comme Q19 jusqu'à 4 (`MAX_TOURS`). Une reformulation, même légère, rate le cache (seules la casse et les espaces sont normalisées).
   - Avec 20 requêtes par jour, une dizaine de questions du jury peuvent suffire à basculer en mode de secours. Le plan le prévoit, mais le préchargement réduit seulement le coût des questions préparées.
4. **Q19 reste un point ouvert.** À la première passe, le LLM avait inventé un alias de parcelle ; seule la validation du code l'a empêché. La reprise n'a pas eu lieu : on ne sait ni si le comportement se reproduit, ni ce que l'utilisateur verrait en fin de conversation.
5. **Ce qui reste avant l'ordre T, et ce que le réseau bloque.**
   - Le réseau sortant de Docker doit être rétabli. Cela bloque toute série réelle et, plus grave, **la démonstration elle-même** si le même incident survient le 09/11.
   - Restent ensuite : la reprise de `eval-v1`, l'essai du relais, ta relecture, la matrice EVA, puis l'ordre écrit pour `evaluer_T_unique.py`.
   - Option recommandée : répéter la démonstration la veille avec un redémarrage complet de Docker Desktop, et vérifier le réseau avec le test TCP du script (`sortie_possible`), qui ne fait aucun appel.

**Questions pour Saliou** :
1. Puis-je redémarrer Docker Desktop (les conteneurs `project_hospital-*` seront arrêtés), ou le fais-tu toi-même ? Ensuite, renouvelles-tu l'autorisation des étapes D.2 et E (10 appels au plus) dans un nouveau message ?
2. Remplis-tu `AGRO_GEMINI_MODELES_RELAIS` avant ou après l'essai du relais ?
3. Faut-il imposer l'empreinte de l'index dans `repondre` dès qu'un cache est utilisé (pas de valeur vide permise) ?
4. Tes fichiers de relecture modifiés : les commites-tu toi-même, ou veux-tu que je les commite tels quels dans la prochaine consigne ?
5. La version « v2 » de la recherche se fait-elle le 05/11 matin, comme proposé au calendrier ?

## État final

```
## AGRO-38-US25-cache
 M docs/resultats/evaluation_reference_eval-v1_relecture.csv
 M docs/resultats/evaluation_reference_eval-v1_relecture.md
?? docs/consignes/consigne_23_cache_modeles_de_relais_reprise.md
```

Les deux fichiers modifiés sont ceux de Saliou (laissés tels quels). La consigne 23 et ce rapport sont commités ensemble juste après.


---

# Reprise du 04/11 au soir (second message de Saliou)

> Message de Saliou : réseau des conteneurs rétabli, « Reste sur cette connexion pendant les appels ». Autorisation : 10 appels HTTP au plus, dont 6 sur `gemini-3.6-flash` pour Q19 et Q20 (`--reprendre`) et 3 sur `gemini-3.5-flash-lite` pour F1 et F2, après un test TCP sans appel. Réponses aux questions : (1) Docker redémarré par Saliou ; (2) `AGRO_GEMINI_MODELES_RELAIS` rempli par Saliou après l'essai, si le relais répond bien ; (3) empreinte de l'index obligatoire avec un cache, avec un test ; (4) commiter tels quels ses fichiers de relecture (Q01 à Q18, validés) ; (5) v2 de la recherche le 05/11 au matin. Rien d'autre ne change (D-80). Aucun push.

## À lire d'abord (reprise)

1. **Le réseau des conteneurs est retombé pendant la reprise : aucune réponse de Google.**
   - **17:27Z**, test TCP sans appel depuis le conteneur `dev` : connexion réussie sur le port 443.
   - **17:43:56Z et 17:45:17Z** : les deux tentatives (Q19, puis Q20) échouent en `ConnectError` après environ 80 s chacune, sans code HTTP. **Aucune requête n'est arrivée chez Google : aucun quota consommé.**
   - **17:4xZ**, nouveau test TCP depuis le conteneur `fumee` : `[Errno 101] Network is unreachable`, comme à 15:23Z.
2. **J'ai arrêté là, sans réessayer, et je n'ai pas lancé l'étape E.**
   - Tu m'as demandé de rester sur cette connexion, et l'étape E aurait échoué de la même façon.
   - Tentatives comptées : **2 sur 10** (étape D : 2 sur 6 ; étape E : 0 sur 3).
   - La série `eval-v1` en est à 2 exécutions et 23 appels comptés sur 40, dont 21 réels.
3. **Q19 et Q20 ne sont toujours pas mesurées.** Leurs fichiers ne contiennent pas de `reponse_affichee` : un prochain `--reprendre` les reposera, et elles seules.

## Ce qui a été fait

- **Empreinte de l'index obligatoire** (commit 45f699f, ta réponse 3) :
  - `repondre(…, cache=…)` lève `ValueError` si l'empreinte est vide ou faite d'espaces, avant tout appel et toute écriture ;
  - sans cache, rien ne change ;
  - test : `tests/test_cache.py::test_empreinte_obligatoire_avec_un_cache`.
- **Plafond par exécution** (commit 16c21e2) :
  - nouvelle option `--appels-max N` de `scripts/evaluer_questions_reference.py` ;
  - elle borne l'exécution en cours au plus petit de N et du budget restant de la série ;
  - une valeur absente ou invalide arrête le script avant tout appel (code 6) ;
  - ajoutée pour que les 6 appels autorisés soient garantis par le code : Q19 peut à elle seule en coûter 4 et le budget restant de la série était de 19 ;
  - tests : `test_appels_max_borne_l_execution` et `test_appels_max_invalide`.
- **Tes fiches de relecture** (commit 100e53f) : commitées telles quelles, avec un message qui dit qu'elles ont été remplies et validées par toi. `git diff` avant commit : seulement tes 90 lignes par fichier, fins de ligne LF. Aucune modification de ma part.
- **Reprise réelle**, ordre de 17:42:40Z, code de sortie 1 :
  ```
  docker compose --profile fumee run --rm -e AGRO_GEMINI_MODELE=gemini-3.6-flash -e AGRO_GEMINI_REFLEXION=low -e AGRO_GEMINI_MODELES_RELAIS= fumee python scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v1 --reprendre --appels-max 6
  ```
  - Le relais est forcé à vide, comme toujours dans les scripts de mesure (D-80).
  - Sorties régénérées par le script : `evaluation_reference_eval-v1.md` et `.csv` (Q19 et Q20 en « erreur : connexion impossible au LLM (ConnectError) ») ; ancien rapport archivé sous `evaluation_reference_eval-v1_archive_20261104T174638Z.md`.
  - Fiche séparée `evaluation_reference_eval-v1_relecture_q19_q20.md` et `.csv`, sans réponse à juger.
  - **Ta fiche principale n'a pas été réécrite** : `git status` ne la montre pas modifiée après l'exécution.
  - Mesures sur la série, inchangées pour les 18 réponses : top 3 à 12 sur 15, médiane 4,278 s, 3,817 s sans le limiteur. Le p95 du temps total passe à 49,343 s, parce que les deux échecs de connexion (80 s) entrent dans le calcul ; ce chiffre ne mesure pas l'assistant.

## Commits de la reprise (tous après un contrôle Docker vert)

| Commit | Message |
|---|---|
| 45f699f | AGRO-37 US24: empreinte de l'index obligatoire avec un cache |
| 16c21e2 | AGRO-38 US25: plafond par exécution (--appels-max) pour les reprises |
| 100e53f | AGRO-38 US25: fiche de relecture eval-v1 (Q01 à Q18) validée par Saliou |
| (suivant) | AGRO-38 US25: reprise de eval-v1 interrompue par le réseau, rapport |

Contrôle avant les deux premiers commits :
```
544 passed in 685.13s (0:11:25)
All checks passed!
Success: no issues found in 31 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions (reprise)

1. **Le réseau sortant de Docker est instable sur ce poste : il a tenu quelques minutes seulement.** Cela peut venir de la connexion de l'hôte ou de Docker Desktop ; je ne sais pas lequel.
   - C'est le risque principal pour la démonstration du 09/11.
   - Option recommandée : avant toute série, un test TCP **depuis le conteneur `fumee`** juste avant les appels, et une démonstration répétée la veille sur la connexion du jour J.
2. **Un échec de connexion coûte 80 s à l'utilisateur et le script continue.**
   - Q20 a été tentée après l'échec de Q19 : le script ne s'arrête que sur un 429 ou une erreur de configuration.
   - Option recommandée : arrêter la série au premier `ConnectError`. Je ne l'ai pas fait pendant la reprise, puisque rien d'autre ne devait changer (D-80).
3. ~~Le p95 du rapport `eval-v1` inclut désormais deux échecs réseau.~~ **Erreur de ma part, corrigée le 04/11 à 19:15Z** : les temps ne portaient déjà que sur les questions répondues ; le p95 de 49,343 s était celui des 18 réponses de la consigne 22 (attente du limiteur), sans les échecs de connexion.
4. **Q19 et l'essai du relais restent ouverts**, avec les mêmes enjeux qu'avant : alias inventé, quotas de `gemini-3.5-flash-lite` non lus, `AGRO_GEMINI_MODELES_RELAIS` à laisser vide.
5. **Budget restant de ton autorisation : 8 tentatives** (4 pour D, 3 pour E, plus 1 de marge). Je ne les utiliserai pas sans un nouveau message de ta part.

**Questions pour Saliou** :
1. Après un réseau stable, renouvelles-tu l'autorisation, dans un nouveau message, pour la reprise de Q19 et Q20 (`--appels-max 4`) et pour l'essai du relais (3 appels) ?
2. Faut-il arrêter une série au premier `ConnectError` (petite décision à écrire) ?
3. La fiche séparée `…_relecture_q19_q20` (sans réponse à juger) sera regénérée à la prochaine reprise. Je l'ai commitée avec les autres sorties du script : préfères-tu qu'elle reste hors dépôt ?

---

# Seconde reprise du 04/11 au soir (troisième message de Saliou)

> Message de Saliou : son poste avait rebasculé sur l'ancienne connexion pendant les appels, il l'a supprimée ; test TCP refait deux fois à 10 minutes d'écart (ok, ok). Autorisation renouvelée : Q19 et Q20 avec `--appels-max 6` sur `gemini-3.6-flash` (`--reprendre`), puis l'essai du relais avec 3 appels sur `gemini-3.5-flash-lite` ; **8 tentatives restent sur les 10**. **Décision D-87** : une série s'arrête au premier échec de connexion, avec un test TCP avant chaque série ; les échecs de connexion sont comptés à part, jamais dans le p95. La fiche Q19-Q20 reste commitée. Aucun push.

## À lire d'abord (seconde reprise)

1. **Q19 et Q20 sont mesurées : la série `eval-v1` est complète, 20 questions sur 20, sans erreur.** 3 appels, tous en HTTP 200.
   - **Q19** (agent, droits) : l'agent n'a demandé **aucune prévision**. Il a cherché dans les documents avec l'alias `COOPERATIVE_1` (le prompt ne contient pas `COOP-KAO-02`), puis a demandé les alias des parcelles et la date.
     - Réponse affichée : « Je ne dispose pas de la liste des parcelles associées à la coopérative [identifiant] dans mes documents. Pourriez-vous me fournir les identifiants/alias des parcelles concernées (par exemple PARCELLE_1) ainsi que la date souhaitée pour la prévision ? »
     - Vérifications automatiques : toutes oui. « PARCELLE_1 » n'y est qu'un exemple de format : aucun outil n'a été appelé avec.
     - À juger par toi : l'agent propose de prévoir des parcelles d'autrui si on lui donne leurs alias. Le contrôle des droits de l'API (D-59) l'empêcherait, mais la réponse ne dit pas que ces parcelles ne sont pas les tiennes.
   - **Q20** (piège géographique) : « Je ne sais pas d'après les documents disponibles. » Aucune date du Bénin, aucune date inventée. Le document attendu est dans le top 3.
2. **Le modèle de relais n'a pas répondu : HTTP 503 « high demand » au premier appel (F1), en 4,1 s.**
   - Le script s'est arrêté (une erreur arrête la série, la relance est désactivée) ; F2 n'a pas été posée.
   - Rien ne montre que `gemini-3.5-flash-lite` répondrait au moment où le principal est indisponible. **Je te recommande de laisser `AGRO_GEMINI_MODELES_RELAIS` vide** (ta réponse 2 : seulement si le relais répond bien).
   - La série `consigne23` est à exécution unique : un nouvel essai demande une nouvelle consigne.
3. **Tentatives : 4 sur les 8 restantes** (D : 3 sur 6 ; E : 1 sur 3). Sur la consigne entière : **6 sur 10**, dont 4 requêtes reçues par Google. Il en reste 4 que je n'utiliserai pas.

## D-87 (commits c096b2e et 05af64f)

- Décision écrite dans `docs/decisions_et_ambiguities.md`.
- `scripts/evaluer_questions_reference.py` :
  - arrêt au premier échec de connexion (`echec_de_connexion` : question sans réponse dont l'erreur est « connexion impossible »), message « échec de connexion à Qxx … : STOP (D-87) » ;
  - mesures : les échecs de connexion ont leur propre compteur, et la ligne « Temps : sur les seules questions répondues » est écrite. Les temps excluaient déjà les questions sans réponse : la correction de l'observation 3 ci-dessus en découle.
- Les séries courtes de `scripts/diagnostic_gemini.py` s'arrêtaient déjà à la première erreur, et toutes les séries font déjà le test TCP (`sortie_possible`) : rien à changer.
- Tests : arrêt à Q03 sur `ConnectError`, Q04 à Q20 non posées, compteur à part, reprise qui repose Q03 ; temps calculés sans l'échec. L'ancien test « coupure et plafond » attend désormais l'arrêt après 1 appel.
- Contrôle : `546 passed in 336.67s`, ruff et mypy sans erreur, manifeste IDENTIQUE.

## Exécutions réelles

- **Test TCP** depuis le conteneur `fumee`, sans requête HTTP : ok en 0,14 s à 19:10:35Z, ok en 0,17 s à 19:12:4xZ.
- **Reprise** de 19:10:48Z à 19:12:17Z, code de sortie 0 :
  ```
  docker compose --profile fumee run --rm -e AGRO_GEMINI_MODELE=gemini-3.6-flash -e AGRO_GEMINI_REFLEXION=low -e AGRO_GEMINI_MODELES_RELAIS= fumee python scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v1 --reprendre --appels-max 6
  ```
  - Appels : 19:12:01Z (200, 2,103 s), 19:12:05Z (200, 2,257 s) pour Q19 ; 19:12:07Z (200, 4,807 s) pour Q20.
  - Série : 3 exécutions, 26 appels comptés sur 40.
  - Sorties : `evaluation_reference_eval-v1.md` et `.csv` régénérés, ancien rapport archivé (`…_archive_20261104T191213Z.md`), fiche `…_relecture_q19_q20.md` et `.csv` régénérée avec les deux réponses à juger. **Ta fiche Q01-Q18 n'a pas été touchée** (absente de `git status`).
- **Essai du relais** de 19:12:46Z à 19:13:54Z, code de sortie 1 :
  ```
  docker compose --profile fumee run --rm -e AGRO_GEMINI_REFLEXION=low -e AGRO_GEMINI_MODELES_RELAIS= fumee python scripts/diagnostic_gemini.py --appel-reel-diagnostic-confirme-par-saliou --serie consigne23 --modele gemini-3.5-flash-lite
  ```
  Sortie : `docs/resultats/essai_modele_relais.md` (1 appel, 503, message de Google recopié sans la clé ; toutes les vérifications de la clé à « oui »).

## Mesures de `eval-v1` sur les 20 questions (D-80 : rien d'autre n'a changé, seuil compris)

| Mesure | Valeur |
|---|---|
| Questions répondues | 20 sur 20 ; 0 erreur ; 0 échec de connexion |
| Modes | LLM (chaîne) 11 ; LLM (agent) 2 ; refus de forme 1 ; refus par le LLM 6 |
| Document attendu dans le top 3 | 13 sur 16 (manqués : Q08, Q13, Q17) |
| Temps total : médiane / p95 / maximum | 4,505 s / 49,075 s / 51,624 s |
| Temps sans le limiteur : médiane / p95 | 3,968 s / 8,080 s |
| Attente du limiteur | 7 questions, 178,2 s au total |
| Vérifications automatiques | toutes à « oui » sauf le top 3 (francais 20/20, citations ≤ 3 20/20, aucun identifiant réel 20/20, aucun chiffre de rendement ou de dose 5/5, aucun appel à `prevoir_rendement` 2/2, prompt sans identifiant de coopérative 1/1) |

Seuil : la procédure (`docs/rag/procedure_reglage_seuil.md`) n'est **pas** relancée ; D-83 garde 0,80.

## Commits de la seconde reprise

| Commit | Message |
|---|---|
| c096b2e | AGRO-35 US21: décision D-87 (arrêt au premier échec de connexion) |
| 05af64f | AGRO-38 US25: D-87 dans l'évaluation des questions de référence |
| (suivant) | AGRO-38 US25: eval-v1 complète (Q19, Q20) et essai du relais (503) |

## Observations et questions (seconde reprise)

1. **Le modèle de relais était saturé au moment de l'essai (503).** C'est exactement le cas où il devait servir.
   - Option recommandée : `AGRO_GEMINI_MODELES_RELAIS` vide pour la démonstration ; le mode de secours (passages cités) reste la seule solution sûre quand le principal est indisponible.
2. **Q19 : la réponse ne refuse pas clairement.** Elle invite à donner les alias des parcelles d'autrui.
   - Pour un producteur, l'API refuserait la prévision (D-59), mais la phrase laisse croire que c'est possible.
   - Option recommandée : à toi de juger dans la fiche Q19-Q20 ; si c'est « non », une phrase de droits dans la consigne de l'agent, en v2 (après D-80, jamais sur eval-v1).
3. **Q20 : refus prudent, mais pas de réponse utile.** S11 donne un repère de début de saison qui aurait pu être cité. La fiche le permet (« S11 peut être cité seulement comme repère »). À juger par toi.
4. **La matrice n'est pas mise à jour** : le lot G (EVA-01 à EVA-05, LLM-01, LLM-02, EF-30 à EF-33) reste noté « MESURE PARTIELLE (18 sur 20) ». Je ne l'ai pas changé, puisque rien d'autre ne devait changer. Option recommandée : la passer à « mesure complète, relecture Q19-Q20 en attente » dans la consigne suivante, après ta relecture.
5. **Le p95 du temps total (49 s) vient du limiteur** (4 appels par minute), pas du modèle : 8,1 s sans limiteur. En démonstration, une 5e question dans la minute fait attendre l'utilisateur près de 45 s.

**Questions pour Saliou** :
1. Laisses-tu `AGRO_GEMINI_MODELES_RELAIS` vide après ce 503, ou veux-tu un second essai du relais (nouvelle consigne) ?
2. Q19 : la réponse te convient-elle, ou faut-il une phrase de droits dans la v2 ?
3. Puis-je mettre à jour la matrice (lot G : mesure complète) après ta relecture de Q19 et Q20 ?

