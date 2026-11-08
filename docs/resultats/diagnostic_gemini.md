# Diagnostic du délai Gemini (consigne 18) : sorties réelles

> Généré par `scripts/diagnostic_gemini.py` le 2026-11-01T16:14:52Z. Modèle : `gemini-3.8-flash`. Appels HTTP : 2 sur 12 autorisés. Un appel par palier et par niveau : ce sont des mesures isolées, PAS des médianes. Aucune cause n'est avancée sans mesure.

| Palier | Contenu | Réflexion | Délai de lecture | Code HTTP | Temps total | Appels | Jetons (champs de Google) | Résultat |
|---|---|---|---|---|---|---|---|---|
| 1 | appel minimal (instruction fixe et demande triviale) | low | 60 s | 200 | 5.559 s | 1 | {"promptTokenCount": 164, "candidatesTokenCount": 11, "totalTokenCount": 369, "thoughtsTokenCount": 194} | réussi |
| 2 | question F1 complète (3 passages, alias, journal) | low | 90 s | aucun | 91.723 s | 1 | non renvoyés | échec : échec du transport (ReadTimeout) : The read operation timed out |
| 3 | question F1 complète, niveau moyen | medium | 90 s | — | — | — | — | non lancé : palier 2 en échec |
| 4 | essai de fumée, 5 questions de test | low | 90 s | — | — | — | — | non lancé : palier 2 en échec |

## Arrêt sur erreur

- Erreur locale : échec du transport (ReadTimeout) : The read operation timed out

## Ce que chaque palier prouve et ne prouve pas

- **Palier 1** : prouve, si réussi : la clé, le modèle, le réseau du conteneur et le format de la requête sont acceptés ; temps d'un appel minimal ; ne prouve pas : la latence sur un vrai prompt ; une seule mesure, pas une médiane.
- **Palier 2** : prouve, si réussi : la question F1 complète aboutit en low ; temps et jetons de CET appel ; ne prouve pas : la qualité de la réponse ; une médiane ; le délai du premier jeton.
- **Palier 3** : prouve, si réussi : l'écart de temps entre low et medium sur la même question, un appel chacun ; ne prouve pas : une différence stable (un appel par niveau ; ordre fixe low puis medium, effets de cache inconnus).
- **Palier 4** : prouve, si réussi : le circuit complet (chaîne, agent, alias, gabarit, refus) avec un vrai LLM sur 5 questions de test ; ne prouve pas : EVA-01 à 05 (20 questions de référence non écrites), ENF-02 (pas de médiane), la qualité.

## Réponses reçues (à relire, aucune conclusion de qualité)

**Palier 1** : Je ne sais pas d'après les documents disponibles.

**Palier 2** (mode `—`, citations : aucune) :

> (aucune)


## Vérifications globales

| Vérification | Résultat |
|---|---|
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_du_rapport | oui |

## Non mesuré

- délai du premier jeton (envoi progressif non implémenté) ;
- temps à froid et à chaud, médiane (un seul appel par palier) ;
- qualité des réponses (réservée à Saliou et aux 20 questions de référence) ;
- seuil de refus : NON réglé sur ce diagnostic.
## Constats relevés à la main après l'exécution (01/11/2026)

> Faits mesurés seulement ; aucune cause n'est établie.

- **Palier 1 réussi** : code 200 en 5,559 s, niveau `low`. Champs de `usageMetadata` réellement renvoyés par Google : `promptTokenCount` (164), `candidatesTokenCount` (11), `thoughtsTokenCount` (194), `totalTokenCount` (369). Le modèle a réfléchi (194 jetons) même en `low`. La clé, le modèle, le réseau du conteneur et le format de la requête (`system_instruction`, `thinkingConfig.thinkingLevel`) sont donc acceptés.
- **Réponse du palier 1** : « Je ne sais pas d'après les documents disponibles. ». Le modèle a appliqué la consigne système fixe (répondre seulement avec des passages, ici absents) au lieu de répondre « bleu » : c'est le comportement demandé par cette consigne, pas une erreur.
- **Palier 2 en échec** : aucune réponse HTTP en 90 s (temps total 91,723 s, `ReadTimeout`). Le prompt envoyé est identique à celui de la consigne 17 : 10 130 caractères, 1 668 mots, consigne système, question F1 et 3 passages publics (S09 p. 3, S08 p. 1, S08 p. 4). Ce prompt n'a donc reçu aucune réponse ni en 30 s (31/10) ni en 90 s (01/11).
- **Contenu du prompt du palier 2** (relecture du journal local) : 0 identifiant de parcelle, d'observation ou de coopérative ; 0 mot « coopérative » ou « département » ; **19 traits d'union conditionnels** (U+00AD, SOFT HYPHEN) venus de l'extraction du PDF S08. C'est un fait relevé, PAS une cause démontrée.
- **Écart entre les paliers 1 et 2** : environ 14 fois plus de caractères (703 contre 10 130), et des passages délimités par `<<<PASSAGE …>>>`. Rien ne permet ici d'attribuer le délai à la taille, aux passages ou à un caractère particulier : il faudrait un palier intermédiaire (même question, un seul passage, ou passages nettoyés), qui n'était pas prévu par la consigne 18.
- **Arrêt** : au premier dépassement de délai, comme la consigne l'exige. Les paliers 3 et 4 n'ont pas eu lieu. 2 appels HTTP utilisés sur 12.
