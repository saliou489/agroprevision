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

## Consigne 14 (29/10/2026) — explication du GRU en lot, mêmes résultats

**Constat** : les 100 permutations d'une parcelle étaient déjà évaluées en un seul appel au modèle (2 900 lignes hybrides). Le coût venait surtout de la **construction** de ces lignes (≈ 47 ms) et de leur **préparation** sklearn (≈ 41 ms), plus que du réseau lui-même (≈ 18 ms).

**Changement** (`QuantilesGRU.sortie_brute_hybrides`) : les lignes hybrides ne sont plus construites.
- La préparation agit colonne par colonne. On prépare donc la parcelle et ses variantes de culture en un seul appel, puis on rassemble les colonnes déjà préparées.
- Le fond préparé est mis en cache par paquet ; ce cache n'est jamais sauvegardé.
- Seule l'imputation de l'engrais dépend d'une autre colonne, la culture. Elle est traitée par des variantes croisées.

Méthode, `N_PERMUTATIONS` (100), graine et tirages sont **inchangés**.

**Égalité vérifiée** à graine égale, contre l'ancienne implémentation :

| Jeu comparé | Écart max sur les contributions | Écart max sur la base | Additivité |
|---|---|---|---|
| `gru-tout-2022-2024-8334c7d`, 200 parcelles réelles (2024 et 2022, dont 5 sans engrais) | **0,0** | **0,0** | 1,2·10⁻⁷ |
| `gru-sans_parcelle-2022-2024-8334c7d`, mêmes parcelles | **0,0** | **0,0** | 5,7·10⁻⁸ |
| test `tests/test_prevision.py::test_explication_rapide_identique_a_l_ancienne` (115 parcelles, avec et sans imputation croisée) | ≤ 10⁻⁶ exigé | ≤ 10⁻⁶ exigé | ≤ 10⁻⁵ exigé |

**Temps** : `scripts/mesurer_api.py`, 500 requêtes, même procédure que ci-dessus. Les mesures sont faites **en alternance** (ancien code puis nouveau, trois fois), car ce poste varie beaucoup d'une heure à l'autre : la mesure du 28/10 donnait un p95 de 432 ms pour l'ancien code.

| Tour | Ancien : médiane / p95, avec explication | Nouveau : médiane / p95, avec explication | Ancien : p95 sans explication | Nouveau : p95 sans explication |
|---|---|---|---|---|
| 1 | 182,8 / 286,6 ms | 146,1 / 203,6 ms | 164,2 ms | 118,0 ms |
| 2 | 198,2 / 337,9 ms | 167,3 / 259,8 ms | 171,5 ms | 158,4 ms |
| 3 | 173,0 / 299,4 ms | 164,6 / 272,5 ms | 197,0 ms | 181,8 ms |

`US21_api_temps.json` contient le tour 3 du nouveau code (médiane 164,6 ms, p90 et p95 dans le fichier).

**Lecture** :
- Le nouveau code est plus rapide à chaque tour : p95 avec explication de 204 à 273 ms, contre 287 à 338 ms avant.
- Il passe sous 300 ms dans les trois tours, mais **avec une marge faible** (273 ms) et sur un poste très variable. La mesure est faite en processus, sans réseau, et le « poste cible » n'est pas défini. **ENF-01 reste partiellement conforme** : il faudrait une mesure sur le poste cible.
- **Options non appliquées** :
  - cache des explications par (paquet, parcelle, date) : l'explication est déterministe à graine fixe ;
  - préparation des variables statiques sans pandas ;
  - mesure sur la machine de l'école.
