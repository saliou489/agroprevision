# Diagnostic du délai Gemini, série 2 (consigne 19, série `consigne19`) : sorties réelles

> Généré par `scripts/diagnostic_gemini.py --serie consigne19` le 2026-11-01T19:49:10Z. Modèle : `gemini-3.8-flash`. Appels HTTP : 1 sur 12 autorisés. Différences avec la série 1 (consigne 18) : aucune température envoyée (D-74, proposée) ; césures invisibles retirées à l'extraction du corpus ; heure et jour différents. Un appel par palier et par niveau : mesures isolées, PAS des médianes. Taille du corps : JSON sérialisé localement, en octets UTF-8.

| Palier | Contenu | Réflexion | Délai de lecture | Code HTTP | Temps total | Appels | Taille du corps (octets) | generationConfig envoyé | Jetons (champs de Google) | Résultat |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 bis | question F1 complète (3 passages, alias, journal), sans température | low | 90 s | 503 | 3.903 s | 1 | 11085 | `{"thinkingConfig": {"thinkingLevel": "low"}}` | non renvoyés | échec : This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later. |
| 3 | question F1 complète, niveau moyen, sans température | medium | 90 s | — | — | — | — | — | — | non lancé : palier 2 bis en échec (STOP) |
| fumée | essai de fumée, 5 questions de test | low | 90 s | — | — | — | — | — | — | non lancé : palier 2 bis en échec (STOP) |

## Repère externe (ce n'est pas la même mesure)

- Google AI Studio, test manuel de Saliou le 01/11/2026 vers 19:10 UTC, mêmes instructions et même message que le palier 2, réflexion low, outils désactivés : réponse correcte en 3.5 s (une mesure, lue sur l'interface).
- Palier 2 bis : 3.903 s, mesuré par une horloge monotone autour de toute la chaîne (recherche locale comprise, conteneur, client httpx, réseau de l'hôte).

## Arrêt sur erreur

- Code HTTP : 503 ; message de Google : This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.

## Pistes restantes (aucune privilégiée, aucune prouvée)

- taille de la requête envoyée depuis le conteneur ;
- réseau de l'hôte (ou du conteneur) ;
- quota ou projet Google de la clé, différent de celui d'AI Studio ;
- en-têtes ou protocole du client HTTP (httpx, HTTP/1.1).
- Test proposé à Saliou, sans appel compté ici : la même requête envoyée depuis l'hôte, hors Docker, ou la clé du projet testée dans AI Studio.

## Ce que chaque palier prouve et ne prouve pas

- **2bis** : prouve, si réussi : la question F1 complète aboutit par notre chemin (conteneur, client httpx, sans température) ; temps et jetons de CET appel ; ne prouve pas : que la température était la cause (d'autres choses ont changé : heure, césures retirées, état du service de Google) ; une médiane ; le délai du premier jeton ; la qualité.
- **3** : prouve, si réussi : l'écart de temps entre low et medium sur la même question, un appel chacun ; ne prouve pas : une différence stable (un appel par niveau ; ordre fixe low puis medium, effets de cache inconnus).
- **fumee** : prouve, si réussi : le circuit complet (chaîne, agent, alias, gabarit, refus) avec un vrai LLM sur 5 questions de test ; ne prouve pas : EVA-01 à 05 (20 questions de référence non écrites), ENF-02 (pas de médiane), la qualité.

## Réponses reçues (à relire, aucune conclusion de qualité)

**Palier 2bis** (mode `—`, citations : aucune) :

> (aucune)


## Vérifications globales

| Vérification | Résultat |
|---|---|
| aucune_temperature_envoyee | oui |
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_des_rapports | oui |

## Non mesuré

- délai du premier jeton (envoi progressif non implémenté) ;
- temps à froid et à chaud, médiane (un seul appel par palier) ;
- la cause du blocage de la série 1 : aucune n'est démontrée par une série réussie ;
- qualité des réponses (réservée à Saliou et aux 20 questions de référence) ;
- seuil de refus : NON réglé sur ce diagnostic.

## Constats relevés à la main après l'exécution (01/11/2026)

> Faits mesurés seulement ; aucune cause n'est établie. Lancement à 19:48:31 UTC, appel unique à 19:49:06 UTC (journal local), fin à 19:49:13 UTC.

- **Palier 2 bis en échec, mais d'une autre nature que la série 1** : cette fois Google a **répondu**, avec le code HTTP **503** en 3,903 s et le message « This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later. ». Aucun `usageMetadata` renvoyé. En série 1, la même question n'avait reçu **aucune réponse HTTP** en 30 s (31/10) ni en 90 s (01/11, `ReadTimeout`).
- **Ce que ce 503 prouve** : la requête de 11 085 octets (JSON local), sans `temperature`, a traversé le conteneur et le réseau de l'hôte, a été reçue par Google et a reçu une réponse en moins de 4 s. **Ce qu'il ne prouve pas** : que la température était la cause du blocage de la série 1 (la requête n'a pas été traitée) ; que la taille, le réseau, le quota ou le client HTTP soient hors de cause pour une requête traitée ; que la surcharge du modèle explique la série 1 (un `ReadTimeout` n'est pas un 503). La surcharge annoncée par Google est une **piste supplémentaire**, compatible avec les deux séries, non démontrée.
- **Le prompt n'est pas exactement celui d'AI Studio** : après la réindexation sans césures (commit 30a8506), la recherche pour F1 renvoie d'autres passages. Série 1 et AI Studio : S09 p. 3, S08 p. 1, S08 p. 4 (10 129 caractères, 19 césures). Série 2 : S09 p. 3, S09 p. 6, S08 p. 1 (10 409 caractères, 0 césure). Le passage qui contient « au moins 85 % » (S08-001, pages 1 à 4) est toujours envoyé. La comparaison avec le repère de 3,5 s d'AI Studio porte donc sur des prompts voisins, pas identiques, et l'appel n'a de toute façon pas été traité.
- **Arrêt** : au premier code non-200, comme la consigne 19 l'exige (« Si le palier 2 bis ÉCHOUE encore : STOP »). Aucune relance, même si Google suggère de réessayer. Palier 3 et essai de fumée non lancés. **1 appel HTTP utilisé sur 12** ; la série `consigne19` refuse désormais une seconde exécution.
