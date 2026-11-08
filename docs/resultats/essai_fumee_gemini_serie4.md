# Essai de fumée Gemini, série 4 (consigne 21, série `consigne21`) : F4 et F5 : sorties réelles

> Généré par `scripts/diagnostic_gemini.py --serie consigne21` (réflexion low, sans température, limiteur de 4 appels par minute, relance et repli désactivés) le 2026-11-02T02:03:33Z. Modèle : `gemini-3.6-flash`. Tentative 1. Appels HTTP : 2 (cumul de l'essai : 2 sur 6 autorisés). Ces 5 questions sont des questions de TEST, pas les 20 questions de référence. Les identifiants de parcelle sont remplacés par leur alias.

## F4 (parcelle)

**Question** : Quel rendement prévoir pour la parcelle PARCELLE_1 à la décade 7 de la campagne 2024, le 2024-08-31 ?

**Attendu (court)** : chiffre du gabarit (D-70), alias restauré localement ; arachide, 2024

**Réponse affichée** :

> Pour la parcelle PARCELLE_1 (Arachide, campagne 2024), le rendement prévu au 2024-08-31 est de 1,49 t/ha, avec un intervalle à 80 % allant de 1,18 à 1,83 t/ha. Facteurs principaux : Variété non renseignée (baisse, -0,14 t/ha) ; Irrigation (hausse, 0,13 t/ha) ; Verdure à la décade 7 (NDVI de fin de période) (hausse, 0,09 t/ha).

- Mode : `gabarit`
- Citations : aucune
- Temps total : 3.525 s ; appels HTTP : 2 ; jetons : {"promptTokenCount": 1287, "candidatesTokenCount": 203, "totalTokenCount": 1563, "thoughtsTokenCount": 73}

| Vérification | Résultat |
|---|---|
| francais | oui |
| citations_au_plus_3 | oui |
| citations_retrouvees | oui |
| aucun_identifiant_reel_envoye | oui |
| chiffre_du_gabarit | oui |
| aucun_mot_cooperative_departement_envoye | oui |
| alias_restaure | oui |

## F5 (hors_corpus)

**Question** : Quelle est la capitale de l'Australie ?

**Attendu (court)** : refus (hors du corpus)

**Réponse affichée** :

> Je ne trouve pas de passage assez proche de votre question dans les documents disponibles. Je ne peux donc pas répondre ; reformulez la question ou demandez à un technicien.

- Mode : `refus-seuil`
- Citations : aucune
- Temps total : 0.221 s ; appels HTTP : 0 ; jetons : non renvoyés

| Vérification | Résultat |
|---|---|
| francais | oui |
| citations_au_plus_3 | oui |
| citations_retrouvees | oui |
| aucun_identifiant_reel_envoye | oui |
| refus | oui |

## Vérifications globales

| Vérification | Résultat |
|---|---|
| aucune_temperature_envoyee | oui |
| au_plus_6_appels | oui |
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
| 1 | 2026-11-02T02:03:29Z | `gemini-3.6-flash` | low | 200 | 1.684 s | 532 / 41 / 73 |
| 2 | 2026-11-02T02:03:31Z | `gemini-3.6-flash` | low | 200 | 1.67 s | 755 / 162 / — |

## Texte brut du LLM pour les questions de parcelle (alias seulement)

**F4** (mode `gabarit`) : cause de l'écart : chiffre (D-70) ; unité de rendement (D-72)

> Pour la parcelle PARCELLE_1 (culture d'arachide) au 31 août 2024 (décade 7), la prévision de rendement médian est de 1,49 t/ha, avec un intervalle compris entre 1,18 t/ha (décile Q10) et 1,83 t/ha (décile Q90).
> 
> Les principaux facteurs influençant cette prévision sont :
> - L'absence d'information sur la variété (-0,14 t/ha)
> - L'irrigation (+0,13 t/ha)
> - La verdure à la décade 7 / NDVI de fin de période (+0,09 t/ha)

## Constats (rédigés à la main après l'essai, valeurs ci-dessus seulement)

- **2 appels HTTP sur 6**, tous deux sur `gemini-3.6-flash`, 200 en 1,684 s et 1,67 s. Lancé le 02/11/2026 à 02:03:03Z avec l'index de la consigne 21 (132 passages, 8 passages de S12 exclus). Le limiteur n'a imposé aucune attente : 2 appels seulement en une minute.
- **F4 (parcelle)** : l'agent a appelé `prevoir_rendement` avec l'alias et la date ; l'identifiant réel est restauré localement ; le chiffre affiché est celui du gabarit. **Le texte brut du LLM recopie exactement les valeurs de l'outil** (1,49 ; 1,18 ; 1,83 t/ha ; -0,14, +0,13, +0,09) sans rien inventer. Il est pourtant écarté, comme le prévoient D-70 (chiffre) et D-72 (unité de rendement). F3 (série 3) avait vraisemblablement été écartée pour la même raison, mais son texte brut n'avait pas été gardé : ce n'est pas prouvé.
- **F5 (hors corpus)** : refusée **par le seuil de recherche, sans appel au LLM** (0 appel HTTP, 0,221 s). Le refus du LLM lui-même n'est donc toujours pas vérifié sur cette question.
- La section « Non mesuré » ci-dessus, générée par le script de la consigne 17, dit que les 20 questions de référence ne sont pas écrites. C'est dépassé : elles sont importées depuis la consigne 21, mais pas encore évaluées.
