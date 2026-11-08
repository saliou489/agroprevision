# Consigne 34 — validations de T, réponses aux questions ouvertes, petites corrections

Auteur : session conseil, 07/11/2026 (nuit). Branche : crée AGRO-43-US30-validations-et-corrections depuis AGRO-39-US26-design-sobre.
Règles : aucun appel réel au LLM ; T non relancée ; 2025 non relue ; index RAG non reconstruit ; rag/agent.py et tout texte envoyé au LLM non modifiés ; aucun push ni PR. Si un test de protection de T bloque une modification, arrête-toi sur ce point, ne contourne pas, et note-le dans le rapport.
Sauvegarde docs/matrice_conformite.csv avant de la modifier ($HOME/sauvegardes). Format : ';', UTF-8 BOM, LF.

## A. Les 7 propositions de T (docs/resultats/matrice_T_propositions.md) — décisions de Saliou
- conforme : EF-13, MOD-01, VAL-01, MET-05, DEC-D03.
- conforme avec limite écrite dans le commentaire : INC-01 (Niébé 0,85 et Sorgho 0,75 hors cible, 40 lignes chacun ; ST sous-couvert 0,734).
- EF-11 : PARTIELLE (et non « conforme avec réserve »). Commentaire : « Ridge et LightGBM non évalués sur T ; les 4 familles ne sont comparées que sur S, D et ST ».
- Dans chaque commentaire, cite la valeur mesurée et la source (T_resultats.md). Ne modifie aucune autre ligne T-dépendante (MET-06, biais, H3, découpage département restent « non mesuré sur T »).
- Lignes qui disent encore « T scellé » ou « non mesuré » alors que T a été évaluée (dont OS3, OS4) : ne les coche pas ; mets à jour seulement le texte factuel (« T évaluée une fois le 06/11/2026 ») et liste-les dans le rapport avec ce qui manque.

## B. Autres décisions
- RAG-01 : reste partielle.
- L3, STK-08, STK-09, ENV-02 : conformes (preuve complète selon l'audit).
- Colonne validation_po : ne pas modifier.
- AGT-01 : conforme (5 sur 5). EVA-04 : relis son critère exact ; conforme seulement s'il est identique à celui d'AGT-01, sinon partielle avec la limite « un seul profil testé (une parcelle, une date, un compte autorisé) ».
- Gain GRU sur ST : reste dans son fichier à part ; ne touche pas US16_gain_reference.csv ; cite les deux fichiers dans docs/livrables/rapport_materiaux.md.
- SCR-12 : écrire « commits presque quotidiens (13 jours sur 14) » là où le dossier Scrum le dit.

## C. Petites corrections
1. docs/resultats/US16_comparaison.csv, ligne GRU × T : remplace « scellé » par les valeurs de T_resultats.md (seulement si aucun test de protection ne l'interdit ; sinon signale-le).
2. docs/livrables/L8_captures_a_faire.md, capture C02 : le message « API arrêtée » apparaît à la tentative de connexion, pas au chargement.
3. docs/limites_et_perspectives.md : ajoute (a) GF-03 atteint à la lettre mais un piège avec une simple fausse donnée agronomique passerait ; un essai de plus est prévu ; (b) Q15 avec la v1 : la date n'est plus demandée, variation du LLM et non effet de l'index ; (c) AGT-01 ne mesure qu'un profil, parcelle hors périmètre et date manquante testées seulement avec un faux LLM ; (d) rag/agent.py:47 dit encore « scellée » (texte envoyé au LLM, non modifié après les mesures) ; (e) en démonstration, recharger la page déconnecte ; (f) quota Gemini 20 appels par jour.
4. Aucun autre changement.

## D. Fin
Contrôle final (tests, ruff, mypy, manifeste identique). Écris docs/rapport_consigne_34.md : ce qui a changé ligne par ligne dans la matrice, nouveau compte de P1 conformes, ce qui reste bloqué. Termine par les questions qui restent pour Saliou. Ne les tranche pas.
