# Exigences d'évaluation de l'assistant : propositions de verdict (consigne 25)

> Généré par `scripts/propositions_matrice_eval.py` à partir de `artefacts/evaluation_reference/eval-v1/resultats.json` et des fiches de relecture de Saliou. **Propositions seulement** : Saliou décide. La matrice n'est mise à jour que pour une ligne dont le seuil est atteint sans interprétation (EF-33).

| Exigence | Mesure | Seuil du critère | Verdict proposé | Ce qui manque |
|---|---|---|---|---|
| EVA-01 / EF-30 (fidélité) | « exacte : oui » de Saliou : 13 sur 20 (65 %) ; partielle 2, non 5 | ≥ 85 % | **non conforme** si « exacte » vaut fidélité ; sinon non mesuré | la correspondance « exacte » = « fidèle aux sources » n'est pas écrite (question à Saliou) ; une seule série, recherche v1 |
| EVA-02 (hallucination) | non mesurée : les fiches jugent l'exactitude, pas chaque affirmation | < 10 % des affirmations | **à réaliser** | annotation affirmation par affirmation (non faite) |
| EVA-03 / EF-31 (refus correct) | questions « à refuser » : 4 sur 5 (Q10, Q11, Q12, Q15 jugées exactes) | ≥ 4 sur 5 | **seuil atteint si ces 5 questions sont les « 5 hors corpus »** ; Saliou tranche | seules Q10, Q11, Q12 sont typées « hors corpus » ; Q15 et Q19 sont des questions d'agent « à refuser » : la correspondance n'est pas écrite |
| EF-31 (citation) | réponses non refusées de la chaîne avec au moins une citation : 11 sur 11 | 100 % des réponses non refusées | atteint pour la chaîne ; agent à trancher | Q15 (agent) répond sans citation ; Q19 citait des sources sans rapport (corrigé en consigne 25, non remesuré sur les 20 questions) |
| EVA-04 / EF-32 (appels d'outils) | aucune question de parcelle avec identifiant dans les 20 (F3 et F4 sont dans questions_fumee.csv) ; aucun appel indu à prevoir_rendement : 0 sur 2 (Q15, Q19) | ≥ 4 sur 5 questions de parcelle | **à réaliser** | 5 questions de parcelle à écrire et à poser |
| EVA-05 (RAG contre sans RAG) | non mesurée | gain chiffré | **à réaliser** | série sans contexte, même LLM |
| EF-33 (français) | détection automatique : 20 sur 20 ; ton adapté (Saliou) : 20 sur 20 | 100 % des réponses du jeu de référence | **conforme** (seuil atteint sans interprétation) | une seule série ; détecteur simple (mots fréquents) |
| ENF-02 (temps de réponse) | médiane du temps total 4.505 s ; sans l'attente du quota 3.968 s (20 questions, une série) | médiane < 8 s, 25 questions, premier jeton et total, à froid et à chaud | **partiellement conforme** ; aucune conclusion sur le temps vu par un producteur | 5 questions de parcelle, premier jeton (pas d'envoi progressif), froid et chaud, palier gratuit |
| ENF-08 (données nominatives) | identifiant réel dans un prompt envoyé : 0 sur 20 | aucun champ nominatif dans les prompts journalisés ; liste des champs documentée | inchangé (**partiellement conforme**) | noms propres non détectables automatiquement |
| LLM-01 (un seul LLM) | Gemini par API (D-02, D-79), sans confirmation écrite de l'enseignant | choisi par la règle préenregistrée parmi les candidats atteignant EVA-01 à EVA-04 | **non conforme à la règle** : EVA-01 non atteint, EVA-04 non mesuré | décision de Saliou (D-79) à rappeler |
| LLM-02 (fiche LLM) | fiche non écrite ; valeurs disponibles : modèle gemini-3.6-flash, médiane 4.5 s, exactitude 13/20 | 6 rubriques mesurées | **à réaliser** | coût pour 1 000 questions (palier payant non lu), version, hébergement |

## Base retenue : eval-v1 (système v1, mesuré et relu)

Décision de Saliou du 05/11/2026 (option A, consigne 27) : la démonstration et le rapport reposent sur la recherche v1 ; D-91 (v2) est rejetée. Toutes les mesures ci-dessus portent sur eval-v1.

## Signalé à part, NON compté comme preuve du système v1

Les corrections de l'agent (consigne 25 : format d'identifiant, sources citées, droits) n'ont été contrôlées que dans des séries faites avec la recherche v2 : `eval-v1b-correction` (Q15, Q19) et `eval-v2` (relue par Saliou : Q15 et Q19 « exacte : oui »). L'agent de la démonstration utilise la v1 : ces deux réponses ne sont pas des mesures du système retenu, et elles ne changent aucune ligne ci-dessus (EVA-03 garde Q19 « partielle » de eval-v1).
