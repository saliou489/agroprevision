# Plan de démonstration sous quota (consigne 23)

> Rédigé le 04/11/2026 pour la soutenance (rendu le 10/11/2026 ; date de l'oral à confirmer par Saliou), complété le 04/11 au soir (consigne 24 : sections 7 et 8). Les seuls chiffres de quota sont ceux que Google a écrits dans ses messages d'erreur. Tout ce qui n'a pas été lu est noté « non lu ».

## 1. Budget d'appels du jour J

| Modèle | Limite par minute | Limite par jour | Source |
|---|---|---|---|
| `gemini-3.6-flash` (modèle principal, D-76) | 5 | **20** | erreurs 429 du 02/11/2026 (`docs/resultats/diagnostic_gemini_serie3.md`, appel 8 ; `docs/resultats/evaluation_reference_eval-v1.md`, Q19) |
| `gemini-3.5-flash-lite` (relais, D-85) | non lu | non lu | jamais appelé à ce jour : l'essai de la consigne 23 n'a pas pu avoir lieu (réseau des conteneurs coupé, 04/11/2026) |
| `gemini-3.8-flash` | non lu | non lu | jamais de réponse utile (D-76) |

Le limiteur local (D-77) laisse passer au plus 4 appels par minute et par modèle, quel que soit le quota du jour.

## 2. Coût d'une question

| Question | Appels HTTP | Source |
|---|---|---|
| Documentaire (chaîne RAG) | **1** | séries 3 et 4, `eval-v1` (une réponse = un appel) |
| Documentaire refusée par le seuil | 0 | F5 (série 4) |
| De parcelle (agent) | **au moins 2** (outil, puis réponse) | F3, F4 ; `eval-v1` Q19 : 3 appels |
| Tirée du cache (D-84) | 0 | `tests/test_cache.py` |
| En mode de secours | 0 (après l'échec des appels qui l'ont déclenché) | D-75 |

Exemple : 6 questions documentaires et 3 questions de parcelle coûtent au moins 6 + 3 × 2 = **12 appels**, sur les 20 du jour.

## 3. Ce qu'on précharge dans le cache la veille

- Liste à remplir par Saliou : `docs/demo/questions_demo.csv` (en-tête seulement : `id,question,culture`).
- **Seules les questions documentaires** entrent dans le cache (D-84). Les questions de parcelle n'y entrent jamais.
- Coût du préchargement : 1 appel par question documentaire, pris sur le quota de la **veille**. L'heure exacte du renouvellement n'est pas lue : le 02/11, Google a demandé d'attendre 19 h 26 min après l'erreur de 12:33Z, ce qui mène vers 08:00Z.
- La clé du cache change si l'index, le modèle ou le prompt changent : **rien ne doit être modifié entre le préchargement et la démonstration.** Sinon, le cache ne répond pas et chaque question repart vers Gemini.

## 4. Consignes du jour J

1. **Aucun test réel le jour J avant la démonstration** : chaque appel est pris sur les 20 du jour.
2. Poser d'abord les questions préchargées (mode « réponse mémorisée », 0 appel).
3. Les questions de parcelle : 2 au plus par minute (limiteur), et les compter (au moins 2 appels chacune).
4. Une question hors liste posée par le jury coûte 1 appel (documentaire) ou au moins 2 (parcelle).

## 5. Si le quota est épuisé

- Avec `AGRO_GEMINI_MODELES_RELAIS` rempli : l'assistant passe au modèle de relais, sans attendre (D-86). **Le jury doit être prévenu** : les réponses d'un modèle de relais n'ont pas été évaluées sur les 20 questions (D-85).
- Sinon, ou quand le relais est épuisé : **mode de secours** avec le bandeau « Mode de secours : le service de génération est momentanément indisponible. » ; passages et citations pour une question documentaire, gabarit local pour une parcelle avec un identifiant et une date (D-75).
- Phrase pour le jury : « Le palier gratuit de Google autorise 20 requêtes par jour ; il est épuisé. L'assistant bascule, comme prévu, vers le mode de secours : il ne génère plus de texte, mais il montre les passages des documents et calcule la prévision localement. »

## 6. Ce que le cache et le relais changent, et ce qu'ils ne changent pas

| | Change | Ne change pas |
|---|---|---|
| Cache (D-84) | 0 appel pour une question déjà posée à l'identique ; réponse marquée « mémorisée » | le texte de la réponse ; le coût d'une question nouvelle ou reformulée ; les questions de parcelle |
| Relais (D-85, D-86) | une réponse générée malgré un quota épuisé sur le modèle principal | l'évaluation : les 20 questions n'ont été mesurées que sur `gemini-3.6-flash` |
| Mode de secours (D-75) | une réponse sans aucun appel | aucune reformulation, aucun commentaire du LLM |


## 7. Réseau de Docker : contrôle la veille et le jour J (consigne 24)

Le 04/11, le poste avait rebasculé sur une autre connexion pendant les appels : les conteneurs ont perdu l'accès à Google alors que l'hôte le gardait (rapport 23, D-87).

- **Choix de la connexion** : une seule connexion, choisie la veille ; les autres réseaux connus sont oubliés sur le poste pour éviter une bascule automatique. Pas de changement de réseau entre la répétition et la démonstration.
- **La veille** (répétition complète) : `docker compose --profile api --profile interface up -d`, puis le test TCP, sans aucun appel à Gemini :
  `docker compose --profile fumee run --rm --no-deps fumee python -c "import socket; socket.create_connection(('generativelanguage.googleapis.com', 443), 10).close(); print('TCP ok')"`
  Puis préchargement du cache (section 3).
- **Le jour J, 30 minutes avant** : même test TCP, deux fois à quelques minutes d'écart. S'il échoue : redémarrer Docker Desktop (les conteneurs d'autres projets s'arrêtent aussi), refaire le test ; s'il échoue encore, démonstration en mode de secours forcé (interrupteur de la page Assistant), annoncée comme telle.

## 8. Parcours de démonstration (ordre des écrans, environ 10 minutes)

| Ordre | Écran | Compte | Ce qu'on montre | Appels Gemini |
|---|---|---|---|---|
| 1 | Accueil | technicien | connexion ; « tous les chiffres viennent de l'API » | 0 |
| 2 | Parcelles | technicien | COOP-KAO-02, 2024 : rendement prévu, intervalle probable, une parcelle « trop tôt » à une date précoce | 0 |
| 3 | Courbe NDVI | technicien | une parcelle contre la moyenne de sa culture, arrêtée à la date | 0 |
| 4 | Performance | technicien | S, D, R, ST et leur source ; 2025 jamais affichée | 0 |
| 5 | Assistant | technicien | une question documentaire préchargée (« Réponse mémorisée ») | 0 |
| 6 | Assistant | technicien | une question documentaire nouvelle, avec ses sources | 1 |
| 7 | Assistant | producteur | prévision de sa parcelle (gabarit et intervalle), puis la parcelle d'autrui refusée | 4 au moins |
| 8 | Assistant | producteur | « Forcer le mode de secours » : bandeau, rien n'est envoyé | 0 |
| 9 | Assistant | — | compteur d'appels de la session | 0 |

**Coût d'une démonstration de 10 minutes** : environ 5 à 7 appels (étapes 6 et 7), plus 1 par question préparée lors du préchargement de la veille ; chaque question du jury ajoute 1 appel (documentaire) ou 2 à 4 (parcelle, agent). Les pages de données ne coûtent aucun appel. Avec 20 requêtes par jour, garder au moins 10 appels de marge pour les questions du jury.
