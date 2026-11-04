# Essai de fumée Gemini, modèle de relais (consigne 23, série `consigne23`) : F1 et F2 : sorties réelles

> Généré par `scripts/diagnostic_gemini.py --serie consigne23` (réflexion low, sans température, limiteur de 4 appels par minute, relance et repli désactivés) le 2026-11-04T19:13:50Z. Modèle : `gemini-3.5-flash-lite`. Tentative 1. Appels HTTP : 1 (cumul de l'essai : 1 sur 3 autorisés). Ces 5 questions sont des questions de TEST, pas les 20 questions de référence. Les identifiants de parcelle sont remplacés par leur alias.

## Arrêt sur erreur

- Code HTTP : 503
- Message de Google : This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.

## F1 (corpus)

**Question** : Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide comme semences ?

**Attendu (court)** : au moins 85 % (S08, fiche technique arachide, page 4)

**Non traitée** : This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.

## F2 (corpus)

**Question** : Quelle est la durée du cycle de la variété de mil ISMI 9507 ?

**Attendu (court)** : 85 jours (S10, fiche technique ISMI 9507, page 2)

**Non traitée** : essai arrêté avant

## Vérifications globales

| Vérification | Résultat |
|---|---|
| aucune_temperature_envoyee | oui |
| au_plus_3_appels | oui |
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_du_rapport | oui |

## Non mesuré

- délai du premier jeton : il faut l'envoi progressif (streaming), non implémenté ;
- temps « à froid » et « à chaud » : un seul passage ici ;
- qualité des réponses : jugement réservé à Saliou et aux 20 questions de référence (non écrites) ;
- seuil de refus : NON réglé sur cet essai (SEUIL_PROVISOIRE inchangé).

## Appels HTTP (un par ligne)

| N° | Début (UTC) | Modèle | Réflexion | Code HTTP | Temps | Jetons entrée / sortie / réflexion |
|---|---|---|---|---|---|---|
| 1 | 2026-11-04T19:13:45Z | `gemini-3.5-flash-lite` | low | 503 | 4.117 s | non renvoyés |

## Texte brut du LLM pour les questions de parcelle (alias seulement)

