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

## Orchestration de l'agent : boucle écrite à la main (AGT-04, consigne 15, 30/10/2026)

1. **Moins de dépendances** : aucune bibliothèque d'agent à figer, à installer chez l'enseignant ni à expliquer ligne par ligne (REC-05). La boucle tient en une centaine de lignes (`src/agroprevision/rag/agent.py`).
2. **Comportement testable** : chaque tour est déterministe avec un faux LLM. Les rejets (outil inconnu, arguments invalides, identifiant non aliasé), le nombre maximal de tours (4), la liste fermée D-67 et la validation des chiffres D-68 sont testés un par un.
3. **Deux outils seulement**, sans planification complexe : le protocole « un objet JSON par tour » suffit.
4. **Ce que LangGraph apporterait** : un graphe d'états explicite, des reprises et des points de contrôle, du parallélisme d'outils, une trace visuelle, et l'usage natif des appels de fonction des API (*function calling*).
5. **Pourquoi on s'en passe** : avec deux outils et un gel du code le 06/11, ces apports ne compensent pas une dépendance de plus et une couche d'abstraction à défendre. Si l'agent grandit (bonus US42 et suivants), la boucle pourra être portée sur LangGraph sans changer les outils ni les garde-fous.

## Client Gemini : format de la requête (consigne 16, 31/10/2026)

- **Format retenu** : celui relevé par la session « vérification » sur la page officielle « Gemini Generate Content API (Legacy) », consultée le 31/10/2026 :
  - `POST https://generativelanguage.googleapis.com/v1beta/models/<modèle>:generateContent` ;
  - clé dans l'en-tête `x-goog-api-key` ;
  - corps avec **`system_instruction`** (tiret bas, comme dans l'exemple de la documentation) et `contents[].parts[].text`.
- **Non vérifié** : la forme `systemInstruction`, utilisée jusqu'à la consigne 15.
- **Points ouverts** : la page porte l'étiquette « Legacy » et cite une « Interactions API » sans dire qu'elle la remplace. On garde `generateContent`, **à confirmer au premier appel réel**.
- **Lecture des réponses** : un vrai modèle peut entourer son JSON de phrases ou d'une balise de code. L'agent extrait le **premier objet JSON complet** (`agent._lire`) :
  - un objet `outil` est un appel d'outil, validé ou rejeté sans exécution ;
  - un objet `reponse` est la réponse finale ;
  - sinon, tout le texte est la réponse finale.

## Repli de l'agent sans LLM (D-75, consigne 20, 01/11/2026)

Quand Gemini reste indisponible après sa relance, une question qui désigne une seule parcelle (`PARxxxx`) et une seule date (AAAA-MM-JJ) reçoit le gabarit local seul, précédé du bandeau « Mode de secours ». C'est sûr pour trois raisons :
1. **Aucun envoi externe** : le repli n'appelle que l'API locale de prévision, rien ne part vers Google.
2. **Droits conservés** : l'API est appelée avec le jeton de l'utilisateur, comme par l'outil `prevoir_rendement` ; un producteur reçoit toujours « accès refusé » pour la parcelle d'un autre.
3. **Aucun chiffre rédigé** : le chiffre affiché est celui du gabarit (D-68, D-70). Avec zéro ou plusieurs identifiants, ou sans date unique, un message français dit qu'il faut le service de génération (`src/agroprevision/rag/agent.py`, `_secours`).
