# Conception du RAG (US23 et US24) — choix validés, à confirmer par mesure

> Décision D-51 du 27/10/2026 : propositions de la session de vérification, validées par Saliou (consigne 11, étape B). **Aucun chiffre de ce document n'est établi.** Les tailles, seuils et nombres de passages sont des **points de départ, à valider par mesure** sur les 20 questions de référence (`questions_reference.csv`, encore vide). Rien n'est implémenté à cette date.

## 1. Plongements (RAG-02)

- **Choix** : modèle d'embedding **local** `multilingual-e5-small`, exécuté sur le poste. Ni le corpus ni les questions ne sont envoyés à un service d'embedding.
- **Raison** : le corpus et les questions sont en français ; un modèle multilingue est cité en exemple par le CdC (RAG-02). Un modèle local évite d'envoyer les questions à un tiers pour l'indexation et la recherche (ENF-08).
- **Limite** : avec Gemini en principal (D-02), la question et les passages retrouvés partent quand même vers l'API au moment de la génération. Le choix local règle donc ENF-08 **pour l'indexation et la recherche seulement** ; pour la génération, ENF-08 repose sur les identifiants pseudonymes et sur des passages publics.
- **À valider par mesure** : temps d'indexation du corpus, temps d'encodage d'une question, mémoire, qualité de la recherche (bon document dans les premiers passages) sur les 20 questions.

## 2. Découpage (RAG-01)

- **Choix** : passages d'**environ 300 à 500 mots**, avec un **petit recouvrement** entre passages consécutifs, découpés **par section** du document quand sa structure le permet.
- **Métadonnées** de chaque passage : `id` du registre, titre, éditeur, culture, date, page, URL (RAG-01, COR-02).
- **À valider par mesure** : taille et recouvrement exacts, réglés sur les 20 questions de référence.

## 3. Citations (RAG-06)

- **Format** : titre du document, page, URL.
- **Nombre** : **3 passages au plus** cités par réponse.
- Chaque affirmation factuelle de la réponse renvoie à l'un des passages cités. Un chiffre de rendement vient toujours de l'outil de prévision, jamais d'un passage (LLM-00).

## 4. Refus (EVA-03)

Le refus repose sur **deux mécanismes cumulés** :
1. **Seuil de similarité** : si aucun passage ne dépasse le seuil, l'assistant refuse sans appeler le LLM. Le seuil est **réglé sur les 20 questions de référence** (dont 5 hors corpus), **jamais sur les 5 questions de la recette**. Celles-ci restent une évaluation à l'aveugle, sur le même principe que 2025 pour les modèles.
2. **Consigne au LLM** : « réponds uniquement avec les passages fournis ; sinon, dis que tu ne sais pas ».
- **À valider par mesure** : la valeur du seuil, le taux de refus correct (cible du CdC : au moins 4 refus sur 5) et le taux de faux refus sur les questions du corpus.

## 5. Mode hors ligne (ENF-04, D-02)

- **Choix** : mode **minimal**, avec le petit modèle local (environ 3 B paramètres, quantifié), **désactivé par défaut**. Il sert de repli en cas de panne de l'API et à démontrer ENF-04.
- La recherche (embedding local et base vectorielle) fonctionne sans réseau dans les deux modes.
- **À valider par mesure** : mémoire maximale, latence (médiane, premier jeton, temps total) et qualité sur les 20 questions. Les mesures du 24/10 (qwen2.5 3B ≈ 52 s) montrent que la latence est le point critique.

## Ce qui n'est pas décidé ici

- La base vectorielle (Chroma ou Qdrant, RAG-02).
- L'orchestration de l'agent (AGT-04).
- Gemini : quotas, prix, conditions d'utilisation et traitement des données sont **à vérifier avant l'intégration** (D-02). Rien n'est noté de mémoire.
