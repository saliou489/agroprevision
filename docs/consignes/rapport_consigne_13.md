# Rapport d'exécution — consigne 13 (marqueur en deux temps, API JWT, corpus RAG, plan des P1)

> Exécuté le 28/10/2026 sur la branche `AGRO-35-US21-api`, créée depuis `AGRO-35-US21-chaine-prevision` (4336935). Contrôle Docker complet vert avant **chaque** commit (le `git commit` suit seulement son code de sortie). Manifeste IDENTIQUE (`a01ff80a…2058`). **2025 ni lue ni servie.** `evaluer_T_unique.py` **jamais lancé**. Aucune PR.

## P0 — Push des deux branches

Ma tentative de push a été **refusée par le mode automatique de Claude Code**, et non par le serveur. Je me suis arrêté comme le demandait la consigne, sans contourner. **Saliou a fait les deux pushs lui-même** et m'a demandé de reprendre à l'étape A, sans rien pousser. Vérification après `git fetch origin` :

```
--- shap:        (git log origin/AGRO-32-US18-shap..AGRO-32-US18-shap --oneline : vide)
--- chaine:      (git log origin/AGRO-35-US21-chaine-prevision..AGRO-35-US21-chaine-prevision --oneline : vide)
```

**Le push final de `AGRO-35-US21-api` n'est pas fait par moi** : Saliou le fera.

## A — Marqueur d'évaluation unique en deux temps (43c8afb)

`scripts/evaluer_T_unique.py` :
- **ordre des opérations** :
  - garde-fous : drapeau, marqueur absent, manifeste et déclaration identiques, paquets explicites et vérifiés ;
  - **état `commence`** écrit (date de début, commit, paquets désignés) **avant toute lecture de 2025**, par création exclusive (`open(..., "x")`) ;
  - **état `termine`** écrit à la fin (date de fin ajoutée) ;
- **refus de démarrer** si le fichier existe, quel que soit son état. Le message cite l'état. Le fichier explique qu'une relance exige une décision écrite de Saliou, consignée dans `decisions_et_ambiguities.md` avant toute suppression ;
- **tests** (`tests/test_evaluer_T.py`, 7 tests) :
  - refus si l'état est `commence` ;
  - refus si l'état est `termine` ;
  - `commence` ne remplace jamais un marqueur ;
  - aucun marqueur si le refus a lieu avant le début ;
  - **marqueur écrit avant la lecture**, vérifié par un faux lecteur de données (`pd.read_csv` remplacé) : il voit le fichier `etat: commence` avec le paquet et le commit, puis la relance est refusée.

Décisions de Saliou du 28/10 consignées :
- **D-56** : variante « sans parcelle » réglée par la même procédure, pas avec les mêmes valeurs ;
- **D-57** : paquets désignés pour T, `gru-tout-2022-2024-8334c7d` (principal) et `gru-sans_parcelle-2022-2024-8334c7d` (secondaire), à relire juste avant l'évaluation ;
- **D-58** : marqueur en deux temps.

## B — API FastAPI (393c971, 80bb579, 100ea3a, 45ba5da, c904cd1)

**Exigences relues** dans la matrice :
- EF-20 : « GET prévision(parcelle_id, date) -> médiane, intervalle, 3 facteurs, versions ; GET parcelles d'une coopérative ; OpenAPI » ;
- ENF-06 et ROL-01 à ROL-05 : 5 rôles ;
- D-14 : comptes fictifs ;
- D-19, option (a), sens de la date.

**Aucun point d'accès ni rôle inventé.** Seuls ajouts : `POST /auth/jeton` (connexion, nécessaire au JWT et cité comme « login » par ENF-06), `GET /sante` (cité par ENF-06) et le paramètre facultatif `expliquer` (mesure du temps sans explication).

| Élément | Réalisation |
|---|---|
| Points d'accès | `GET /previsions?parcelle_id&date[&expliquer]`, `GET /cooperatives/{cooperative}/parcelles`, `POST /auth/jeton`, `GET /sante`, OpenAPI `/docs` |
| Date (D-19 a) | la date fixe la campagne et les décades observées ; avant la décade 7 : 422 « trop tôt » avec la date de la décade 7 ; campagne 2025 : 422 « scellée » ; campagne absente : 422 |
| JWT | HS256, 30 min, `iss`, `iat`, `exp` exigés, algorithme imposé ; clé lue dans `AGRO_JWT_CLE` ; **refus de démarrer** sans clé, avec une clé de moins de 32 caractères ou avec la valeur d'exemple de `.env.example` |
| Comptes | bcrypt ; identifiant inconnu traité au même coût qu'un mauvais mot de passe ; `scripts/creer_comptes_demo.py` crée 5 comptes **fictifs** (mots de passe aléatoires affichés une fois, hachages dans `config/comptes_demo.json`, ignoré par Git). **Script non lancé** : aucun fichier de comptes réel n'existe. Graines de test fictives : `tests/graines/comptes_test.json` |
| Rôles | technicien et responsable : leurs coopératives ; producteur : 403 sur les deux points d'accès (ROL-03, assistant uniquement) ; data scientist et administrateur : tout. Le périmètre est relu dans les comptes à chaque requête : un rôle modifié invalide le jeton |
| Paquet | désigné par `AGRO_PAQUET` ; sinon 503 « aucun paquet désigné », ou 503 « introuvable ou altéré » si l'empreinte échoue ; la liste par coopérative reste servie |
| Confidentialité | réponses minimales (la liste ne renvoie que identifiant, campagne, culture, surface) ; erreurs 422 sans écho de l'entrée ; erreur interne : « erreur interne » et type d'exception seul au journal ; journal = méthode, **gabarit** de route, statut, durée ; `--no-access-log` dans la commande |
| Honnêteté | réponse : note « les facteurs expliquent la prévision médiane brute (q50 avant bornage), pas la largeur de l'intervalle calibré » ; libellé de l'intervalle (CQR) ; versions : paquet, commit du paquet, SHA-256 des deux fichiers de données |
| Docker | service `api` (profil `api`, port local `AGRO_API_PORT`, 8000 par défaut, healthcheck) ; `README.md` créé (aucun n'existait) avec la partie API seulement |

**Tests** (`tests/test_api.py`, 23 tests, couverture du module API 99 %) : 401 (sans jeton, expiré, autre clé, `alg=none`, rôle falsifié, compte inconnu) ; **5 rôles × 2 points d'accès × (dans / hors périmètre)** ; 422 (date mal formée ou absente, paramètre inconnu, identifiant hors motif, 2025, campagne absente, trop tôt) ; 404 ; q10 ≤ q50 ≤ q90 et q10 ≥ 0 ; même prévision après d7 ; **parcours récursif de toutes les réponses (succès et erreurs) à la recherche d'identifiants ou de valeurs du fond** ; journaux sans parcelle, coopérative, jeton ni compte ; refus de démarrer ; 503 ; OpenAPI.

**Essai réel** (`docker compose --profile api up -d api`, port 8010 : le 8000 de ce poste est pris par un autre service, sans rapport avec le projet et non touché) :

```
sans clé : agroprevision.api.securite.ConfigurationInvalide: AGRO_JWT_CLE absente : définissez la clé de signature des jetons dans l'environnement (voir .env.example) ; l'API ne démarre pas sans elle
{"statut":"ok","paquet_charge":true,"version_modele":"gru-tout-2022-2024-8334c7d"}
sans jeton: 401
{'q10': 0.809, 'q50': 0.967, 'q90': 1.159} gru-tout-2022-2024-8334c7d ['Culture et variété', 'Verdure à la décade 7 (NDVI de fin de période)', "Dose d'engrais"]
hors périmètre: 403
Up 26 seconds (healthy)
```

La clé et le compte de l'essai étaient temporaires, passés par le shell (jamais écrits dans `.env`). Le fichier `artefacts/comptes_essai.json` a été supprimé.

**Temps** (`scripts/mesurer_api.py`, 500 parcelles-campagnes distinctes de 2022 à 2024 à leur décade 7 ; en processus, sans réseau, Docker 8 cœurs, journal actif ; 500 × 200) :

| | Médiane | p90 | p95 | Max |
|---|---|---|---|---|
| Prévision seule | 146,1 ms | 209,8 ms | **252,5 ms** | 583,4 ms |
| Prévision + explication (défaut) | 283,1 ms | 383,2 ms | **431,9 ms** | 935,8 ms |

**Ce n'est pas la mesure de l'assistant** : ENF-02 n'a pas changé de statut. ENF-01 (p95 < 300 ms) est atteint sans l'explication et non atteint avec ; il passe en « partiellement conforme ». Une première mesure (p95 de 462 ms avec l'explication) m'a fait indexer les données une fois au démarrage, au lieu de filtrer les tables à chaque requête : le gain est faible.

**Écart corrigé pendant la revue (c904cd1)** : voir l'observation 1.

## C — Corpus RAG (0137d2b)

Seules les 12 URL autorisées ont été demandées ; aucun miroir, aucune autre source. Je n'ai rien contourné : ni protection anti-robot, ni changement d'agent utilisateur.

| id | Résultat réel | Statut |
|---|---|---|
| S01 | `404 text/html` (page « introuvable » du PNUD) | a_verifier |
| S02 | `curl: (28) Operation timed out after 120008 milliseconds with 0 bytes received` ; seconde tentative : `503` | a_verifier |
| S03 | `403` : page « Just a moment… » (protection anti-robot) | a_verifier |
| S04 | `403` : même page | a_verifier |
| S05 | PDF, 46 pages, 1 053 497 o ; **contenu ≠ registre** (voir l'observation 4) | **a_verifier** |
| S06 | PDF, 17 pages, 4 377 791 o ; « Rapport sur le sorgho au Sénégal » (FR et EN) dans *Sols africains* XII n° 2-3, 1967 | admis |
| S07 | page de l'article : `403` ; PDF non récupéré | a_verifier |
| S08 | PDF, 8 pages, 1 117 775 o | admis |
| S09 | PDF, 8 pages, 1 666 143 o | admis |
| S10 | PDF, 3 pages, 241 750 o | admis |
| S11 | PDF, 5 pages, 1 823 337 o (décade du 01 au 10 juin 2020) | admis |
| S12 | PDF, 28 pages, 17 981 743 o (*La Lettre de l'ISRA* n° 19, octobre 2022) | admis |

- SHA-256 dans `docs/rag/corpus/SHA256SUMS` ; les PDF sont marqués `binary` dans `.gitattributes`, pour que les empreintes tiennent.
- Registre rempli avec les valeurs de la consigne, telles quelles.
- `docs/rag/README.md` : état du corpus (7 obtenus sur 12 prévus, ≈ 30 visés), manques, trois bulletins ANACIM 2023 repérés mais ni ouverts ni téléchargés.
- **Aucune question de référence écrite.**
- Le message de commit dit « 7 documents réels (12 prévus) » au lieu de « 12 documents réels », pour rester exact.

## D — Plan des P1 restants (0237642)

`docs/plan_p1_restant.md` :
- 115 P1 non conformes réparties en 12 lots, avec pour chacune son statut, la preuve manquante (reprise de la matrice), un effort (*estimation*), ses dépendances et un jour (*PROPOSITION*) ;
- **29 P1 conformes / 144 ; seuil ≈ 101 ; il en manque 72.**
- Scénario central (estimation) : **≈ 70 au 06/11**, dans une fourchette de 60 à 90. **Le seuil n'est pas atteignable avant le gel du code par le seul développement.**
- Chemin critique : le lot assistant et agent (23 P1), qui dépend de la clé Gemini, de l'accord de Saliou et de la confirmation écrite de D-02.

Pour que le plan parte des statuts du jour, la matrice a été régénérée avant lui ; elle est commitée à l'étape E.

## E — Matrice, calendrier, Jira (e9068ca)

- **Conformes** : EF-20, ENF-06, TST-05, STK-10.
- **Partielles** : ROL-01 à ROL-05 (les outils de l'agent manquent), ENF-01, TST-07, COR-01, COR-02.
- **Commentaires mis à jour** : EF-13, EF-14, ENF-07, ENF-08, ENF-09, ENF-10, ENF-13.

```
182 {'partiellement conforme': 34, 'conforme': 31, 'à réaliser': 112, 'bloqué': 2, 'non conforme': 1, 'en cours': 2} P1: 144 {'partiellement conforme': 33, 'conforme': 29, 'à réaliser': 77, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}
```

Ligne P1 du calendrier : « 28/10 (après la consigne 13) | 29 / 144 (20,1 %) | 33 ».

**Statuts Jira à changer par Saliou (proposition)** :
- **AGRO-35 (US21)** → « En revue ». La chaîne et l'API sont faites. Il reste ENF-01 avec explication, l'enregistrement des prévisions (ENF-09) et le registre MLflow (ENF-10), à reprendre en sous-tâches si tu le préfères.
- **AGRO-23 (US20)** → « En cours » : 7 documents, les questions restent à écrire.
- **AGRO-43 (US30)** → « En cours » : le plan est écrit, L4 reste à rédiger.

## Commits

```
c904cd1 AGRO-35 US21: aucune exception ne remonte au serveur
e9068ca AGRO-35 US21: matrice et calendrier après l'API
0237642 AGRO-43 US30: plan des P1 restants
0137d2b AGRO-23 US20: corpus de 7 documents réels (12 prévus) et registre
45ba5da AGRO-35 US21: service Docker de l'API, README et mesure des temps
100ea3a AGRO-35 US21: tests de l'API (rôles, schéma, fond, démarrage)
80bb579 AGRO-35 US21: endpoints de prévision et de liste par coopérative
393c971 AGRO-35 US21: authentification JWT, rôles et comptes fictifs
43c8afb AGRO-35 US21: marqueur d'évaluation unique en deux temps
```

Plus le commit de ce rapport.

## Contrôle final et couverture

```
src/agroprevision/api/__init__.py                   0      0   100%
src/agroprevision/api/app.py                      122      1    99%
src/agroprevision/api/donnees.py                   49      0   100%
src/agroprevision/api/securite.py                  62      0   100%
TOTAL                                            1443     15    99%
231 passed in 368.23s (0:06:08)
All checks passed!
Success: no issues found in 25 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Fuite possible par le journal du serveur : trouvée et corrigée (c904cd1) ; une réserve demeure.**
   - **Constat** : dans la version 80bb579, `app.py` traitait les exceptions imprévues avec `exception_handler(Exception)`. Starlette **relance** pourtant l'exception, et uvicorn aurait journalisé sa trace **avec son message**. Ce message peut contenir un identifiant de parcelle ou des valeurs du fond (ENF-08).
   - **Preuve** : le test durci échoue sur l'ancien code (`FAILED … RuntimeError: fui…`) et passe sur le nouveau. L'exception est maintenant arrêtée dans le middleware.
   - **Réserve** : si l'API est lancée **sans** `--no-access-log`, le journal d'accès d'uvicorn écrit le chemin et la requête, donc `parcelle_id`.
   - **Option recommandée** : ne lancer l'API que par `docker compose` (option incluse) ; le README le dit.
   - **Constats mineurs, non corrigés** :
     - un compte restreint distingue « hors périmètre » (403) d'« inconnue » (404) : il peut tester l'existence d'identifiants, qui sont pseudonymes ;
     - aucune limite de tentatives sur `/auth/jeton` (bcrypt à 12 tours ralentit seulement) ;
     - `/sante` donne la version du modèle sans jeton.

2. **Incohérence entre le CdC et l'API pour le producteur.**
   - **Constat** : `api/securite.py` (`ROLES_DONNEES`) refuse au producteur (403) tout accès aux données, d'après ROL-03 (« assistant uniquement »). Mais D-14 prévoit que l'outil `prevoir_rendement` de l'agent reste **limité à ses parcelles**.
   - **Pourquoi c'est un problème** : si l'agent appelle l'API avec le jeton du producteur, celui-ci ne pourra jamais obtenir la prévision de sa propre parcelle.
   - **Option prudente appliquée** : refus total.
   - **Option recommandée avant le lot G** : autoriser le producteur sur `GET /previsions` pour `compte.parcelles` seulement (affectations fictives), et le refuser toujours sur la liste par coopérative. **À décider par Saliou.**

3. **ENF-01 n'est pas tenu avec l'explication, qui est le comportement par défaut.**
   - **Constat** : p95 = 431,9 ms avec l'explication, contre 252,5 ms sans (`docs/resultats/US21_api_temps.json`). Le coût vient des 100 permutations du GRU (`prevision.N_PERMUTATIONS`), choisies en US18 pour une stabilité de 0,986.
   - **Options** :
     - (a) `expliquer=false` par défaut, l'explication sur demande : ENF-01 tenu, EF-14 toujours servi ;
     - (b) moins de permutations, ce qui exige de remesurer la stabilité ;
     - (c) rester tel quel et l'écrire comme limite.
   - **Recommandation** : (a). **Décision de Saliou.**
   - **Autre réserve** : la mesure est faite en processus, sur le poste de développement ; le « poste cible » n'est pas défini.

4. **Corpus : 7 documents obtenus sur 12, et deux écarts avec le registre.**
   - **S05** (`docs/rag/corpus/S05.pdf`) ne contient que les répertoires du **maïs et du riz** : 0 occurrence de *Sorghum*, *Pennisetum*, *Vigna*, *Arachis*. Le registre annonce cinq cultures. Il est noté `a_verifier`.
   - **S06** est publié dans *Sols africains* (OUA/CSTR, 1967), alors que le registre dit « IRAT », cité une seule fois. Il est `admis`, car le contenu est conforme.
   - **Conflit de règles** : `docs/rag/README.md` (critère 2) mettait `a_verifier` toute licence « non trouvée ». La consigne fait admettre ces documents ; je l'ai appliquée et signalée.
   - S12 pèse 18 Mo dans l'historique Git.
   - **Options recommandées** :
     - Saliou récupère lui-même S01 à S04 et S07 avec un navigateur, puis les dépose avec leur URL ;
     - pour S05 : soit le garder comme source sur le maïs en corrigeant son thème, soit le rejeter ;
     - fournir rapidement environ 23 URL supplémentaires.

5. **Le plan P1 est réaliste, mais défavorable.**
   - **Constat** : 29 P1 conformes sur 144. Le scénario central est d'environ 70 au 06/11 (`docs/plan_p1_restant.md`), et le seuil d'environ 101 n'est pas atteignable par le seul code.
   - **Ce qui reste hors de portée** :
     - SCR-01, car les dates du CdC tombent après le rendu ;
     - SCR-07, à cause de commits historiques sans clé, à moins de réécrire l'historique, ce qui est interdit ;
     - ENF-04 (LLM local), contraire à l'option par défaut de D-02 ;
     - DON-06 (dictionnaire non fourni).
   - **Option recommandée** :
     - lancer l'évaluation unique T dès le 30/10, environ +5 à +9 P1 ;
     - obtenir **avant le 31/10** la clé Gemini, ton accord pour l'appel d'API et la confirmation écrite de D-02 ; sinon les lots G et E, soit 33 P1, tombent ;
     - rédiger les livrables L en parallèle.

### Questions pour Saliou

1. Producteur : faut-il l'autoriser sur `GET /previsions` limité à ses parcelles fictives (observation 2) ? En attendant, refus total.
2. ENF-01 : l'explication passe-t-elle « à la demande » (`expliquer=false` par défaut) ? En attendant, elle reste par défaut.
3. Corpus :
   - S05 : le gardes-tu en corrigeant son thème, ou le rejettes-tu ?
   - peux-tu récupérer S01 à S04 et S07, et fournir les URL supplémentaires ?
   - confirmes-tu « admis » malgré une licence « non trouvée », ce qui demande de modifier le critère 2 du README ?
4. Après l'évaluation unique, l'API doit-elle servir la campagne 2025 ? Aujourd'hui, elle répond 422 « scellée ».
5. Date de l'évaluation unique sur T : le plan propose le 30/10, après relecture des paquets (D-57). Il me faut ton ordre écrit.
