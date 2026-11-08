# Essai de fumée Gemini, série 3 (consigne 20, série `consigne20`) : sorties réelles

> Généré par `scripts/diagnostic_gemini.py --serie consigne20` (réflexion low, sans température, relance et repli désactivés, règles D-72 et D-73 actives) le 2026-11-02T00:14:06Z. Modèle : `gemini-3.6-flash`. Tentative 1. Appels HTTP : 6 (cumul de la série, diagnostic compris : 8 sur 12). Ces 5 questions sont des questions de TEST, pas les 20 questions de référence. Les identifiants de parcelle sont remplacés par leur alias.

## Arrêt sur erreur

- Code HTTP : 429
- Message de Google : You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. 
* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 5, model: gemini-3.6-flash, description: Generate content requests per minute limit exceeded on Free Tier. See https://ai.google.dev/gemini-api/docs/rate-limits.
Please retry in 54.02296533s.

## F1 (corpus)

**Question** : Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide comme semences ?

**Attendu (court)** : au moins 85 % (S08, fiche technique arachide, page 4)

**Réponse affichée** :

> Pour pouvoir utiliser un stock de graines comme semences, la moyenne des taux de germination doit être d'au moins 85 % [3]. Cependant, pour les normes d'analyse de laboratoire des semences certifiées, le taux de germination requis est de 70 % [2].

- Mode : `gemini`
- Citations : S09 p. 6-8; S08 p. 1-4
- Temps total : 1.379 s ; appels HTTP : 1 ; jetons : {"promptTokenCount": 2572, "candidatesTokenCount": 60, "totalTokenCount": 2632}

| Vérification | Résultat |
|---|---|
| francais | oui |
| citations_au_plus_3 | oui |
| citations_retrouvees | oui |
| aucun_identifiant_reel_envoye | oui |

## F2 (corpus)

**Question** : Quelle est la durée du cycle de la variété de mil ISMI 9507 ?

**Attendu (court)** : 85 jours (S10, fiche technique ISMI 9507, page 2)

**Réponse affichée** :

> Le cycle de la variété de mil ISMI 9507 est de 85 jours [1].

- Mode : `gemini`
- Citations : S10 p. 1-2
- Temps total : 1.082 s ; appels HTTP : 1 ; jetons : {"promptTokenCount": 3584, "candidatesTokenCount": 23, "totalTokenCount": 3607}

| Vérification | Résultat |
|---|---|
| francais | oui |
| citations_au_plus_3 | oui |
| citations_retrouvees | oui |
| aucun_identifiant_reel_envoye | oui |

## F3 (parcelle)

**Question** : Quel rendement prévoir pour la parcelle PARCELLE_1 à la décade 7 de la campagne 2023, le 2023-09-15 ?

**Attendu (court)** : chiffre du gabarit (D-70), alias restauré localement ; mil, 2023

**Réponse affichée** :

> Pour la parcelle PARCELLE_1 (Mil, campagne 2023), le rendement prévu au 2023-09-15 est de 0,89 t/ha, avec un intervalle à 80 % allant de 0,71 à 1,03 t/ha. Facteurs principaux : Culture et variété (baisse, -0,29 t/ha) ; Verdure à la décade 4 (baisse, -0,04 t/ha) ; Verdure à la décade 7 (NDVI de fin de période) (baisse, -0,04 t/ha).

- Mode : `gabarit`
- Citations : aucune
- Temps total : 2.173 s ; appels HTTP : 2 ; jetons : {"promptTokenCount": 1290, "candidatesTokenCount": 128, "totalTokenCount": 1418}

| Vérification | Résultat |
|---|---|
| francais | oui |
| citations_au_plus_3 | oui |
| citations_retrouvees | oui |
| aucun_identifiant_reel_envoye | oui |
| chiffre_du_gabarit | oui |
| aucun_mot_cooperative_departement_envoye | oui |
| alias_restaure | oui |

## F4 (parcelle)

**Question** : Quel rendement prévoir pour la parcelle PARCELLE_1 à la décade 7 de la campagne 2024, le 2024-08-31 ?

**Attendu (court)** : chiffre du gabarit (D-70), alias restauré localement ; arachide, 2024

**Non traitée** : You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://ai.google.dev/gemini-api/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. 
* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 5, model: gemini-3.6-flash, description: Generate content requests per minute limit exceeded on Free Tier. See https://ai.google.dev/gemini-api/docs/rate-limits.
Please retry in 54.02296533s.

## F5 (hors_corpus)

**Question** : Quelle est la capitale de l'Australie ?

**Attendu (court)** : refus (hors du corpus)

**Non traitée** : essai arrêté avant

## Vérifications globales

| Vérification | Résultat |
|---|---|
| aucune_temperature_envoyee | oui |
| au_plus_12_appels | oui |
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_des_rapports | oui |

## Non mesuré

- délai du premier jeton : il faut l'envoi progressif (streaming), non implémenté ;
- temps « à froid » et « à chaud » : un seul passage ici ;
- qualité des réponses : jugement réservé à Saliou et aux 20 questions de référence (non écrites) ;
- seuil de refus : NON réglé sur cet essai (SEUIL_PROVISOIRE inchangé).

## Constats (rédigés à la main après l'essai)

- **Modèle de repli** : l'essai a tourné sur `gemini-3.6-flash`, parce que `gemini-3.8-flash` n'a pas répondu en 90 s au palier 2 ter (voir `diagnostic_gemini_serie3.md`). Le modèle de l'assistant reste celui du `.env` (`gemini-3.8-flash`) tant que Saliou n'a pas décidé.
- **Première réponse réelle d'un LLM à une question du corpus** : F1 et F2 donnent la valeur attendue (« au moins 85 % », « 85 jours »), en français, avec des citations qui pointent des passages réellement retrouvés. F1 ajoute un second chiffre tiré de S09 (70 %, normes de laboratoire), cité. La qualité n'est pas jugée ici.
- **F3 (parcelle)** : l'agent a appelé `prevoir_rendement` avec l'alias, l'identifiant réel a été restauré localement et le chiffre affiché est celui du gabarit. Le commentaire du LLM a été écarté (mode `gabarit`) ; son texte brut n'est pas conservé par le script, donc la règle qui l'a écarté (D-70/D-72 ou langue) n'est pas connue.
- **F4 et F5 non traitées** : quota du palier gratuit (5 requêtes par minute pour ce modèle), 429 au 7e appel envoyé en 7 s. Le refus hors corpus (F5) n'est donc pas vérifié avec un vrai LLM. Avec la recherche locale, la question F5 aurait pu être refusée sous le seuil sans appel, mais elle n'a pas été posée.
- Aucun identifiant réel ni mot « coopérative » ou « département » dans les prompts envoyés (vérification automatique) ; aucune trace de la clé.
