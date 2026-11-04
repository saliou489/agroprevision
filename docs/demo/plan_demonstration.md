# Plan de démonstration sous quota (consigne 23)

> Rédigé le 04/11/2026 pour la soutenance du 09/11/2026. Les seuls chiffres de quota sont ceux que Google a écrits dans ses messages d'erreur. Tout ce qui n'a pas été lu est noté « non lu ».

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
