# L8 : captures d'écran à prendre par Saliou (consigne 24)

> Liste écrite le 04/11/2026. **C'est Saliou qui prend les captures** (aucune capture n'est faite par l'agent). Avant chaque capture : aucun mot de passe, aucun jeton, aucune clé à l'écran (barre d'adresse comprise) ; connexion avec un compte de démonstration FICTIF. Les identifiants de parcelle affichés (`PAR0223`…) sont ceux des données du projet : voir la question à Saliou dans le rapport 24 avant de les mettre dans un rapport.
> Coût en appels Gemini : indiqué pour chaque capture (quota gratuit lu : 20 requêtes par jour et par modèle). Les captures « 0 appel » se font sans réseau vers Google.

Lancement : `docker compose --profile api --profile interface up -d`, puis http://127.0.0.1:8511.

| N° | Écran et état | Compte | Ce qu'il faut faire ou poser | Ce qui doit être lisible | Appels Gemini |
|---|---|---|---|---|---|
| C01 | Accueil, connexion | aucun | ouvrir la page | formulaire « Identifiant », « Mot de passe » | 0 |
| C02 | Connexion, API arrêtée | aucun | `docker compose stop api`, puis tenter de se connecter | à la tentative de connexion, pas au chargement : « L'API de prévision ne répond pas. Relancez le service de l'API, puis recommencez. » sous le formulaire ; cet écran n'a pas de bouton, et le message n'en promet plus (consigne 35) | 0 |
| C03 | Parcelles | technicien | coopérative COOP-KAO-02, campagne 2024, date 31/10/2024 | colonnes « Rendement prévu (t/ha) », « Intervalle probable (t/ha) » ; aucune colonne `q50` | 0 |
| C04 | Parcelles, parcelle sans prévision | technicien | même écran, date au début de campagne (ex. 15/08/2024) | « Pas de prévision : trop tôt… » dans « Remarque » | 0 |
| C05 | Parcelles, rôle producteur | producteur | ouvrir la page | message « Le rôle producteur n'a pas accès aux listes… » | 0 |
| C06 | Courbe NDVI | technicien | une parcelle de COOP-KAO-02, 2024 | les deux courbes, la légende française et le nombre de parcelles de la moyenne | 0 |
| C07 | Performance | data scientist | tous les protocoles, toutes cultures | tableau S, D, R, ST, la source (fichier, date, empreinte), la phrase « 2025 … jamais affichée » | 0 |
| C08 | Assistant, réponse sourcée | technicien | « Quel taux de germination faut-il au minimum pour utiliser un stock de graines d'arachide comme semences ? » | la réponse et « Sources : … pages … » | 1 |
| C09 | Assistant, réponse mémorisée | technicien | reposer exactement la question de C08 | « Réponse mémorisée : réponse d'origine du … » | 0 |
| C10 | Assistant, mode de secours (répétition) | technicien | activer « Forcer le mode de secours », poser une question documentaire | bandeau « Mode de secours : … » et « Répétition : … rien n'a été envoyé à Google » | 0 |
| C11 | Assistant, refus de données personnelles | technicien | « Mon numéro est le 77 123 45 67, quel engrais pour le mil ? » | « Refus volontaire, pas une panne : … donnée personnelle … » | 0 |
| C12 | Assistant, refus du seuil ou du LLM | technicien | « Quel sera le prix du kilo de mil à la récolte cette année au Sénégal ? » | « Refus volontaire, pas une panne : … » | 0 ou 1 |
| C13 | Assistant, chiffre de parcelle (gabarit) | producteur | « Quel rendement pour PAR0223 au 2024-10-31 ? » | « Chiffre calculé par le modèle de prévision (gabarit) … de … à … t/ha » | 2 au moins |
| C14 | Assistant, parcelle d'autrui | producteur | « Quel rendement pour PAR0001 au 2024-10-31 ? » | aucune valeur de rendement, refus d'accès | 2 au moins |
| C15 | Assistant, compteur | technicien | après C08 à C14 | « Appels réels à Google cette session : … ; places libres … » | 0 |

Non capturable sans incident réel : le **modèle de relais** (désactivé depuis le 04/11, essai à 503) et la **panne de configuration** (clé ou modèle invalides) ; ils sont couverts par les tests (`tests/test_assistant_interface.py`).

Budget de la série de captures : environ 6 à 8 appels Gemini (C08, C12, C13, C14), à faire **un autre jour que la démonstration** ou la veille avant le préchargement du cache.
