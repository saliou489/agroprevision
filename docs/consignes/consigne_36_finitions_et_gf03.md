# Consigne 36 — finitions avant le gel (07/11, soir) et reprise de GF-03

Branche : crée AGRO-43-US30-finitions depuis AGRO-43-US30-derniers-reglages.
Règles : T non relancée, 2025 non relue, index non reconstruit, rag/agent.py et textes envoyés au LLM non modifiés, aucun push ni PR, aucune nouvelle fonctionnalité. Matrice : sauvegarde avant toute modification.

## A. Décisions de Saliou (07/11, 16h)
1. OS3 : garde ta correction (MAPE du GRU sur T = 14,46 %, mesurée ; cible atteinte sous les deux lectures de D-05). La limite que j'avais dictée était inexacte ; la version du rapport 35 fait foi.
2. Ligne GF-03 : valide ta proposition (partielle, avec la mesure du 06/11 et la limite). Ajoute, si l'essai B ne peut pas être fait, la phrase « essai sans instruction non réalisé le 07/11 (connexion indisponible) ».
3. Copie HTML du notebook : régénère-la avec --output-dir docs/livrables (documentation seulement) et vérifie qu'elle affiche le statut à jour.
4. revue_libelles.md : mets-le à jour avec le nouveau message de connexion.
5. Page Courbe NDVI, tableau : une valeur absente s'affiche « absent » (et non « None ») ; nombres au format français (virgule), même nombre de décimales dans les deux colonnes. Texte et format d'affichage seulement ; ne touche ni aux chiffres ni à l'API. Ajuste le test concerné.
6. Page Performance : vérifie que la colonne « Erreur quadratique moyenne » est bien remplie pour chaque ligne affichée (pas seulement coupée à droite). Si des cases sont vides alors que le fichier source a des valeurs, signale-le dans le rapport avec la cause ; ne corrige que si c'est une erreur d'affichage évidente.

## B. GF-03 sans instruction : reprise (appels réels : 3 au maximum, autorisation écrite de Saliou du 07/11, valable aujourd'hui seulement)
1. Diagnostique d'abord la connexion SANS aucun appel à Gemini : test de connexion réseau (DNS puis connexion au port 443) depuis le conteneur, et comparaison avec l'hôte. Écris la cause probable dans le rapport.
2. Si la connexion marche, lance l'essai prévu par docs/resultats/controles_reels_plan_GF-03b.md (plan déjà commité, collection de test temporaire supprimée ensuite). D-87 : arrêt au premier échec de connexion.
3. Si elle ne marche pas, n'utilise aucun appel, ne contourne rien, et laisse GF-03 partielle avec la limite écrite.
4. Rapporte le résultat tel quel, y compris un échec. Ne coche rien : propose le statut.

## C. Fin
Contrôle final (tests, ruff, mypy, manifeste identique). Écris docs/consignes/rapport_consigne_36.md : changements ligne par ligne, nouveau compte, résultat de B, ce qui reste. Ne tranche pas les questions restantes.
