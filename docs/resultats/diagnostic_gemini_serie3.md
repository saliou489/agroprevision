# Diagnostic Gemini, série 3 (consigne 20, série `consigne20`) : sorties réelles

> Généré par `scripts/diagnostic_gemini.py --serie consigne20` le 2026-11-02T00:14:06Z. Modèle principal de la série : `gemini-3.8-flash` (modèle du `.env` non modifié). Appels HTTP : 8 sur 12 autorisés. Relance et repli D-75 DÉSACTIVÉS (erreur brute mesurée). Aucune température envoyée (D-74). Un appel par ligne : mesures isolées, PAS des médianes.

| N° | Début (UTC) | Palier | Modèle | Réflexion | Code HTTP | Temps total | Jetons entrée / sortie / réflexion | Taille du corps (octets) | Erreur |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-11-02T00:11:28Z | 2ter | `gemini-3.8-flash` | low | aucun | 90.401 s | non renvoyés | 11094 | locale : ReadTimeout |
| 2 | 2026-11-02T00:13:59Z | 2ter, repli 1 | `gemini-3.6-flash` | low | 200 | 1.393 s | 2572 / 58 / — | 11094 | — |
| 3 | 2026-11-02T00:14:00Z | fumée | `gemini-3.6-flash` | low | 200 | 1.335 s | 2572 / 60 / — | 11094 | — |
| 4 | 2026-11-02T00:14:02Z | fumée | `gemini-3.6-flash` | low | 200 | 1.03 s | 3584 / 23 / — | 11077 | — |
| 5 | 2026-11-02T00:14:03Z | fumée | `gemini-3.6-flash` | low | 200 | 0.854 s | 532 / 41 / — | 2143 | — |
| 6 | 2026-11-02T00:14:04Z | fumée | `gemini-3.6-flash` | low | 200 | 1.132 s | 758 / 87 / — | 2799 | — |
| 7 | 2026-11-02T00:14:05Z | fumée | `gemini-3.6-flash` | low | 200 | 0.889 s | 532 / 41 / — | 2143 | — |
| 8 | 2026-11-02T00:14:06Z | fumée | `gemini-3.6-flash` | low | 429 | 0.35 s | non renvoyés | 2794 | voir le corps ci-dessous |

## Pauses enregistrées

- après l'appel 1 : 60 s à partir de 2026-11-02T00:12:59Z (erreur de disponibilité (None))

## Corps d'erreur renvoyés par Google (recopiés, clé et en-têtes exclus)

Appel 8 (`gemini-3.6-flash`, 429) :

```json
{"error": {"code": 429, "message": "You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 5, model: gemini-3.6-flash, description: Generate content requests per minute limit exceeded on Free Tier. See https://ai.google.dev/gemini-api/docs/rate-limits.\nPlease retry in 54.02296533s.", "status": "RESOURCE_EXHAUSTED", "details": [{"@type": "type.googleapis.com/google.rpc.Help", "links": [{"description": "Learn more about Gemini API quotas", "url": "https://ai.google.dev/gemini-api/docs/rate-limits"}]}, {"@type": "type.googleapis.com/google.rpc.QuotaFailure", "violations": [{"description": "Generate content requests per minute limit exceeded on Free Tier. See https://ai.google.dev/gemini-api/docs/rate-limits.", "quotaMetric": "generativelanguage.googleapis.com/generate_content_free_tier_requests", "quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier", "quotaDimensions": {"location": "global", "model": "gemini-3.6-flash"}, "quotaValue": "5"}]}, {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "54s"}]}}
```


## Repère externe (ce n'est pas la même mesure)

- Google AI Studio, test manuel de Saliou le 01/11/2026 vers 19:10 UTC, réflexion low : 3.5 s (une mesure, lue sur l'interface, prompt voisin mais pas identique : voir la série 2).

## Issue de la série

- Le modèle principal a échoué ; `gemini-3.6-flash` a répondu. Seul l'essai de fumée est enchaîné sur ce modèle (le modèle principal reste celui du `.env` tant que Saliou n'a pas décidé). Arrêt sur erreur pendant l'essai de fumée (aucune relance).
- 3 non lancé : palier 2 ter du modèle principal en échec (seul la fumée est permise sur le modèle de repli)

## Ce que chaque appel prouve et ne prouve pas

- **Appel 1** : prouve que aucune réponse HTTP (ReadTimeout) en 90.401 s ; ne prouve pas : la cause (réseau, service, requête) ; un effet de la température.
- **Appel 2** : prouve que Google a répondu 200 avec `gemini-3.6-flash` en 1.393 s (palier 2ter, repli 1) ; ne prouve pas : une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2.
- **Appel 3** : prouve que Google a répondu 200 avec `gemini-3.6-flash` en 1.335 s (palier fumée) ; ne prouve pas : une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2.
- **Appel 4** : prouve que Google a répondu 200 avec `gemini-3.6-flash` en 1.03 s (palier fumée) ; ne prouve pas : une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2.
- **Appel 5** : prouve que Google a répondu 200 avec `gemini-3.6-flash` en 0.854 s (palier fumée) ; ne prouve pas : une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2.
- **Appel 6** : prouve que Google a répondu 200 avec `gemini-3.6-flash` en 1.132 s (palier fumée) ; ne prouve pas : une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2.
- **Appel 7** : prouve que Google a répondu 200 avec `gemini-3.6-flash` en 0.889 s (palier fumée) ; ne prouve pas : une médiane, la qualité de la réponse, la cause des échecs des séries 1 et 2.
- **Appel 8** : prouve que Google a refusé CET appel (429) avec `gemini-3.6-flash` à 2026-11-02T00:14:06Z ; ne prouve pas : l'état du service à une autre heure, la cause du délai de la série 1, un effet de la température.

## Réponses reçues (à relire, aucune conclusion de qualité)

**repli1** (`gemini-3.6-flash`, mode `gemini`, citations : S09 p. 6-8; S08 p. 1-4) :

> Pour utiliser un stock de graines d'arachide comme semences, la moyenne des taux de germination doit être d'au moins 85% [3]. Les normes de laboratoire pour les semences certifiées indiquent un taux de germination requis de 70% [2].


## Essai de fumée sur `gemini-3.6-flash` : bilan (détail dans `docs/resultats/essai_fumee_gemini_serie3.md`)

| Question | Mode | Temps total | Appels | Jetons | Toutes les vérifications |
|---|---|---|---|---|---|
| F1 | `gemini` | 1.379 s | 1 | {"promptTokenCount": 2572, "candidatesTokenCount": 60, "totalTokenCount": 2632} | oui |
| F2 | `gemini` | 1.082 s | 1 | {"promptTokenCount": 3584, "candidatesTokenCount": 23, "totalTokenCount": 3607} | oui |
| F3 | `gabarit` | 2.173 s | 2 | {"promptTokenCount": 1290, "candidatesTokenCount": 128, "totalTokenCount": 1418} | oui |
| F4 | non traitée | — | — | — | — |
| F5 | non traitée | — | — | — | — |

## Vérifications globales

| Vérification | Résultat |
|---|---|
| aucune_temperature_envoyee | oui |
| au_plus_12_appels | oui |
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_des_rapports | oui |

## Non mesuré

- délai du premier jeton (envoi progressif non implémenté) ;
- médiane, temps à froid et à chaud (un appel par ligne) ;
- effet de la température : aucune conclusion (D-74) ;
- qualité des réponses (réservée à Saliou et aux 20 questions de référence) ;
- seuil de refus : NON réglé sur ce diagnostic.

## Constats (rédigés à la main après la série, valeurs du tableau seulement)

- **`gemini-3.8-flash` n'a de nouveau rien renvoyé en 90 s** (appel 1, ReadTimeout, 02/11/2026 vers 00:11 UTC). C'est le même symptôme qu'en série 1 (consigne 18) ; la série 2 avait reçu un 503 « high demand ». Sur trois jours et trois heures différentes, ce modèle n'a jamais répondu à la question F1 par notre chemin.
- **`gemini-3.6-flash` répond en 0,85 à 1,4 s** au même prompt (appel 2 : 11 094 octets, identique à l'appel 1 ; 2 572 jetons d'entrée), avec la même clé, le même conteneur et le même client httpx, sans température, en réflexion low. Ce n'est donc ni la clé, ni le réseau du conteneur, ni le format de la requête, ni la taille du prompt qui empêchent la réponse : le blocage est propre à `gemini-3.8-flash` aux heures testées. La cause chez Google (charge, accès du palier gratuit, autre) n'est pas connue.
- **Rien n'est conclu sur la température** : elle n'était envoyée dans aucun des appels.
- **Quota du palier gratuit** : Google a refusé l'appel 8 avec un 429 `RESOURCE_EXHAUSTED`, « limit: 5 » requêtes par minute pour `gemini-3.6-flash` (`GenerateRequestsPerMinutePerProjectPerModel-FreeTier`), avec « retry in 54 s ». Les appels 2 à 7 avaient été envoyés en 7 s. Une question de parcelle coûte au moins 2 appels : avec ce quota, une démonstration ne peut pas enchaîner plus de 2 ou 3 questions par minute.
- **Libellé de la pause** : « erreur de disponibilité (None) » signifie que l'appel 1 n'a reçu aucun code HTTP (délai dépassé). Le libellé est celui du script, laissé tel quel.
- Le palier 3 (niveau medium) n'a pas été lancé : la consigne n'enchaîne que la fumée sur un modèle de repli.
