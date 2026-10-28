# US21 — API de prévision : sécurité, sorties et temps (consigne 13, étape B)

> Code : `src/agroprevision/api/` (FastAPI). Tests : `tests/test_api.py` (23 tests, couverture du module API 99 %).
> Temps : `python scripts/mesurer_api.py artefacts/gru-tout-2022-2024-8334c7d 500` (Docker, 28/10/2026), sorties brutes dans `US21_api_temps.json`.
> **2025 n'est ni lue ni servie** : les lignes de 2025 sont écartées dès la lecture des fichiers, et toute date de 2025 reçoit un 422 « campagne scellée ».

## Points d'accès (EF-20)

| Point d'accès | Accès |
|---|---|
| `GET /previsions?parcelle_id&date[&expliquer]` | JWT ; technicien et responsable dans leur périmètre ; data scientist ; administrateur |
| `GET /cooperatives/{cooperative}/parcelles` | idem |
| `POST /auth/jeton` | connexion |
| `GET /sante` | libre |

Documentation OpenAPI : `/docs`. Le producteur reçoit 403 sur les deux points d'accès aux données (ROL-03 : assistant uniquement).

## Garanties vérifiées par les tests

| Garantie | Test |
|---|---|
| 401 sans jeton, jeton expiré, signé avec une autre clé, non signé (`alg=none`), rôle falsifié, compte inconnu | `test_sans_jeton_401`, `test_jetons_invalides_401` |
| Rôle × point d'accès : 5 rôles × 2 points d'accès × (dans / hors périmètre) | `test_roles_x_endpoints` |
| 422 : date mal formée ou absente, paramètre inconnu, identifiant hors motif ; campagne 2025 scellée, campagne absente, « trop tôt » avant la décade 7 ; erreurs sans écho de l'entrée | `test_entrees_hors_schema_422` |
| q10 ≤ q50 ≤ q90, q10 ≥ 0 ; version du modèle et SHA-256 des données ; note « l'explication porte sur q50 brut » ; même prévision après la décade 7 (série coupée à d7) | `test_prevision_triee_positive_versionnee` |
| Aucune valeur du fond (identifiants `id_obs`, valeurs numériques à décimales fines) dans **toutes** les réponses reçues, succès et erreurs, parcourues récursivement | `test_aucune_valeur_du_fond_dans_les_reponses` |
| Journaux : ni identifiant de parcelle, ni coopérative, ni jeton, ni identifiant de compte ; une erreur interne ne renvoie que « erreur interne » et ne journalise que le type d'exception | `test_journaux_sans_donnee_nominative`, `test_erreur_interne_sans_detail` |
| Refus de démarrer sans clé, avec une clé courte, avec la valeur d'exemple, ou sans comptes | `test_refus_de_demarrer_*` |
| 503 sans paquet ou avec un paquet altéré (la liste par coopérative reste servie) | `test_503_sans_paquet_ou_paquet_altere` |

Essai réel par `docker compose --profile api up -d api` sur le port 8010 (le port 8000 de ce poste est pris par un autre service), le 28/10 :
- sans clé : refus de démarrer (`ConfigurationInvalide: AGRO_JWT_CLE absente…`) ;
- avec clé : service « healthy » ; 401 sans jeton ; 200 avec un q50 de 0,967 t/ha dans [0,809 ; 1,159] et 3 facteurs ; 403 hors périmètre.

## Temps (500 parcelles-campagnes distinctes de 2022 à 2024, à la date de leur décade 7)

Conditions : client de test FastAPI **en processus** (sans réseau), séquentiel, CPU, Docker (Linux x86_64, 8 cœurs), journal actif. Toutes les requêtes ont répondu 200.

| | Médiane | 90e centile | 95e centile | Max |
|---|---|---|---|---|
| Prévision seule (`expliquer=false`) | 146 ms | 210 ms | **253 ms** | 583 ms |
| Prévision + explication (défaut) | 283 ms | 383 ms | **432 ms** | 936 ms |

- **ENF-01** (moins de 300 ms pour 95 % des requêtes) : atteint pour la prévision seule (p95 = 253 ms) ; **non atteint** avec l'explication (p95 = 432 ms), qui est le comportement par défaut. La mesure est en processus, sur le poste de développement et non sur un « poste cible », qui reste à définir.
- Ces temps **ne mesurent pas l'assistant** : le statut d'ENF-02 ne change pas.
