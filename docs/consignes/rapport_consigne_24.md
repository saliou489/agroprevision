# Rapport d'exécution — consigne 24 (tableau de bord US22 et interface de l'assistant US26)

> Exécutée le 04/11/2026, de 20:01Z à 23:40Z environ, sur la branche locale `AGRO-36-US22-tableau-de-bord`, créée à partir de `AGRO-38-US25-cache` (f1b04b7). **Aucun push, aucune PR.** **Aucun appel réel à Gemini** (consigne et message de lancement). Manifeste identique ; 2025 non lue ; `evaluer_T_unique.py` non lancé ; clé Gemini jamais lue ni affichée.
> Message de lancement de Saliou : « Autorisations : aucun appel réel à Gemini. Le relais reste désactivé (la variable AGRO_GEMINI_MODELES_RELAIS reste vide). Aucun push, aucune PR. » Ses fichiers `docs/resultats/evaluation_reference_eval-v1_relecture_q19_q20.csv` et `.md` (sa relecture) sont restés **non touchés et non commités** ; la consigne 25 apparue dans l'arbre n'a été ni lue ni commitée.

## À lire d'abord

1. **Les quatre pages sont faites, testées et commitées** : Assistant (fait en premier), Parcelles, Courbe NDVI, Performance. Rien n'a été coupé.
2. **Aucun appel réel** : tout est testé avec faux LLM et faux transport. L'écran de l'assistant n'a donc jamais été vu avec une vraie réponse de Gemini.
3. **Essai réel de `docker compose`** (sans Google) réussi à 22:49Z : API et interface saines, accueil HTTP 200, arrêt propre. Pour cet essai, **ton `.env` ne définissait pas `AGRO_JWT_CLE`** (vérifié par `docker compose config`, sans afficher aucune valeur) et `config/comptes_demo.json` n'existe pas : j'ai passé une clé aléatoire dans l'environnement du shell et des comptes fictifs temporaires (`artefacts/comptes_essai_c24.json`, supprimé après). **Avant la démonstration, il faut créer les deux** (question 4).
4. **Ports changés** : l'API passe par défaut de 8000 à **8010** (`AGRO_API_PORT`), l'interface est sur **8511** (`AGRO_INTERFACE_PORT`) ; 8000 et 8501 sont pris par `project_hospital`.
5. **Matrice** : P1 = **41 conformes, 48 partielles, 50 à réaliser** (avant : 38, 45, 56). Aucune exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08 n'est cochée conforme.

## Étape A — décisions et date (commit a66547d)

- **D-88** (PROPOSÉE) : tout chiffre du tableau de bord vient de l'API ; tableau des points d'accès et de leurs droits ; courbe moyenne NDVI : agrégat de toutes les coopératives, **une décade n'a de moyenne que si au moins 5 parcelles y contribuent** (option prudente, question 1).
- **D-89** (PROPOSÉE) : un seul service `interface` ; seul service de l'interface à recevoir la clé Gemini ; limite écrite : assistant et pages de données dans le même processus ; le service n'a ni la clé JWT ni les comptes.
- **D-90** (PROPOSÉE) : page Performance sur S, D, R, ST depuis `docs/resultats/US16_comparaison.csv`, jamais T ; source de chaque valeur ; contrôle MLflow décrit.
- `CLAUDE.md` et `docs/plan_calendrier_09-11.md` : rendu le **10/11/2026**, gel inchangé le 06/11 (la date de l'oral reste à confirmer : je ne l'ai pas inventée).

## Étape B — points d'accès de l'API (commit 759feb4)

| Point d'accès | Droits | Testé |
|---|---|---|
| `GET /cooperatives/{c}/previsions?date=` | rôles « données » ; coopérative du périmètre ; producteur 403 | 200 (toutes les parcelles listées ; q50 identique à `/previsions`), parcelle « trop tôt » listée avec sa raison, 401, 403 (producteur, hors périmètre), 404, 422 (2025, campagne absente, date invalide, paramètre inconnu), 503 sans paquet |
| `GET /parcelles/{id}/ndvi?date=` | comme `/previsions` | décades 1 à 6 à d6, 1 à 7 à d7 et au 31/12 : **aucun point après la date ni après d7** ; moyenne tronquée de même ; NDVI brut (pas d'interpolation) ; 401, 403, 404, 422 |
| `GET /performance` | tout compte | S, D, R, ST seulement, aucune ligne « scellé » ; source (fichier, SHA-256) ; valeur GRU S identique au fichier ; 401 ; 503 si fichier absent |
| `GET /perimetre` | tout compte | coopératives et parcelles du compte, campagnes servies (jamais 2025) ; **ajouté** en plus des trois demandés : l'interface en a besoin pour ses listes (question 1) |

Tous documentés dans OpenAPI (test). Couverture : `api/app.py` 98 %, `donnees.py` et `performance.py` 100 %.

## Étape C — socle de l'interface (commit ec10e11)

- `src/agroprevision/interface/` : `client_api.py` (jeton en mémoire de session, `repr` masqué ; erreurs en français, sans trace ; API arrêtée : message et « Réessayer »), `libelles.py` (libellés, nombres à la française, tableaux tirés des réponses de l'API sans calcul), `etat.py` (état partagé des pages). Pages minces dans `dashboard/` (`Accueil.py`, `pages/1_Assistant.py` à `4_Performance.py`).
- Connexion : formulaire vers `/auth/jeton` ; tests : mot de passe et jeton absents de toute la page ; mauvais mot de passe ; API arrêtée sans plantage, bouton « Réessayer ».
- **Dépendances** : `streamlit==1.66.1` et `plotly==7.1.0` étaient déjà dans `requirements.lock` (et `requirements.in`) : **aucun ajout, image inchangée** (`agroprevision-dev:py312`, 4,28 Go, construite le 25/10). **Bibliothèque de graphiques : Plotly**, parce qu'elle est déclarée explicitement dans `requirements.in` (Altair n'y est que par dépendance de Streamlit) et que la courbe montre la valeur au survol.

## Étape D — page « Assistant » (commit 929b912), faite en premier

- Aiguillage : agent si la question nomme une parcelle ou parle de rendement ou de prévision, sinon chaîne documentaire (avec cache). L'outil de prévision appelle `/previsions` avec **le jeton de l'utilisateur**.
- **États d'honnêteté, tous en texte** (encadré d'avertissement + phrase) : « Mode de secours : … » (texte D-75, en tête) ; « Réponse mémorisée : réponse d'origine du JJ/MM/AAAA à HH:MM UTC » (date ajoutée à `ReponseRAG.date_origine`) ; « Réponse d'un modèle de relais (nom), non évalué sur les 20 questions de référence » ; quatre refus « Refus volontaire, pas une panne : … » distincts de deux messages « Panne : … » ; « Chiffre calculé par le modèle de prévision (gabarit) … de … à … t/ha (80 %) ».
- Compteur « Appels réels à Google cette session : n. Places libres du limiteur dans la minute : k sur 4. Quota gratuit lu chez Google : 20 requêtes par jour et par modèle » (`Limiteur.places_libres`, lecture seule). Interrupteur « Forcer le mode de secours » : remplace le LLM par un fournisseur qui n'envoie rien.
- Question jamais journalisée (journal des prompts en mémoire seulement) ; **cache refusé sans empreinte de l'index** dès la construction de l'assistant ; relais forcé à vide dans `construire_assistant`.
- Tests (`tests/test_assistant_interface.py`, 23 fonctions, 24 cas) : un par état ; secours après deux 503 (2 appels comptés) ; cache à la seconde question identique sans appel ; relais nommé (chaîne et agent) ; refus D-71 et D-73 sans aucun envoi ; parcelle d'un autre producteur (API 403 avec le jeton de l'utilisateur, aucun chiffre affiché) ; secours forcé sans envoi ni cache ; mode minimal sans clé ; clé absente des réponses et des pages. Trois tests de la page avec `AppTest`.

## Étapes E et F — pages de données (commits 68b63f4, 51285ad, 99781f5)

- **Parcelles** : filtres coopérative (périmètre), campagne (2022 à 2024, données par l'API), date, culture ; tri ; colonnes « Rendement prévu (t/ha) », « Intervalle probable (t/ha) »… ; parcelle sans prévision gardée, avec « Pas de prévision : trop tôt… » ; producteur : pas de liste. Test : la valeur affichée est celle de l'API.
- **Courbe NDVI** : parcelle et moyenne de sa culture, arrêtées à la date ; légende française avec le nombre de parcelles ; test sur une **parcelle réelle des données propres** (COOP-KAO-02, 2024) par l'API en processus.
- **Performance** : tableau par modèle, protocole et culture, source sous le tableau ; T jamais affiché. Le **RMSE moyen des plis** est servi en plus, pour le contrôle MLflow.
- **Contrôle D-90** (`scripts/controle_performance_mlflow.py`, sortie `docs/resultats/controle_performance_mlflow.md`) : **42 valeurs comparées ; 0 identique au bit près ; 26 égales après arrondi à 4 décimales** (le fichier arrondit) ; **0 vrai écart ; 16 sans équivalent dans MLflow** : le RMSE regroupé des références et de Ridge (aucune exécution `-cqr` pour eux) et toutes les valeurs de `reference_departement_culture` (calculée en US16, jamais enregistrée dans MLflow).

## Étape G — empaquetage et documents (commits f10658d, c69749d, 0147cca)

- `docker-compose.yml` : service `interface` (profil « interface », healthcheck `/_stcore/health`, `depends_on` API saine, relais à vide, pas de secret de l'API) ; test `tests/test_compose.py` (clé Gemini seulement chez `fumee` et `interface`, ports par variables). `.env.example` : relais vide, ports 8010 et 8511. README : commande, ports, test TCP du réseau.
- **Essai réel** : `docker compose --profile api --profile interface up -d` à 22:49:17Z → `agroprevision-api-1 Up (healthy) 127.0.0.1:8010->8000`, `agroprevision-interface-1 Up (healthy) 127.0.0.1:8511->8501`, `accueil HTTP 200`, `/_stcore/health` : `ok`, `/sante` : `{"statut":"ok","paquet_charge":true,"version_modele":"gru-tout-2022-2024-8334c7d"}`. Arrêt par `down` à 22:50Z ; les conteneurs `project_hospital` n'ont pas été touchés.
- `docs/livrables/revue_libelles.md` (ENF-14) et `docs/livrables/L8_captures_a_faire.md` (15 captures, avec la question et le coût en appels).
- `docs/demo/plan_demonstration.md` : contrôle du réseau la veille et le jour J, choix d'une seule connexion, parcours en 9 écrans.

## Étape H — matrice, calendrier, Jira (commit 6735738)

- EF-21, EF-22, ENF-14 → **conforme** ; EF-23 (pas de découpage par année ; 16 valeurs non contrôlables dans MLflow), EF-34 (captures en attente), ENF-13 (MLflow et machine vierge restent) → **partiellement conforme** ; ARC-01 et STK-11 commentés.
- Calendrier : ligne du 04/11 soir et reste jusqu'au 10/11.
- **Jira, pour Saliou** : AGRO-36 (US22) et AGRO-39 (US26) → « En revue » (captures et validation PO en attente).

## Commits (12, chacun après un contrôle Docker vert)

| Commit | Message |
|---|---|
| a66547d | AGRO-35 US21: décisions D-88 à D-90 et date de rendu |
| 759feb4 | AGRO-35 US21: points d'accès parcelles, NDVI et performance |
| ec10e11 | AGRO-36 US22: socle de l'interface et connexion |
| 929b912 | AGRO-39 US26: page assistant avec états d'honnêteté |
| 68b63f4 | AGRO-36 US22: page parcelles |
| 51285ad | AGRO-36 US22: courbe NDVI |
| 99781f5 | AGRO-36 US22: page performance |
| f10658d | AGRO-36 US22: service interface dans docker compose |
| c69749d | AGRO-36 US22: revue des libellés |
| 0147cca | AGRO-38 US25: plan de démonstration mis à jour |
| 6735738 | AGRO-35 US21: matrice et calendrier après la consigne 24 |
| (suivant) | AGRO-36 US22: consigne 24 et rapport d'exécution |

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=controle_performance_mlflow --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/controle_performance_mlflow.py             49      0   100%
src/agroprevision/api/app.py                      193      3    98%
src/agroprevision/api/donnees.py                   64      0   100%
src/agroprevision/api/performance.py               24      0   100%
src/agroprevision/interface/assistant.py          131      0   100%
src/agroprevision/interface/client_api.py          59      0   100%
src/agroprevision/interface/etat.py                34      0   100%
src/agroprevision/interface/libelles.py            43      0   100%
TOTAL                                            2609     20    99%
642 passed in 424.41s (0:07:04)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

642 tests (546 à la fin de la consigne 23). Couverture de `src/` : 99 % (≥ 98 % demandé). Les pages `dashboard/` sont testées avec `AppTest` (au moins un test par page) mais hors du calcul de couverture (hors `src/`).

## Ce qui n'est pas fait

- Hors périmètre, comme prévu : carte (EF-24), export CSV (EF-25), scénario (EF-16), voix (EF-37).
- Les **outils appelés** par l'agent ne sont pas affichés sur la page Assistant (seulement l'effet : sources, gabarit).
- Aucune capture (c'est à toi, L8) ; aucun appel réel pour contrôler l'écran de l'assistant (non autorisé).

## Observations et questions

1. **Ton `.env` ne permet pas de démarrer l'API telle quelle** : `AGRO_JWT_CLE` n'y est pas définie et `config/comptes_demo.json` n'existe pas.
   - L'essai de compose n'a marché qu'avec des valeurs temporaires passées par moi. Sans les deux, l'API refuse de démarrer et l'interface attend indéfiniment son healthcheck : **la démonstration ne démarre pas**.
   - Option recommandée : `docker compose --profile dev run --rm --no-deps dev python scripts/creer_comptes_demo.py`, puis une clé de 48 caractères dans `.env` (README) ; vérifier aussi que ton `.env` ne fixe pas `AGRO_API_PORT=8000`.
2. **Des chiffres affichés qui ne viennent pas de l'API** :
   - la page Parcelles compte elle-même les lignes (« n parcelle(s), dont m sans prévision ») : un simple comptage des lignes reçues, mais c'est un calcul local au sens strict d'EF-21 ;
   - les chiffres des réponses de l'assistant viennent des documents (cités) ou du gabarit (API) ; ceux du LLM sont écartés par D-70 sur le chemin de l'agent, mais pas sur le chemin documentaire, où un chiffre recopié d'un passage reste affiché.
   - Option recommandée : accepter le comptage (D-88 à préciser) ; la règle des chiffres documentaires est déjà celle de D-72.
3. **Un état qu'un producteur peut ne pas voir** : les mentions sont au-dessus de la réponse, mais dans l'historique ; une réponse mémorisée ancienne sur « cette année » reste servie sans expiration (seule sa date l'avertit). Les outils appelés ne sont pas montrés. Option recommandée : à juger sur les captures C09 et C13.
4. **Coût d'une démonstration de 10 minutes** : les quatre pages de données ne coûtent **aucun** appel ; le parcours prévu coûte environ **5 à 7 appels** (une question documentaire nouvelle, une prévision et une parcelle refusée), plus 1 par question préchargée la veille. Avec 20 requêtes par jour, une dizaine de questions du jury suffisent à basculer en mode de secours. La série de captures L8 coûte 6 à 8 appels : à faire **un autre jour** que la démonstration.
5. **2025 et identifiants réels** :
   - 2025 n'apparaît nulle part : l'API la retire dès la lecture des données, les campagnes des listes viennent de l'API (tests : listes 2022-2024, refus 422).
   - En revanche, les **identifiants réels de parcelle** (`PAR0223`…) et de coopérative sont affichés dans les pages Parcelles, NDVI et dans les réponses de l'assistant (le gabarit restaure l'identifiant en local, il n'est jamais envoyé à Google).
   - La moyenne NDVI agrège des parcelles d'autres coopératives (au moins 5 par décade).

**Questions pour Saliou** :
1. Valides-tu D-88 à D-90, y compris le point d'accès supplémentaire `/perimetre`, la moyenne NDVI sur toutes les coopératives avec le seuil de 5 parcelles, et le comptage des lignes de la page Parcelles ?
2. Les identifiants de parcelle et de coopérative affichés (`PAR0223`, `COOP-KAO-02`) peuvent-ils apparaître tels quels dans le rapport et sur les captures ?
3. EF-22 : la courbe « reconstruite » (interpolée et lissée) n'est pas affichée, car elle utiliserait des décades futures. Ce choix te convient-il ?
4. Crées-tu toi-même les comptes de démonstration et `AGRO_JWT_CLE` dans `.env` avant la répétition ?
5. Passes-tu AGRO-36 et AGRO-39 à « En revue » dans Jira ?
