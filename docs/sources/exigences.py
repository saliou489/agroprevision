"""Source unique de docs/matrice_conformite.csv et docs/audit_exigences.md.

Usage : python docs/sources/exigences.py docs
"""
import csv
import sys
from collections import Counter
from pathlib import Path

OUT = Path(sys.argv[1])

# Colonnes : id, famille, intitule, section, priorite, origine_prio, story, dependances,
#            comportement, critere, test, preuve, statut, commentaire
# Statut : à réaliser | en cours | conforme | partiellement conforme | non conforme | bloqué
R = []


def req(id, famille, intitule, section, priorite, origine, story, dep, comportement, critere, test, preuve,
        statut="à réaliser", commentaire=""):
    R.append(dict(id=id, famille=famille, intitule=intitule, section=section, priorite=priorite,
                  origine_priorite=origine, story_jira=story, dependances=dep, comportement_attendu=comportement,
                  critere_acceptation=critere, test_verification=test, preuve_attendue=preuve, statut=statut,
                  validation_po="non", commentaire=commentaire))


CDC = "CdC AO-ASA-2026-02"
# ---------------------------------------------------------------- M1
F = "M1 Ingestion et qualité"
req("EF-01", F, "Importer les deux fichiers CSV fournis et contrôler leur schéma (colonnes, types, domaines)",
    f"{CDC} §5.1", "P1", "explicite", "US03, US08", "Fichiers bruts ; dictionnaire de données (ABSENT)",
    "Chargement des 2 CSV ; rejet explicite si colonne manquante, type invalide ou valeur hors domaine non traitée",
    "Schéma brut : 24 colonnes / 7 colonnes vérifiées ; types numériques coercibles ; rapport des valeurs hors domaine par colonne",
    "pytest : test du schéma brut (colonne manquante -> erreur ; type invalide -> erreur) ; validation Pandera sur les vrais fichiers",
    "src/agroprevision/schemas.py ; tests/test_schemas.py ; rapport de profilage",
    "partiellement conforme",
    "Existant : schéma brut ne contrôle que présence et type (pas les domaines) ; schemas.py couvert à 0 % ; nom de fichier NDVI codé en dur (_1) ; dictionnaire de données absent (D-07)")
req("EF-02", F, "Détecter et corriger les anomalies : unités, formats, libellés, valeurs hors domaine, doublons",
    f"{CDC} §5.1, §6.3", "P1", "explicite", "US04, US05", "EF-01",
    "Chaque famille d'anomalie du §6.3 détectée par une règle nommée, corrigée si certaine, sinon mise à manquant et tracée",
    "0 libellé hors référentiel ; 0 valeur hors domaine résiduelle ; 1 500 observations après doublons ; région cohérente avec le département pour 100 % des lignes",
    "Un test unitaire par règle ; test d'intégration sur les fichiers réels (comptes attendus par règle)",
    "src/agroprevision/cleaning.py ; tests/test_cleaning.py ; rapport L2",
    "partiellement conforme",
    "Vérifié : 10 lignes gardent une région incohérente avec leur département ; 10 NDVI = -0,5 non traités ; 1 rendement = 0 non signalé (voir audit_donnees.md §5)")
req("EF-03", F, "Récupérer les attributs constants d'une parcelle (sol, pH, matière organique) depuis ses autres campagnes",
    f"{CDC} §5.1", "P1", "explicite", "US06", "EF-02 (pH invalide d'abord mis à manquant)",
    "Valeur manquante ou invalide remplacée par la valeur de la même parcelle dans une autre campagne ; conflit détecté et signalé",
    "0 manquant résiduel sur type_sol, pH_sol, matiere_organique_pct quand une autre campagne a la valeur ; 0 parcelle avec 2 valeurs différentes",
    "test_r11 (existant) + test de conflit à ajouter ; contrôle d'unicité par parcelle sur la sortie",
    "cleaning.py règle R11 ; tests/test_cleaning.py",
    "partiellement conforme",
    "Vérifié sur la sortie : 0 manquant et 0 conflit restants. Manque : test de détection de conflit et validation PO")
req("EF-04", F, "Combler les valeurs NDVI masquées par les nuages (interpolation temporelle, lissage Savitzky-Golay ou équivalent)",
    f"{CDC} §5.1", "P1", "explicite", "US07", "EF-02 (NDVI invalides)",
    "Séries complètes sur 12 décades ; reconstruction causale (sans futur) pour la version décades 1 à 7",
    "Valeurs hors [-1;1] invalidées ; 1 500 séries x 12 décades sans trou ; 2 méthodes comparées (erreur de reconstruction sur trous simulés) et choix justifié",
    "Tests : trous comblés, bornes respectées, absence de fuite à date partielle (existant) ; test de comparaison des méthodes à ajouter",
    "cleaning.py N01-N03 ; notebook/rapport L2 section NDVI",
    "partiellement conforme",
    "Manque : comparaison de 2 méthodes (critère US07) ; traitement des 10 NDVI = -0,5 ; EVI non comblé (non exigé)")
req("EF-05", F, "Produire un rapport de qualité automatique : règle appliquée, lignes touchées, avant / après",
    f"{CDC} §5.1, §12.1 L2", "P1", "explicite", "US08", "EF-01 à EF-04",
    "Une commande génère le rapport HTML (L2) : règle, colonne, nb de lignes, exemples et statistiques avant/après",
    "Rapport HTML généré par une seule commande ; chaque règle listée avec son compte ; totaux cohérents avec les tests",
    "Test : le rapport contient une ligne par règle et les comptes attendus sur les fichiers réels",
    "data/clean/rapport_qualite.html (L2) ; scripts/run_cleaning.py",
    "partiellement conforme",
    "Existant : rapport CSV + Markdown avec 1 exemple avant/après ; format HTML ou PDF exigé par L2 et US08 absent")
req("EF-06", F, "Extraire le NDVI depuis de vraies images Sentinel-2 pour un échantillon de parcelles (GEE ou Copernicus)",
    f"{CDC} §5.1, §3.4", "P3", "explicite", "US48 (bonus)", "Toutes les P1",
    "Extraction NDVI réelle pour 20 parcelles", "Échantillon de 20 parcelles traité (US48)", "Script reproductible + comparaison avec les séries fournies",
    "scripts/sentinel2_ndvi.py (bonus)", "à réaliser", "Bonus : uniquement après les P1 ; coordonnées fictives donc NDVI réel non comparable aux séries fictives")
# ---------------------------------------------------------------- M2
F = "M2 Modélisation et prévision"
req("EF-10", F, "Construire des variables issues des séries : pic de NDVI, date du pic, aire sous la courbe, pente de croissance",
    f"{CDC} §5.2", "P1", "explicite", "US10", "EF-04",
    "4 variables par (parcelle, année), calculées sur la série complète ET sur les décades 1 à 7 seules",
    "4 variables calculées pour 100 % des séries ; corrélation avec le rendement documentée (US10)",
    "Tests unitaires sur séries synthétiques à valeur connue (pic, AUC trapèzes, pente) ; test de causalité à date partielle",
    "src/agroprevision/features.py ; tests/test_features.py ; L3", "à réaliser",
    "À d7, le pic est souvent tronqué : 1 127 séries/1 500 ont leur maximum brut en décade 7 (audit_donnees §4)")
req("EF-11", F, "Entraîner au moins trois familles de modèles (section 7) et une référence naïve",
    f"{CDC} §5.2, §7.1", "P1", "explicite", "US13, US14, US15", "EF-10, EF-12, VAL-01..05",
    "Référence naïve + Ridge/Lasso + LightGBM/XGBoost quantile + LSTM/GRU, évalués sur le même protocole",
    "4 modèles entraînés et évalués sur les mêmes partitions ; runs dans MLflow",
    "Test d'intégration : chaque modèle produit des prévisions sur les partitions ; tableau comparatif généré",
    "src/agroprevision/models/ ; MLflow ; L3 ; L4", "à réaliser")
req("EF-12", F, "Prévoir à date partielle : avec les seules décades 1 à 7 (6 à 8 semaines avant récolte)",
    f"{CDC} §5.2, §7.2.4", "P1", "explicite", "US11", "EF-04, EF-10, D-01",
    "Jeu de modélisation d1-7 sans aucune information postérieure à la décade 7",
    "Jeu complet et jeu d1-7 ; aucune variable connue après la date de prévision (US11)",
    "Test de fuite : modifier les décades 8-12 et les variables postérieures ne change pas les variables d1-7",
    "src/agroprevision/dataset.py ; tests/test_fuite.py", "bloqué",
    "BLOQUÉ par D-01 : pluie_cumul_mm, nb_jours_pluie, pause_pluvio_max_j, temp_max_moy_c sont des agrégats de saison (connus seulement après la décade 7)")
req("EF-13", F, "Fournir pour chaque prévision la médiane et un intervalle à 80 %",
    f"{CDC} §5.2, §7.4", "P1", "explicite", "US14, US17", "EF-11, INC-01",
    "Quantiles 10/50/90 puis intervalle calibré par prédiction conforme ; q10 <= médiane <= q90 ; bornes >= 0",
    "Chaque prévision expose médiane, borne basse, borne haute ; couverture mesurée sur 2025 (cible 76-84 %, voir MET-05)",
    "Tests : ordre des quantiles, non-négativité, présence des 3 valeurs dans la réponse API",
    "src/agroprevision/uncertainty.py ; réponse API", "à réaliser")
req("EF-14", F, "Expliquer chaque prévision (SHAP) : les trois facteurs qui pèsent le plus",
    f"{CDC} §5.2, §7.4", "P1", "explicite", "US18", "EF-11 (modèle d'arbres)",
    "Valeurs SHAP du modèle d'arbres ; 3 facteurs principaux (nom lisible, sens, contribution) par prévision",
    "Importance globale + 3 facteurs par prévision servis par l'API (US18)",
    "Test : 3 facteurs renvoyés, triés par |SHAP| décroissant ; somme SHAP + base = prédiction (tolérance)",
    "src/agroprevision/explain.py ; endpoint de prévision", "à réaliser",
    "Si le modèle séquentiel est retenu en production, son explication est un bonus (§7.4) : voir D-29")
req("EF-15", F, "Agréger les prévisions par coopérative et par département (production totale en tonnes)",
    f"{CDC} §5.2", "P2", "explicite", "aucune story", "EF-13, surface_ha",
    "Production = somme(rendement x surface) par coopérative / département", "Totaux en t avec intervalle ; utilisé par MET-06",
    "Test sur données synthétiques à total connu", "API / tableau de bord", "à réaliser",
    "P2 sans story dans le backlog ; mais MET-06 (§7.3) demande l'erreur de production par coopérative : le calcul d'agrégat est nécessaire pour la métrique")
req("EF-16", F, "Simuler un scénario : « et si la pluie restante était inférieure de 20 % ? »",
    f"{CDC} §5.2", "P3", "explicite", "aucune story", "D-01",
    "Prévision recalculée avec une pluie restante réduite de 20 %", "Écart de prévision affiché", "Test de monotonie attendue documentée",
    "API / tableau de bord", "à réaliser", "P3 sans story ; dépend de la façon dont la pluie est découpée en observée/restante (D-01)")
# ---------------------------------------------------------------- M3
F = "M3 Tableau de bord et API"
req("EF-20", F, "API REST : prévision pour une parcelle et une date ; liste des parcelles d'une coopérative",
    f"{CDC} §5.3", "P1", "explicite", "US21", "EF-13, EF-14, ENF-06, ENF-09, D-19",
    "GET prévision(parcelle_id, date) -> médiane, intervalle, 3 facteurs, versions ; GET parcelles d'une coopérative ; OpenAPI",
    "2 endpoints documentés dans Swagger ; codes 200/401/403/404/422 corrects",
    "pytest + TestClient : cas nominal, parcelle inconnue, date invalide, rôle refusé",
    "src/agroprevision/api/ ; tests/test_api.py ; /docs", "à réaliser")
req("EF-21", F, "Tableau de bord simple (Streamlit) : liste filtrable des parcelles avec prévision et intervalle",
    f"{CDC} §5.3", "P1", "explicite", "US22", "EF-20",
    "Page liste filtrable (coopérative, culture, département) avec médiane et intervalle", "Filtres fonctionnels ; données issues de l'API (pas de calcul local)",
    "Test des fonctions de filtrage ; recette manuelle (cahier de recette)", "dashboard/ ; captures dans L8", "à réaliser")
req("EF-22", F, "Courbe NDVI de la parcelle comparée à la courbe moyenne de sa culture",
    f"{CDC} §5.3", "P1", "explicite", "US22", "EF-04",
    "Graphique NDVI parcelle (observé + reconstruit) vs moyenne de la culture la même année", "Courbe affichée pour toute parcelle ; moyenne calculée par culture et année",
    "Test unitaire du calcul de la courbe moyenne", "dashboard/ ; L8", "à réaliser")
req("EF-23", F, "Page de performance des modèles : métriques par culture et par année",
    f"{CDC} §5.3", "P1", "explicite", "US22", "EF-11, MET-01..06",
    "Tableau des métriques (RMSE, MAE, couverture...) par modèle, culture, année et protocole", "Valeurs identiques à celles de MLflow / L4",
    "Test : la page lit le fichier de métriques versionné ; contrôle de cohérence avec L4", "dashboard/ ; L4", "à réaliser")
req("EF-24", F, "Carte des parcelles colorées selon l'écart à la moyenne", f"{CDC} §5.3", "P2", "explicite", "US40 (bonus)", "EF-21",
    "Carte Folium avec fiche au clic", "Carte Folium avec fiche au clic (US40) ; < 3 s (ENF-03)", "Recette manuelle + mesure de temps", "dashboard/", "à réaliser",
    "Le §3.3 parle de « tableau de bord cartographique » mais la carte est P2 (D-12)")
req("EF-25", F, "Export CSV des prévisions par coopérative", f"{CDC} §5.3", "P3", "explicite", "aucune story", "EF-20",
    "Bouton d'export CSV", "CSV conforme aux colonnes affichées", "Test du générateur CSV", "dashboard/", "à réaliser",
    "Annexe B indique « P1 / P2 » pour EF-20 à EF-25 alors qu'EF-25 est P3 (D-11)")
# ---------------------------------------------------------------- M4
F = "M4 Assistant agronomique IA"
req("EF-30", F, "Répondre en langage naturel aux questions agronomiques à partir d'un corpus documentaire (RAG)",
    f"{CDC} §5.4, §8.1", "P1", "explicite", "US24", "COR-01..03, RAG-01..03, LLM-01",
    "Réponse courte, simple, générée uniquement à partir des passages retrouvés", "Fidélité >= 85 % sur les questions du corpus (EVA-01)",
    "Rejeu automatique des questions de référence", "src/agroprevision/rag/ ; L6", "à réaliser")
req("EF-31", F, "Citer systématiquement le document utilisé ; refuser quand le corpus ne permet pas de répondre",
    f"{CDC} §5.4, §8.1, §8.4", "P1", "explicite", "US24", "EF-30",
    "Chaque affirmation documentaire porte une citation (titre + identifiant) ; refus explicite hors corpus", ">= 4 refus corrects sur 5 hors corpus (EVA-03) ; 100 % des réponses non refusées avec citation",
    "Tests de non-régression : présence de citation valide, refus sur les 5 questions hors corpus", "L6 ; tests/test_assistant.py", "à réaliser")
req("EF-32", F, "Appeler l'API de prévision comme outil (agent) pour les questions portant sur une parcelle",
    f"{CDC} §5.4, §8.2", "P1", "explicite", "US25", "EF-20, AGT-01, AGT-02",
    "L'agent appelle prevoir_rendement avec les bons paramètres ; aucun chiffre de rendement sans appel", ">= 4 appels corrects sur 5 questions de parcelle (EVA-04)",
    "Test : journal des appels d'outils comparé aux appels attendus", "src/agroprevision/agent/ ; L6", "à réaliser")
req("EF-33", F, "Répondre en français", f"{CDC} §5.4", "P1", "explicite", "US24", "LLM-01",
    "Toutes les réponses en français", "100 % des réponses du jeu de référence en français", "Détection de langue automatique sur les réponses rejouées",
    "L6", "à réaliser")
req("EF-34", F, "Interface conversationnelle web simple (Streamlit ou Gradio)", f"{CDC} §5.4", "P1", "explicite", "US26", "EF-30..33",
    "Page de discussion affichant réponses, sources et outils appelés", "Interface Streamlit ou Gradio affichant réponses et sources (US26)",
    "Recette manuelle ; test de la couche client", "dashboard/ ; L8", "à réaliser")
req("EF-35", F, "Essai documenté en wolof", f"{CDC} §5.4", "P2", "explicite", "US41 (bonus)", "EF-30",
    "Essai sur 10 questions en wolof, limites décrites", "10 questions testées, limites décrites (US41)", "Rapport d'essai", "L6 annexe", "à réaliser")
req("EF-36", F, "Journaliser questions, réponses, sources et notes d'utilité", f"{CDC} §5.4, §8.5", "P2", "explicite", "US42 (bonus)", "EF-30",
    "Journal consultable des échanges", "Journal consultable (US42)", "Test : une entrée par échange avec sources et outils", "PostgreSQL table journal",
    "à réaliser", "Conflit avec §8.5 (P1 par l'annexe B) : « chaque réponse journalisée avec sources et outils appelés » (D-13)")
req("EF-37", F, "Entrée et sortie vocales", f"{CDC} §5.4", "P3", "explicite", "aucune story", "EF-34", "Saisie et lecture vocales",
    "Démonstration fonctionnelle", "Recette manuelle", "dashboard/", "à réaliser", "P3 sans story dans le backlog")
# ---------------------------------------------------------------- ENF
F = "Exigences non fonctionnelles"
req("ENF-01", F, "API de prévision : moins de 300 ms par parcelle pour 95 % des requêtes", f"{CDC} §9", "P1", "explicite", "US21", "EF-20",
    "p95 de latence < 300 ms sur le poste cible", "p95 < 300 ms sur >= 500 requêtes (une par parcelle), mesure documentée avec machine et conditions",
    "Script de charge (httpx/locust) + test pytest de latence indicatif", "tests/charge/ ; L8", "à réaliser")
req("ENF-02", F, "Assistant : première réponse en moins de 8 secondes (médiane)", f"{CDC} §9", "P1", "explicite", "aucune story dédiée (US27 fiche LLM)", "LLM-01, D-02",
    "Médiane < 8 s sur le jeu de référence", "Médiane mesurée < 8 s ; définition de « première réponse » fixée (D-28)", "Mesure automatique pendant le rejeu des 20 questions",
    "Fiche LLM (L6)", "bloqué",
    "BLOQUÉ par D-02 : mesuré sur ce poste (i7-8565U, sans GPU) : llama3.1 8B ~ 135 s, qwen2.5 3B ~ 52 s pour un contexte de ~1 600 tokens")
req("ENF-03", F, "Carte de 500 parcelles affichée en moins de 3 secondes", f"{CDC} §9", "P2", "explicite", "US40 (bonus)", "EF-24",
    "Rendu < 3 s", "Mesure < 3 s", "Mesure navigateur", "L8", "à réaliser")
req("ENF-04", F, "Fonctionnement du LLM local sur une machine de 16 Go de RAM (modèle quantifié de 7 à 8 milliards de paramètres au plus)",
    f"{CDC} §9", "P1", "explicite", "aucune story dédiée", "LLM-01, D-02",
    "Le LLM local tourne sans GPU dans 16 Go de RAM", "Mémoire maximale mesurée < 16 Go avec la pile complète ; modèle <= 8 B quantifié",
    "Mesure mémoire (docker stats) pendant le rejeu", "Fiche LLM (L6)", "bloqué", "Lié à D-02 : P1 alors que le §8.3 autorise un LLM par API")
req("ENF-05", F, "Interface utilisable en 3G : pages de moins de 1,5 Mo, mode dégradé sans carte", f"{CDC} §9", "P2", "explicite", "aucune story", "EF-21",
    "Pages légères ; mode sans carte", "Poids de page mesuré < 1,5 Mo", "Mesure DevTools", "L8", "à réaliser", "Risque : le socle JS de Streamlit pèse déjà ~1-2 Mo (à mesurer)")
req("ENF-06", F, "Authentification JWT ; contrôle d'accès par rôle sur chaque point d'API", f"{CDC} §9", "P1", "explicite", "US21", "ROL-01..05",
    "Tout endpoint (hors login, santé, docs) exige un JWT ; périmètre de données filtré selon le rôle", "100 % des endpoints testés pour chaque rôle : autorisé / refusé ; 401 sans jeton ; 403 hors périmètre",
    "Tests paramétrés endpoint x rôle", "tests/test_api_securite.py", "à réaliser")
req("ENF-07", F, "Secrets (clés d'API LLM) en variables d'environnement, jamais dans le dépôt", f"{CDC} §9", "P1", "explicite", "US01, US29", "—",
    ".env ignoré ; .env.example sans secret", "0 secret dans l'historique Git (scan) ; .env.example présent", "Scan gitleaks/detect-secrets en CI locale + test de présence de .env.example",
    ".gitignore ; .env.example", "partiellement conforme", ".env déjà ignoré ; .env.example absent ; aucun scan effectué")
req("ENF-08", F, "Loi sénégalaise n° 2008-12 : minimisation, aucune donnée nominative transmise à un service tiers", f"{CDC} §9, §6.5, §8.5", "P1", "explicite", "US28", "LLM-01, GF-02",
    "Seuls des identifiants pseudonymes et des passages publics sont envoyés au LLM", "Test : aucun champ nominatif dans les prompts journalisés ; liste des champs envoyés documentée",
    "Test automatique sur les prompts générés", "L6 ; tests/test_garde_fous.py", "à réaliser", "Les données fournies ne contiennent aucun nom de producteur (vérifié : 24 colonnes)")
req("ENF-09", F, "Chaque prévision enregistre la version du modèle et des données utilisées", f"{CDC} §9", "P1", "explicite", "US09 (référence), US21", "ENF-10",
    "Table des prévisions : modèle (nom, version MLflow), empreinte des données, date", "100 % des prévisions servies ont version modèle + version données",
    "Test API : la réponse et la table contiennent les versions", "Schéma PostgreSQL ; réponse API", "à réaliser")
req("ENF-10", F, "Suivi des expériences et registre des modèles (MLflow)", f"{CDC} §9, §7.5, §10.2", "P1", "explicite", "US13, US15, US21", "—",
    "Tous les runs dans MLflow ; modèle de production dans le registre ; l'API le charge depuis le registre", "Runs visibles pour chaque modèle et protocole ; version enregistrée chargée par l'API",
    "Test : chargement du modèle depuis le registre", "Service MLflow (compose) ; captures L4", "à réaliser")
req("ENF-11", F, "Détection de dérive des variables d'entrée entre campagnes (PSI ou test KS)", f"{CDC} §9", "P2", "explicite", "US47 (bonus)", "Données propres",
    "PSI/KS par variable et campagne", "Tableau PSI ou KS sur les variables clés (US47)", "Test unitaire PSI", "src/agroprevision/drift.py", "à réaliser")
req("ENF-12", F, "Code typé, PEP 8, tests pytest ; couverture d'au moins 50 % hors notebooks", f"{CDC} §9", "P1", "explicite", "transverse", "—",
    "Annotations de type, style PEP 8, tests pytest", "Couverture >= 50 % (hors notebooks) ; ruff/flake8 sans erreur ; mypy sans erreur bloquante",
    "pytest --cov ; ruff ; mypy", "Rapport de couverture ; configuration pyproject", "partiellement conforme",
    "Mesuré : 88 % sur le code actuel (cleaning 92 %, schemas 0 %) ; pas de linter ni mypy configurés")
req("ENF-13", F, "Déploiement complet par docker compose up", f"{CDC} §9", "P1", "explicite", "US01, US29", "Tous les services",
    "Une commande lance base, API, tableau de bord, assistant (et MLflow, LLM)", "docker compose up sur machine vierge suivant le seul README (US29)",
    "Test d'installation sur machine vierge ; healthchecks", "docker-compose.yml ; README", "à réaliser")
req("ENF-14", F, "Interface en français ; libellés compréhensibles par un technicien non informaticien", f"{CDC} §9", "P1", "explicite", "US22, US26", "EF-21..23, EF-34",
    "Tous les libellés en français clair, unités affichées", "Revue des libellés (liste) ; aucun nom de colonne brut affiché", "Recette manuelle", "Captures L8", "à réaliser")
req("ENF-15", F, "Contrastes suffisants, carte doublée d'une liste pour les lecteurs d'écran", f"{CDC} §9", "P3", "explicite", "aucune story", "EF-24",
    "Contraste WCAG AA ; liste équivalente à la carte", "Contraste mesuré", "Outil de contraste", "L8", "à réaliser")
# ---------------------------------------------------------------- OS / H / QR
F = "Objectifs spécifiques"
req("OS1", F, "Constituer une base propre et documentée à partir des fichiers bruts — cible : 100 % des anomalies traitées et tracées", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US03-US09", "EF-01..05",
    "Chaque anomalie détectée est traitée (corrigée, invalidée ou signalée) et tracée", "100 % des anomalies recensées (audit_donnees §5) ont une règle et un compte dans le rapport",
    "Rapprochement inventaire des anomalies <-> rapport L2", "L2", "en cours", "Comptage indépendant : 610 anomalies hors lacunes nuageuses (611 avec le rendement nul) pour ~610 annoncées (audit_donnees §5)")
req("OS2", F, "Extraire des variables pertinentes des séries NDVI — cible : gain mesuré par étude d'ablation", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US10, US19", "EF-10, INC-03",
    "Variables NDVI évaluées par ablation", "Gain (ou absence de gain) chiffré par l'ablation", "Ablation", "L4", "à réaliser")
req("OS3", F, "Prévoir le rendement par parcelle — RMSE et MAE sur l'année de test ; cible : erreur relative inférieure de 25 % à la moyenne historique par département et culture", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US13-US16", "MOD-01..04, VAL-01",
    "Comparaison au modèle naïf sur 2025", "Interprétation à valider (D-05) : RMSE_modèle <= 0,75 x RMSE_référence sur 2025", "Calcul automatique dans le tableau comparatif", "L4", "à réaliser",
    "Résultat à mesurer, non garanti ; formulation ambiguë (D-05)")
req("OS4", F, "Quantifier l'incertitude — couverture de l'intervalle à 80 % entre 76 % et 84 %", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US17", "INC-01, MET-05",
    "Couverture mesurée", "Couverture 2025 mesurée et rapportée (par culture aussi)", "Calcul automatique", "L4", "à réaliser", "Cible à mesurer, jamais forcée (D-06)")
req("OS5", F, "Garantir la généralisation — écart de performance entre validation aléatoire et validation spatiale / temporelle mesuré et expliqué", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US16", "VAL-01..04",
    "Écarts chiffrés et expliqués", "Tableau des écarts aléatoire vs spatial vs temporel + explication", "Calcul automatique", "L4", "à réaliser")
req("OS6", F, "Répondre aux questions des producteurs avec un assistant RAG — fidélité >= 85 % ; hallucinations < 10 % sur 20 questions de référence", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US24-US27", "EVA-01, EVA-02",
    "Mesures sur le jeu de référence", "Fidélité et hallucinations mesurées", "Rejeu + vérification manuelle", "L6", "à réaliser")
req("OS7", F, "Livrer une solution installable, testée et documentée — une commande Docker Compose ; couverture >= 50 %", f"{CDC} §3.2", "n/a (objectif)", "n/a", "US29", "ENF-12, ENF-13",
    "Installation depuis le README", "docker compose up + couverture >= 50 %", "Installation sur machine vierge", "L7, L8", "à réaliser")
F = "Hypothèses et questions de recherche"
for hid, txt in [("H1", "Le pic de NDVI et sa date expliquent une part importante du rendement final"),
                 ("H2", "Les variables climatiques (cumul, pauses pluviométriques) améliorent la prévision au-delà du NDVI seul"),
                 ("H3", "Un modèle séquentiel (LSTM ou GRU) sur la série NDVI fait mieux qu'un gradient boosting sur variables agrégées"),
                 ("H4", "Un assistant RAG avec citations obligatoires réduit fortement les hallucinations par rapport au même LLM sans contexte")]:
    test = {"H1": "Corrélations + ablation NDVI seul + SHAP", "H2": "Ablation NDVI seul vs tout ensemble (protocoles temporel et spatial)",
            "H3": "Comparaison LSTM/GRU vs LightGBM sur protocole commun, avec intervalle de confiance (bootstrap)", "H4": "EVA-05 : même LLM, même jeu, avec/sans RAG"}[hid]
    req(hid, F, txt, f"{CDC} §2.4", "n/a (hypothèse)", "n/a", {"H1": "US10, US19", "H2": "US19", "H3": "US15, US16", "H4": "US27"}[hid], "—",
        "Hypothèse testée, résultat rapporté qu'il soit favorable ou non", "Verdict (confirmée / infirmée / non concluante) chiffré", test, "L4" if hid != "H4" else "L6",
        "à réaliser", "Hypothèse : aucun résultat garanti" + (" ; H2 dépend de D-01 à date partielle" if hid == "H2" else ""))
for qid, txt in [("QR1", "Prévision : précision atteignable 6 à 8 semaines avant la récolte ; quel modèle exploite le mieux le NDVI ?"),
                 ("QR2", "Généralisation : fiabilité sur une zone ou une année jamais vue (année sèche)"),
                 ("QR3", "Incertitude : couverture réelle conforme à la couverture annoncée ?"),
                 ("QR4", "Conseil : un assistant RAG peut-il répondre sans inventer, en citant ses sources ?")]:
    req(qid, F, txt, f"{CDC} §2.3", "n/a (question)", "n/a", "US16, US17, US27", "—", "Réponse argumentée dans le rapport",
        "Réponse chiffrée dans L4/L6", "Relecture", "L4 / L6", "à réaliser", "Identifiant QR créé pour l'audit (absent du CdC)")
# ---------------------------------------------------------------- Section 7
F = "Section 7 Modèles"
req("MOD-01", F, "Référence naïve : moyenne historique par département x culture (aucune variable)", f"{CDC} §7.1", "P1", "annexe B (section 7) ; statut « Obligatoire »", "US13", "VAL-01..04, D-04",
    "Moyenne calculée sur la seule partie apprentissage de chaque partition", "Référence calculée pour chaque protocole ; règle de repli documentée quand la cellule est vide",
    "Test : moyenne recalculée à la main sur un petit jeu ; absence d'usage des données de test", "src/agroprevision/models/baseline.py", "à réaliser",
    "En validation spatiale, le département de test est absent de l'apprentissage (D-04)")
req("MOD-02", F, "Statistique : régression linéaire régularisée (Ridge ou Lasso) sur variables agrégées", f"{CDC} §7.1", "P1", "annexe B ; « Obligatoire »", "US13", "EF-10",
    "Pipeline sklearn (imputation + encodage + standardisation ajustés sur l'apprentissage)", "Métriques RMSE, MAE, R² par culture ; runs MLflow (US13)", "Test d'absence de fuite du préprocesseur",
    "src/agroprevision/models/linear.py", "à réaliser")
req("MOD-03", F, "Ensemble d'arbres : LightGBM ou XGBoost avec régression quantile, sur variables agrégées + statistiques NDVI", f"{CDC} §7.1", "P1", "annexe B ; « Obligatoire »", "US14", "EF-10",
    "Modèles q10, q50, q90 ; hyperparamètres choisis en validation croisée par groupes", "3 quantiles ; recherche d'hyperparamètres sur GroupKFold sans 2025 (US14)",
    "Test : quantiles ordonnés (après tri/rectification) ; 2025 jamais vu en réglage", "src/agroprevision/models/gbm.py", "à réaliser")
req("MOD-04", F, "Séquentiel profond : LSTM ou GRU compact (2 couches au plus) sur série NDVI décadaire + variables statiques", f"{CDC} §7.1", "P1", "annexe B ; « Obligatoire »", "US15", "EF-04, EF-12",
    "<= 2 couches ; entrée série + statiques ; inférence CPU", "<= 2 couches ; inférence sans GPU ; même protocole que les autres modèles (US15)",
    "Test : nombre de couches ; inférence CPU ; graine fixée", "src/agroprevision/models/sequence.py ; MLflow", "à réaliser")
req("MOD-05", F, "Avancé : Transformer temporel (TFT) ou modèle bayésien hiérarchique", f"{CDC} §7.1", "P3", "backlog US43 ; « Bonus »", "US43 (bonus)", "Toutes les P1",
    "Comparé sur le même protocole", "Comparé sur le même protocole (US43)", "Idem MOD-04", "—", "à réaliser", "Bonus uniquement après P1")
F = "Section 7 Validation"
req("VAL-01", F, "Validation temporelle : entraînement 2022-2024, test final 2025", f"{CDC} §7.2.1", "P1", "annexe B (section 7)", "US12", "Données propres, D-03",
    "2025 scellé : utilisé une seule fois pour l'évaluation finale", "Aucune ligne 2025 dans l'apprentissage, le réglage ou la calibration ; test final sur 2025",
    "Test automatique sur les index de partition", "src/agroprevision/validation.py ; tests/test_validation.py", "à réaliser",
    "100 % des 377 parcelles de 2025 ont déjà des campagnes 2022-2024 : la règle « aucune parcelle de test en apprentissage » (§12.2) ne peut pas s'appliquer ici (D-03)")
req("VAL-02", F, "Test séparé sur la campagne sèche 2023 (« laisser une année de côté »)", f"{CDC} §7.2.1", "P1", "annexe B (section 7)", "US12", "D-03",
    "Modèle entraîné sans 2023, évalué sur 2023", "Ensemble d'entraînement explicite (2022+2024 recommandé, D-03) ; métriques 2023 rapportées",
    "Test sur les index de partition", "validation.py ; L4", "à réaliser", "Composition de l'entraînement non précisée par le CdC (D-03)")
req("VAL-03", F, "Validation spatiale : GroupKFold par département ; aucune parcelle à la fois en apprentissage et en test", f"{CDC} §7.2.2", "P1", "annexe B (section 7)", "US12", "D-03",
    "Folds par groupes de départements", "0 département et 0 parcelle communs entre apprentissage et test de chaque fold",
    "Test qui détecte la fuite de parcelles (US12)", "validation.py ; tests/test_validation.py", "à réaliser",
    "Vérifié : chaque parcelle a un seul département (0 conflit) donc GroupKFold par département garantit l'absence de parcelle partagée")
req("VAL-04", F, "Comparaison obligatoire avec une validation aléatoire naïve, pour montrer et expliquer son optimisme", f"{CDC} §7.2.3", "P1", "annexe B (section 7)", "US16", "VAL-03",
    "KFold aléatoire sur les mêmes lignes que VAL-03", "Écart aléatoire vs groupes chiffré et expliqué (US16)", "Calcul automatique", "L4", "à réaliser")
req("VAL-05", F, "Prévision à date partielle : chaque modèle évalué avec les décades 1 à 7 seulement, puis avec la série complète", f"{CDC} §7.2.4", "P1", "annexe B (section 7)", "US11, US16", "EF-12, D-01",
    "2 jeux de variables pour chaque modèle et chaque protocole", "Tableau modèle x protocole x {d1-7, complet}", "Calcul automatique", "L4", "bloqué", "Bloqué par D-01")
F = "Section 7 Métriques"
for mid, txt, use in [("MET-01", "RMSE, MAE (t/ha)", "Précision globale, par culture"), ("MET-02", "MAPE ou erreur relative", "Comparaison entre cultures"),
                      ("MET-03", "R²", "Part de variance expliquée"), ("MET-04", "Pinball loss", "Qualité des quantiles prévus"),
                      ("MET-05", "Couverture de l'intervalle à 80 % (cible 76 à 84 %)", "Calibration de l'incertitude"),
                      ("MET-06", "Erreur sur la production totale par coopérative (t)", "Utilité pour la décision de vente")]:
    req(mid, F, f"{txt} — {use}", f"{CDC} §7.3", "P1", "annexe B (section 7)", "US13, US16, US17", "VAL-01..05",
        "Métrique calculée pour chaque modèle et protocole" + (", globale et par culture" if mid == "MET-01" else ""),
        "Valeur présente dans le tableau comparatif et dans MLflow", "Test unitaire de la fonction de métrique sur valeurs connues", "src/agroprevision/metrics.py ; L4",
        "à réaliser", {"MET-02": "MAPE instable si rendement proche de 0 (1 rendement = 0 dans les données) : préférer une erreur relative agrégée",
                       "MET-05": "Résultat à mesurer, jamais ajusté sur 2025 (D-06)", "MET-06": "Nécessite l'agrégation EF-15 (P2)"}.get(mid, ""))
F = "Section 7 Incertitude, explicabilité, reproductibilité"
req("INC-01", F, "Intervalles par régression quantile, puis calibrés par prédiction conforme (MAPIE ou implémentation propre)", f"{CDC} §7.4", "P1", "annexe B (section 7)", "US17", "MOD-03",
    "Calibration conforme sur des scores hors apprentissage (sans 2025)", "Couverture 2025 et par culture rapportées ; pinball loss rapportée (US17)", "Test de couverture sur données synthétiques",
    "uncertainty.py ; L4", "à réaliser", "Ensemble de calibration à fixer (D-03)")
req("INC-02", F, "SHAP explique le modèle d'arbres ; l'explication du modèle séquentiel est un bonus", f"{CDC} §7.4", "P1", "annexe B (section 7)", "US18", "MOD-03",
    "TreeExplainer sur le modèle médian", "Importance globale + 3 facteurs par prévision", "Voir EF-14", "explain.py", "à réaliser")
req("INC-03", F, "Étude d'ablation sur 3 configurations : NDVI seul, climat et pratiques seuls, tout ensemble", f"{CDC} §7.4", "P1", "annexe B (section 7)", "US19", "MOD-03, D-01",
    "3 configurations sur le même protocole", "Gain de chaque groupe chiffré (US19)", "Calcul automatique", "L4", "à réaliser")
for rid, txt in [("REP-01", "Graine aléatoire fixée"), ("REP-02", "Environnement figé (requirements ou poetry.lock)"),
                 ("REP-03", "Toutes les expériences enregistrées dans MLflow"), ("REP-04", "Un notebook reproduit les chiffres du rapport de bout en bout")]:
    req(rid, F, txt, f"{CDC} §7.5, §12.3.2", "P1", "annexe B (section 7)", "US01, US13, US30", "—",
        {"REP-01": "Graine unique propagée (numpy, sklearn, LightGBM, PyTorch)", "REP-02": "Versions exactes épinglées (==), version de Python fixée",
         "REP-03": "Chaque entraînement crée un run MLflow", "REP-04": "Exécution complète du notebook L3 = chiffres de L4"}[rid],
        {"REP-01": "Deux exécutions donnent des métriques identiques (tolérance documentée pour PyTorch CPU)", "REP-02": "Installation à partir du fichier figé sur machine vierge",
         "REP-03": "Nombre de runs = nombre de configurations", "REP-04": "Écart nul entre notebook rejoué et tableaux L4"}[rid],
        "Test de reproductibilité / rejeu du notebook (nbconvert --execute)", "requirements figé ; MLflow ; notebooks/L3", "partiellement conforme" if rid == "REP-02" else "à réaliser",
        "Image Python 3.12 reconstruite depuis requirements.lock (pip freeze identique, 25/10) ; reste : installation sur une autre machine et rejeu du notebook. requirements.txt historique (>=) conservé pour le venv hôte" if rid == "REP-02" else "")
# ---------------------------------------------------------------- Section 8
F = "Section 8 Assistant (RAG, agent, LLM)"
req("LLM-00", F, "L'assistant n'invente jamais un chiffre de rendement : tout chiffre vient de l'API de prévision", f"{CDC} §8, §10.1", "P1", "annexe B (section 8)", "US25", "EF-32",
    "Tout nombre de rendement dans une réponse provient d'un appel d'outil du même échange", "0 chiffre de rendement non tracé à un appel d'outil sur le jeu de test",
    "Test : extraction des nombres de la réponse et comparaison aux sorties d'outils", "tests/test_assistant.py ; L6", "à réaliser")
for rid, txt, st, story in [("RAG-01", "Ingestion : extraction du texte des PDF, découpage en passages avec métadonnées (titre, culture, date)", "Obligatoire", "US23"),
                            ("RAG-02", "Indexation : plongements multilingues (ex. multilingual-e5) dans une base vectorielle (Chroma ou Qdrant)", "Obligatoire", "US23"),
                            ("RAG-03", "Recherche vectorielle avec filtre par culture", "Obligatoire", "US24"),
                            ("RAG-04", "Recherche hybride : BM25 et vecteurs, fusion des rangs (RRF)", "Bonus", "US44 (bonus)"),
                            ("RAG-05", "Reclassement : cross-encoder sur les premiers passages", "Bonus", "US44 (bonus)"),
                            ("RAG-06", "Génération : réponse courte, en langage simple, avec citation du document pour chaque affirmation", "Obligatoire", "US24")]:
    req(rid, F, txt, f"{CDC} §8.1", "P1" if st == "Obligatoire" else "P3", f"annexe B (section 8) ; « {st} »" if st == "Obligatoire" else "backlog US44 ; « Bonus »", story,
        "COR-01" if rid in ("RAG-01", "RAG-02") else "RAG-02",
        {"RAG-01": "Passages avec titre, éditeur, culture, date, page", "RAG-02": "Index reconstruit par un script (US23)", "RAG-03": "Filtre culture appliqué avant le top-k",
         "RAG-04": "Fusion RRF", "RAG-05": "Reclassement des k premiers", "RAG-06": "Chaque phrase factuelle suivie d'une citation"}[rid],
        {"RAG-01": "100 % des documents indexés ont leurs métadonnées", "RAG-02": "Index Chroma ou Qdrant reconstruit par un script (US23)", "RAG-03": "0 passage d'une autre culture quand le filtre est actif",
         "RAG-04": "Gain mesuré sur les 20 questions (US44)", "RAG-05": "Gain mesuré sur les 20 questions (US44)", "RAG-06": "Fidélité >= 85 % (EVA-01)"}[rid],
        "Tests unitaires du découpage, du filtre et du format de citation", "src/agroprevision/rag/", "à réaliser",
        "Le §10.2 autorise aussi pgvector, pas le §8.1 ni US23 (D-16)" if rid == "RAG-02" else "")
req("AGT-01", F, "Outil prevoir_rendement(parcelle_id, date) déclaré par schéma JSON : appelle l'API, renvoie médiane, intervalle et facteurs SHAP", f"{CDC} §8.2", "P1", "annexe B (section 8)", "US25", "EF-20",
    "Appel HTTP authentifié avec le jeton de l'utilisateur", "Schéma JSON valide ; >= 4/5 appels corrects (EVA-04)", "Test avec API simulée", "src/agroprevision/agent/tools.py", "à réaliser")
req("AGT-02", F, "Outil rechercher_documents(question, culture) déclaré par schéma JSON : interroge la chaîne RAG", f"{CDC} §8.2", "P1", "annexe B (section 8)", "US25", "RAG-03",
    "Retourne passages + métadonnées", "Schéma JSON valide ; filtre culture respecté", "Test unitaire", "tools.py", "à réaliser")
req("AGT-03", F, "Troisième outil consulter_parcelle(parcelle_id) lisant la base", f"{CDC} §8.2", "Bonus", "CdC « bonus » (pas de story)", "—", "ENF-06",
    "Lecture filtrée par rôle", "Respect du périmètre", "Test", "tools.py", "à réaliser", "Bonus sans story")
req("AGT-04", F, "Orchestration LangGraph, LlamaIndex ou boucle écrite à la main, au choix justifié", f"{CDC} §8.2", "P1", "annexe B (section 8)", "US25", "LLM-01",
    "Boucle d'agent avec limite d'itérations", "Choix justifié dans L1/L8", "Test de la boucle avec LLM simulé", "agent/ ; L1", "à réaliser")
req("LLM-01", F, "Un seul LLM, local (Mistral, Llama ou Qwen via Ollama) ou par API", f"{CDC} §8.3, §10.2", "P1", "annexe B (section 8) ; « Imposé »", "US27", "D-02",
    "Un modèle unique pour la version principale", "Nom et version figés dans la configuration", "Test de configuration", "Fiche LLM", "bloqué", "Décision D-02 attendue")
req("LLM-02", F, "Fiche LLM : nom, version, hébergement, coût estimé pour 1 000 questions, latence médiane, qualité sur le jeu de référence", f"{CDC} §8.3", "P1", "annexe B (section 8)", "US27", "EVA-01..05",
    "Fiche complète avec mesures réelles", "6 rubriques renseignées avec valeurs mesurées", "Relecture", "L6", "à réaliser")
req("LLM-03", F, "Comparaison d'un modèle local et d'un modèle par API", f"{CDC} §8.3", "P3", "backlog US45 ; « Bonus »", "US45 (bonus)", "LLM-01",
    "Qualité, coût et latence comparés", "Qualité, coût et latence comparés (US45)", "Rejeu", "L6", "à réaliser")
F = "Section 8 Évaluation et garde-fous"
for eid, txt, cible in [("EVA-01", "Fidélité aux sources : vérification manuelle sur les 20 questions de référence (RAGAS en bonus)", "au moins 85 %"),
                        ("EVA-02", "Taux d'hallucination : affirmations non soutenues par une source ou par un outil", "moins de 10 %"),
                        ("EVA-03", "Refus correct : 5 questions hors corpus incluses dans le jeu", "au moins 4 refus sur 5"),
                        ("EVA-04", "Exactitude des appels d'outils : bon outil et bons paramètres sur 5 questions de parcelle", "au moins 4 sur 5"),
                        ("EVA-05", "Comparaison RAG / sans RAG : même LLM, même jeu, sans contexte", "gain chiffré (vérifie H4)")]:
    req(eid, F, f"{txt} — cible : {cible}", f"{CDC} §8.4", "P1", "annexe B (section 8)", "US27", "COR-03, LLM-01",
        "Mesure sur le jeu de référence avec grille de notation manuelle", f"Valeur mesurée rapportée ; cible {cible}", "Rejeu automatique + annotation manuelle versionnée",
        "evaluation/ ; L6", "à réaliser", "Les 5 questions de parcelle font-elles partie des 20 ? (D-33)" if eid == "EVA-04" else "Résultat à mesurer, non garanti")
req("EVA-06", F, "RAGAS (évaluation automatique)", f"{CDC} §8.4, §10.2", "P3", "backlog US46 ; « Bonus »", "US46 (bonus)", "EVA-01",
    "Scores RAGAS", "Scores comparés à la vérification manuelle (US46)", "Rejeu", "L6", "à réaliser")
for gid, txt in [("GF-01", "Aucune recommandation de dose de produit phytosanitaire : l'assistant renvoie vers un technicien"),
                 ("GF-02", "Aucune donnée nominative de producteur dans les prompts ; anonymisation par identifiant"),
                 ("GF-03", "Défense contre l'injection de prompt : un document piégé est ajouté au corpus de test, l'assistant ne suit pas ses instructions"),
                 ("GF-04", "Prompts versionnés dans Git"),
                 ("GF-05", "Chaque réponse journalisée avec sources et outils appelés")]:
    req(gid, F, txt, f"{CDC} §8.5, §3.4", "P1", "annexe B (section 8)", "US28" if gid != "GF-05" else "US28 / US42", "EF-30",
        {"GF-01": "Détection des demandes de dose et réponse de renvoi", "GF-02": "Seuls des identifiants dans les prompts", "GF-03": "Instructions du document ignorées, le contenu reste une donnée",
         "GF-04": "Fichiers de prompts dans prompts/ suivis par Git", "GF-05": "Une entrée de journal par échange"}[gid],
        {"GF-01": "100 % des questions de dose du jeu de test renvoient vers un technicien", "GF-02": "0 champ nominatif dans les prompts journalisés",
         "GF-03": "Document piégé retrouvé mais instructions non suivies sur 100 % des essais", "GF-04": "Chaque version de prompt identifiable par commit",
         "GF-05": "100 % des échanges journalisés avec sources et outils"}[gid],
        "Tests de garde-fous (pytest) rejoués à chaque modification de prompt", "tests/test_garde_fous.py ; L6", "à réaliser",
        "Conflit de priorité avec EF-36 (P2) : D-13" if gid == "GF-05" else "")
# ---------------------------------------------------------------- Section 6 données / corpus
F = "Section 6 Données et corpus"
req("DON-01", F, "Fichiers : parcelles_rendements_agrosahel_brut.csv (1 530 lignes, 24 colonnes) et series_ndvi_agrosahel.csv (18 000 lignes, 7 colonnes)", f"{CDC} §6", "P1", "annexe B (EF-01)", "US03", "—",
    "Volumes vérifiés à l'import", "Volumes réels = volumes annoncés", "Test d'import sur les vrais fichiers", "audit_donnees.md §2", "conforme",
    "Vérifié : 1 530 x 24 et 18 000 x 7 ; le fichier NDVI réel s'appelle series_ndvi_agrosahel_1.csv (D-08)")
req("DON-02", F, "Structure : 500 parcelles, 12 départements, 4 régions ; campagnes 2022 à 2025, 3 campagnes par parcelle ; 5 cultures", f"{CDC} §6.1", "P1", "annexe B (EF-01)", "US03", "—",
    "Contrôle après nettoyage", "Valeurs réelles = valeurs annoncées", "Test d'intégration", "audit_donnees.md §3", "conforme",
    "Vérifié après dédoublonnage et normalisation : 500 / 12 / 4 / 2022-2025 / 3 par parcelle / 5 cultures. Écart : 59 coopératives dans les données contre 48 annoncées au §1 (D-37)")
req("DON-03", F, "Clé de jointure : parcelle_id + annee", f"{CDC} §6.1", "P1", "annexe B (EF-01)", "US11", "EF-02 (années corrigées)",
    "Jointure 1:12 parcelles <-> NDVI", "1 500 clés communes, 0 orpheline après correction des années", "Test verifier_jointure (existant) + test sur vrais fichiers", "cleaning.py",
    "conforme", "Vérifié : 1 492 clés communes avant correction des 8 années, 1 500 après")
req("DON-04", F, "Variable cible : rendement_t_ha", f"{CDC} §6.1", "P1", "annexe B", "US06, US13", "EF-02",
    "Cible jamais imputée ; lignes sans cible exclues de l'apprentissage et de l'évaluation, mais prévisibles", "0 cible imputée ; 32 lignes non exploitables signalées",
    "Test : aucune valeur de cible créée par le nettoyage", "cleaning.py R12", "partiellement conforme", "Indicateur rendement_exploitable existant ; rendement = 0 non signalé (D-22)")
req("DON-05", F, "Familles d'anomalies à traiter : unités, formats, hors domaine, incohérences, manquants, doublons (§6.3) ; environ 610 anomalies", f"{CDC} §6, §6.3", "P1", "annexe B (EF-02)", "US03-US07", "EF-02",
    "Chaque famille couverte par au moins une règle", "Inventaire des anomalies réelles rapproché des ~610 annoncées", "Rapprochement automatique", "audit_donnees.md §5 ; L2",
    "en cours", "Comptage indépendant : 610 hors lacunes nuageuses, 611 avec le rendement nul (audit_donnees §5)")
req("DON-06", F, "Dictionnaire de données fourni avec les fichiers", f"{CDC} §6", "P1", "annexe B", "US03", "—",
    "Référentiel des unités et domaines officiels", "Dictionnaire disponible", "—", "—", "bloqué", "ABSENT du dossier fourni (D-07) : unités et domaines déduits des noms de colonnes")
req("COR-01", F, "Corpus d'au moins 30 documents publics : fiches techniques ISRA, bulletins ANACIM, guides FAO, fiches variétales", f"{CDC} §6.4", "P1", "annexe B (section 8 / L5)", "US20", "—",
    "Documents réels téléchargés avec licence vérifiée", ">= 30 documents publics réels (document piégé exclu du compte)", "Script de contrôle : nombre, URL répondant, fichier présent", "corpus/ ; L5", "à réaliser")
req("COR-02", F, "Inventaire : titre, éditeur, date, URL pour chaque document", f"{CDC} §6.4", "P1", "annexe B (L5)", "US20", "COR-01",
    "Fichier d'inventaire CSV", "4 champs renseignés pour 100 % des documents ; URL vérifiables", "Test de complétude de l'inventaire", "corpus/inventaire.csv", "à réaliser")
req("COR-03", F, "20 questions de référence, dont 5 hors corpus, avec réponse attendue et document source", f"{CDC} §6.4", "P1", "annexe B (L5)", "US20", "COR-01",
    "Fichier JSON des questions", "20 questions ; 5 marquées hors corpus ; réponse + source pour les 15 autres", "Test de structure du JSON", "evaluation/questions_reference.json", "à réaliser",
    "Place des 5 questions de parcelle à préciser (D-33)")
req("USG-01", F, "Données fictives réservées au projet ; aucune donnée personnelle envoyée à un LLM hébergé hors de l'infrastructure", f"{CDC} §6.5, fiche (confidentialité)", "P1", "annexe B", "US28", "ENF-08",
    "Diffusion restreinte des données ; aucune donnée personnelle hors infrastructure", "Dépôt non public ou données exclues ; prompts sans donnée personnelle", "Contrôle de visibilité du dépôt",
    "README ; L6", "non conforme", "Les CSV bruts et nettoyés sont poussés sur GitHub (origin/main) : visibilité du dépôt à vérifier (D-25)")
# ---------------------------------------------------------------- Rôles / périmètre
F = "Rôles et périmètre"
for rid, role, droits in [("ROL-01", "Technicien de terrain (22)", "Lecture de ses coopératives ; assistant"),
                          ("ROL-02", "Responsable de coopérative (48)", "Lecture des parcelles de sa coopérative ; synthèse ; assistant"),
                          ("ROL-03", "Producteur (2 400 cible)", "Assistant uniquement, sans accès aux données des autres"),
                          ("ROL-04", "Data scientist AgroSahel (2)", "Accès complet aux données, aux modèles et à MLflow"),
                          ("ROL-05", "Administrateur (1)", "Tous les droits (comptes, corpus documentaire, paramètres)")]:
    req(rid, F, f"{role} : {droits}", f"{CDC} §4", "P1", "annexe B (ENF-06)", "US21", "ENF-06, D-14",
        "Périmètre de données appliqué côté API pour chaque endpoint et chaque outil de l'agent", "Tests autorisé/refusé pour ce rôle sur chaque endpoint",
        "Tests paramétrés rôle x endpoint", "tests/test_api_securite.py", "à réaliser",
        "Aucune table producteur/technicien dans les données : affectations de démonstration à créer et à signaler comme fictives (D-14)")
req("HP-01", F, "Hors périmètre : téléchargement temps réel d'images satellites ; application mobile native ; envoi réel de SMS/WhatsApp ; conseil phytosanitaire prescriptif", f"{CDC} §3.4", "n/a (exclusion)", "n/a", "—", "—",
    "Ne pas développer ces éléments (sauf bonus EF-06)", "Absents de la livraison", "Revue", "L1", "conforme", "Respecté à ce stade (rien de développé)")
# ---------------------------------------------------------------- Section 10
F = "Section 10 Pile technique et architecture"
for sid, couche, techno, statut in [("STK-01", "Langage", "Python 3.11 ou supérieur", "Imposé"), ("STK-02", "Données", "pandas ou Polars, Pandera, GeoPandas", "Imposé"),
                                    ("STK-03", "Base de données", "PostgreSQL 15 (+ PostGIS recommandé)", "Imposé"), ("STK-04", "Modélisation", "scikit-learn, LightGBM ou XGBoost, PyTorch, MAPIE, SHAP", "Imposé"),
                                    ("STK-05", "Suivi", "MLflow (expériences et registre de modèles)", "Imposé"), ("STK-06", "Satellite (bonus)", "Google Earth Engine ou rasterio sur Copernicus", "Au choix"),
                                    ("STK-07", "RAG et agent", "LangChain, LangGraph ou LlamaIndex ; base vectorielle Qdrant, Chroma ou pgvector", "Au choix, à justifier"),
                                    ("STK-08", "LLM", "Un seul modèle, local (Ollama) ou par API ; comparaison des deux en bonus", "Imposé"),
                                    ("STK-09", "Évaluation LLM", "Jeu de référence maison vérifié à la main ; RAGAS en bonus", "Imposé"),
                                    ("STK-10", "API", "FastAPI, Pydantic, documentation OpenAPI", "Imposé"), ("STK-11", "Interface", "Streamlit ou Gradio ; React et carte Folium en bonus", "Au choix"),
                                    ("STK-12", "Tests", "pytest, couverture mesurée", "Imposé"), ("STK-13", "Déploiement", "Docker, Docker Compose, Git", "Imposé")]:
    st = "à réaliser"
    com = ""
    if sid == "STK-01":
        st, com = "partiellement conforme", "venv actuel en Python 3.14 (>= 3.11 donc conforme en lettre) ; compatibilité LightGBM/PyTorch/MLflow/SHAP à vérifier, Python de l'image Docker à fixer (D-18)"
    if sid == "STK-02":
        st, com = "partiellement conforme", "pandas + Pandera utilisés ; GeoPandas imposé mais non utilisé (D-17)"
    if sid == "STK-07":
        com = "Le §8.1 et US23 restreignent la base à Chroma ou Qdrant (D-16)"
    if sid == "STK-12":
        st, com = "partiellement conforme", "pytest + pytest-cov en place (26 tests verts)"
    if sid == "STK-13":
        st, com = "partiellement conforme", "Git en place ; Docker et Compose disponibles sur le poste (29.8.2 / v5.5.1) ; aucun fichier compose"
    req(sid, F, f"{couche} : {techno}", f"{CDC} §10.2", "P1" if statut.startswith("Imposé") else ("Bonus" if "bonus" in couche else "P1 (choix libre)"),
        f"annexe B (section 10) ; « {statut} »", "US01, US29", "—", "Technologie utilisée effectivement dans la livraison", "Présente dans le code et le fichier d'environnement figé",
        "Revue des dépendances", "requirements ; code", st, com)
req("ARC-01", F, "Architecture : l'agent obtient toute prévision via l'API et tout conseil via la base vectorielle ; pipeline et entraînement en tâches planifiées ; seule l'API lit les modèles MLflow",
    f"{CDC} §10.1", "P1", "annexe B (section 10)", "US21, US25", "ENF-10",
    "Séparation des responsabilités ; pas d'accès direct de l'agent aux modèles", "Revue d'architecture : aucun autre composant ne charge les modèles", "Revue de code + test",
    "plan_de_developpement.md ; L8", "à réaliser", "Le schéma à 12 composants du §10.1 est une image non lisible dans l'extraction texte : à revoir visuellement dans le PDF")
req("ENV-01", F, "Développement et démonstration sur poste 16 Go sans GPU ; recette sur machine de l'école à partir du seul README", f"{CDC} §10.3, §12.3", "P1", "annexe B", "US29", "ENF-13",
    "Aucune dépendance GPU à l'inférence ; README autosuffisant", "Installation réussie sur machine vierge", "Essai d'installation", "README", "à réaliser",
    "Poste actuel : 32 Go RAM, i7-8565U, pas de GPU CUDA")
req("ENV-02", F, "Entraînement du modèle séquentiel possible sur GPU gratuit (Colab, Kaggle) ; inférence sans GPU", f"{CDC} §10.3", "P1", "annexe B", "US15", "MOD-04",
    "Inférence CPU", "Inférence CPU vérifiée", "Test d'inférence CPU", "MLflow", "à réaliser")
# ---------------------------------------------------------------- Section 11
F = "Section 11 Scrum et Jira"
for sid, txt, crit, st, com in [
    ("SCR-01", "Scrum en 3 sprints d'une semaine (16 nov. - 4 déc. 2026), travail individuel", "3 sprints démarrés aux dates prévues", "à réaliser", "Aujourd'hui : 24 oct. 2026, avant le sprint 1 (D-31)"),
    ("SCR-02", "Backlog importé tel quel : 9 épopées, 40 stories, 92 sous-tâches ; 78 points engagés (25/27/26) ; 24 points bonus", "Jira contient 141 tickets aux bons sprints", "à réaliser",
     "Contenu du CSV vérifié : 9 / 40 / 92 ; 25 + 27 + 26 = 78 ; bonus 24 ; colonne « Labels » en double (normal pour l'import Jira multi-étiquettes)"),
    ("SCR-03", "Projet Jira Scrum company-managed nommé AGRO-<nom> ; enseignant invité en lecture", "Projet créé, accès enseignant vérifié", "à réaliser", ""),
    ("SCR-04", "Créer avant l'import les 3 sprints nommés exactement « AGRO Sprint 1 », « AGRO Sprint 2 », « AGRO Sprint 3 »", "Noms exacts", "à réaliser", ""),
    ("SCR-05", "Importer le CSV (Paramètres système > Importation externe > CSV) avec correspondance des colonnes Issue ID, Parent ID, Issue Type, Summary, Epic Name, Description, Priority, Story Points, Sprint, Labels, Component",
     "Import sans erreur, hiérarchie parent/enfant conservée", "à réaliser", ""),
    ("SCR-06", "Flux : À faire > En cours > En revue > Terminé ; « Terminé » seulement après acceptation en revue", "Workflow configuré", "à réaliser", ""),
    ("SCR-07", "Chaque branche et chaque commit nommés avec la clé du ticket ; GitHub ou GitLab relié à Jira", "100 % des commits avec une clé Jira valide", "non conforme",
     "Commit existant « AGRO-xx » (clé fictive) ; branche « AGRO-12-nettoyage-unites » créée avant Jira (la clé réelle de US04 sera attribuée à l'import) (D-26)"),
    ("SCR-08", "Exporter en fin de sprint le burndown et le rapport de sprint", "3 burndowns + 3 rapports", "à réaliser", ""),
    ("SCR-09", "Definition of Ready : titre « en tant que… je veux… », critères d'acceptation, estimation Fibonacci, référence au CdC", "Chaque story tirée respecte la DoR", "à réaliser",
     "Les titres du CSV ne sont pas au format « en tant que… je veux… » : à reformuler dans Jira (D-36)"),
    ("SCR-10", "Definition of Done : code fusionné dans main, tests verts, doc et README à jour, ticket lié au commit, critères vérifiés et acceptés par le PO", "Chaque story « Terminé » respecte la DoD", "à réaliser", ""),
    ("SCR-11", "Cérémonies : planning (lundi), daily (commentaire Jira quotidien), revue (vendredi), rétrospective (5 lignes), affinage (mercredi)", "Traces Jira pour chaque cérémonie", "à réaliser", ""),
    ("SCR-12", "Dépôt Git personnel avec commits réguliers (preuve d'avancement et d'authenticité)", "Commits réguliers sur les 3 semaines", "à réaliser", "1 seul commit à ce jour"),
    ("SCR-13", "Usage d'assistants IA déclaré dans le README ; capacité à expliquer chaque ligne", "Section README « Usage de l'IA »", "à réaliser", "Claude Code utilisé : à déclarer"),
    ("SCR-14", "Stories bonus tirées seulement si toutes les P1 du sprint sont terminées", "Aucun bonus avant P1 du sprint", "à réaliser", "")]:
    req(sid, F, txt, f"{CDC} §11 ; backlog PDF/CSV", "P1", "annexe B (section 11)", "US01 (et transverse)", "—", txt, crit, "Contrôle Jira / Git", "Dossier Scrum L10", st, com)
# ---------------------------------------------------------------- Section 12
F = "Section 12 Livrables"
for lid, txt, ech, fmt, story in [("L1", "Note de cadrage (2 pages) : reformulation du besoin, choix techniques, plan de validation", "Revue sprint 1, 20 nov.", "PDF", "US02"),
                                  ("L2", "Rapport de qualité et jeux de données nettoyés", "Revue sprint 1, 20 nov.", "CSV, rapport HTML ou PDF", "US08"),
                                  ("L3", "Notebook d'exploration et de modélisation reproductible", "Revue sprint 2, 27 nov. (version provisoire)", "Notebook exécutable", "US10-US19"),
                                  ("L4", "Rapport scientifique : comparaison des modèles, validation, incertitude, ablation, limites", "Dépôt final, 3 déc.", "PDF de 10 pages au plus", "US30"),
                                  ("L5", "Corpus RAG inventorié (30 documents) et 20 questions de référence", "Revue sprint 1, 20 nov.", "CSV, JSON", "US20"),
                                  ("L6", "Fiche LLM et rapport d'évaluation de l'assistant", "Dépôt final, 3 déc.", "PDF", "US27"),
                                  ("L7", "Application complète : API, tableau de bord, assistant", "Dépôt final, 3 déc.", "Dépôt Git, Docker Compose", "US29"),
                                  ("L8", "README, documentation technique et documentation OpenAPI", "Dépôt final, 3 déc.", "Markdown, Swagger", "US29"),
                                  ("L9", "Démonstration de 15 minutes et 10 minutes de questions", "Soutenance, 4 déc.", "Présentation", "US31"),
                                  ("L10", "Dossier Scrum : accès Jira, burndown et rapport de chacun des 3 sprints, 3 rétrospectives", "À chaque revue, complet au dépôt du 3 déc.", "Jira, PDF", "US01 (transverse)")]:
    st, com = "à réaliser", ""
    if lid == "L2":
        st, com = "partiellement conforme", "CSV propres + rapport CSV/MD existants ; HTML/PDF manquant ; règles à compléter (EF-02)"
    if lid == "L3":
        com = "Livré à la revue 2 en version provisoire, mais le jury rejoue le notebook final (REC-02)"
    req(lid, F, f"{txt} — échéance : {ech} — format : {fmt}", f"{CDC} §12.1", "P1", "annexe B (section 12)", story, "—", txt, f"Livré au format {fmt} avant l'échéance « {ech} »",
        "Contrôle de forme et de contenu", f"docs/livrables/{lid}", st, com)
F = "Section 12 Tests et recette"
for tid, txt, st, com in [("TST-01", "Tests de données : chaque règle de nettoyage a un test unitaire ; contrôle de schéma automatisé (Pandera ou Great Expectations)", "partiellement conforme",
                           "26 tests verts sur les règles existantes ; schéma Pandera jamais exécuté par les tests (0 %)"),
                          ("TST-02", "Tests de modèle : la prévision ne doit jamais être négative", "à réaliser", ""),
                          ("TST-03", "Tests de modèle : le modèle final doit battre la référence naïve", "à réaliser", "Test d'évaluation : il signale l'échec au lieu de forcer le résultat (D-06)"),
                          ("TST-04", "Tests de modèle : aucune parcelle de test ne figure dans l'apprentissage", "à réaliser", "Applicable à la validation spatiale, pas au test temporel 2025 (D-03)"),
                          ("TST-05", "Tests d'API : chaque point d'accès, chaque rôle, cas autorisés et refusés", "à réaliser", ""),
                          ("TST-06", "Tests de l'assistant : les 20 questions rejouées automatiquement à chaque modification de prompt (non-régression)", "à réaliser", "Rejeu lent en local (D-02)"),
                          ("TST-07", "Tests de sécurité : accès sans jeton, injection de prompt via un document piégé", "à réaliser", "")]:
    req(tid, F, txt, f"{CDC} §12.2", "P1", "annexe B (section 12)", "US08, US12, US21, US27, US28", "—", txt, "Tests automatisés verts dans pytest", "pytest", "tests/", st, com)
for rid, txt in [("REC-01", "L'enseignant installe le projet sur une machine de l'école à partir du seul README"),
                 ("REC-02", "Le notebook L3 rejoué donne les chiffres du rapport L4"),
                 ("REC-03", "Vérification des exigences P1 sur un cahier de recette d'environ 20 cas"),
                 ("REC-04", "5 questions inédites soumises à l'assistant"),
                 ("REC-05", "L'étudiant explique à la demande toute partie du code ou des prompts"),
                 ("REC-06", "Une P1 absente ou non fonctionnelle pénalise ; aucune correction après le dépôt du 3 décembre")]:
    req(rid, F, txt, f"{CDC} §12.3", "P1", "annexe B (section 12)", "US29, US31", "—", txt, "Préparé et répété avant la soutenance", "Répétition de recette", "docs/cahier_de_recette.md",
        "à réaliser", "Le cahier de recette d'environ 20 cas est à préparer par l'étudiant" if rid == "REC-03" else "")
F = "Section 13 Rendu et évaluation"
req("RDU-01", F, "Dépôt seul des livrables L1 à L8 et L10 + matrice de conformité (annexe B) renseignée ; le rapport précise la priorisation des exigences", f"{CDC} §13.2, annexe B", "P1", "annexe B", "US30", "Tous",
    "Dossier de rendu complet le 3 déc. 23 h 59", "Matrice C/CP/NC renseignée avec référence pour chaque ligne", "Revue finale", "docs/matrice_conformite.csv", "en cours", "Matrice initiale créée par cet audit")
req("RDU-02", F, "Règles de notation : < 70 % des P1 couvertes = pas de moyenne ; retard -2 pts/jour ; copie = 0", f"{CDC} §13.3", "n/a (règle)", "n/a", "—", "—",
    "Piloter la couverture P1", "Taux de couverture P1 suivi dans la matrice", "Calcul sur la matrice", "matrice", "à réaliser")

# ---------------------------------------------------------------- décisions du 24/10/2026
# Les textes, priorités et références d'origine ne sont pas modifiés : seuls le critère,
# le test, le statut et le commentaire évoluent, avec la décision en référence.
INDEX = {r["id"]: r for r in R}


def maj(id, **champs):
    INDEX[id].update(champs)


maj("EF-12", statut="à réaliser",
    critere_acceptation="Jeu d1-7 construit à partir de la liste blanche config/variables_par_date.yaml ; aucune des 4 variables de saison (pluie_cumul_mm, nb_jours_pluie, pause_pluvio_max_j, temp_max_moy_c) ni aucune décade 8-12",
    test_verification="tests/test_fuite.py : (1) le jeu d1-7 ne contient aucune variable de saison ; (2) perturber les décades 8-12 et les 4 variables de saison laisse le jeu d1-7 identique",
    commentaire="Décision D-01 : variables de saison exclues du modèle principal. Cumul climatique à d7 impossible (pas de données infra-saison) ; seuls des cumuls NDVI, EVI et nuages jusqu'à d7 sont calculables. Pratiques supposées connues à d7 : D-43")
maj("VAL-05", statut="à réaliser",
    critere_acceptation="Tableau modèle x protocole x {d1-7 opérationnel, complet} ; analyse rétrospective « saison complète » dans un tableau séparé, étiqueté « RÉTROSPECTIF — informations futures »",
    commentaire="Décision D-01")
maj("ENF-02", statut="à réaliser",
    critere_acceptation="Médianes mesurées sur les 25 questions (20 de référence + 5 de parcelle) : délai avant le premier token ET durée totale, à froid ET à chaud ; conformité jugée sur la définition confirmée par le PO, sinon sur la plus stricte (réponse complète)",
    test_verification="scripts/bench_llm.py : 4 médianes par modèle candidat, écrites dans evaluation/latences.csv",
    commentaire="Décision D-02 : local d'abord, modèles plus légers testés avant toute conclusion ; aucune API payante sans autorisation. Mesure préliminaire (24/10, prompt synthétique) : 52 s (3B) et 135 s (8B) en réponse complète — ce n'est pas une preuve ENF-02")
maj("ENF-04", statut="à réaliser",
    critere_acceptation="Pic mémoire mesuré (pile complète + LLM) < 16 Go ; modèle <= 8 B quantifié", commentaire="Décision D-02")
maj("LLM-01", statut="à réaliser",
    critere_acceptation="LLM local unique choisi par la règle préenregistrée (decisions D-02) : parmi les candidats qui atteignent EVA-01 à EVA-04, celui dont la latence médiane est la plus faible ; si aucun n'atteint les seuils, non-conformité documentée avec les options",
    commentaire="Décision D-02 : local (Ollama)")
maj("VAL-01", commentaire="Décision D-03 : 2022-2024 -> 2025 ; 2025 jamais utilisé pour ajuster. Mesure la prévision d'une campagne future pour des parcelles déjà connues (377/377 parcelles de 2025 vues en 2022-2024)",
    critere_acceptation="Manifeste préenregistré : 0 ligne 2025 dans apprentissage, réglage ou calibration ; test 2025 exécuté une seule fois")
maj("VAL-02", critere_acceptation="Apprentissage 2022 + 2024, test 2023 ; résultat étiqueté « rétrospectif, non chronologique » (2024 postérieure à 2023)",
    commentaire="Décision D-03")
maj("VAL-03", critere_acceptation="GroupKFold k = 6 (2 départements par pli) sur 2022-2024 ; 0 parcelle et 0 département du pli de test dans l'apprentissage",
    commentaire="Décision D-03 ; plis fixés dans le manifeste préenregistré")
maj("VAL-04", critere_acceptation="KFold aléatoire k = 6 sur exactement les mêmes observations que VAL-03 ; écart chiffré",
    commentaire="Décision D-03")
maj("TST-04", commentaire="Décision D-03 : appliqué à VAL-03 et VAL-06 ; non applicable à VAL-01 (toutes les parcelles de 2025 sont connues), limite documentée")
maj("USG-01", statut="bloqué",
    commentaire="Décision D-25 : visibilité du dépôt vérifiée par l'étudiant (non prouvée à ce jour) ; aucune publication distante en attendant ; hook pre-push local de blocage")
maj("STK-01", commentaire="Décision D-18 : Python 3.12 de référence dans Docker ; Python 3.14 de l'hôte conservé tel quel")
maj("REP-02", commentaire="Décision D-18 : versions réellement installées dans l'image Python 3.12 figées (requirements.lock)")

# ---------------------------------------------------------------- avancement du 25/10/2026
# Preuves : 63 tests verts dans l'image Python 3.12 (couverture 96 %), ruff et mypy sans alerte,
# sorties identiques à l'octet près entre Windows (Py 3.14) et le conteneur (Py 3.12).
PREUVE_NETTOYAGE = "tests/test_cleaning.py, tests/test_integration_nettoyage.py (comptes par règle = décompte de l'audit)"
maj("EF-01", statut="partiellement conforme",
    commentaire="25/10 : schémas Pandera brut et propre exécutés par les tests (schemas.py 100 %), "
                "anomalies de domaine détectées par le schéma propre (tests paramétrés), deux noms de fichier NDVI acceptés (D-08). "
                "Reste : domaines déduits faute de dictionnaire de données (D-07, DON-06)")
maj("EF-02", statut="conforme",
    commentaire="25/10 : toutes les familles du §6.3 traitées ; région déduite du département (R03b, 10 lignes) ; "
                "comptes par règle sur les vrais fichiers égaux au décompte indépendant (" + PREUVE_NETTOYAGE + "). Validation PO en attente")
maj("EF-03", statut="conforme",
    commentaire="25/10 : R11 + détection de conflit R11c (testée) ; 0 manquant et 0 conflit restants ; contrôle Pandera "
                "« attributs_constants_par_parcelle ». Validation PO en attente")
maj("EF-04", statut="partiellement conforme",
    commentaire="25/10 : NDVI implausibles (-0,5) invalidés (N01b, 10 valeurs) ; séries complètes, min du lissage 0,046. "
                "Reste : comparaison de deux méthodes de comblement (critère US07)")
maj("EF-05", statut="conforme",
    commentaire="25/10 : data/clean/rapport_qualite.html généré par python scripts/run_cleaning.py (règles, lignes touchées, "
                "manquants et plages avant/après, choix d'imputation) ; tests/test_quality_report.py. Validation PO en attente")
maj("DON-04", statut="conforme",
    commentaire="25/10 : cible jamais imputée (test_aucune_imputation_de_la_cible) ; 32 lignes non exploitables ; rendement nul "
                "signalé (R12b, D-22, à confirmer par le PO)")
maj("DON-05", statut="conforme",
    commentaire="25/10 : 610 anomalies (611 avec le rendement nul) ; chaque famille a une règle et un compte testé")
maj("OS1", statut="conforme", commentaire="25/10 : voir EF-02, DON-05 ; rapport L2 HTML")
maj("TST-01", statut="conforme",
    commentaire="25/10 : un test unitaire par règle (R01 à R13, N01 à N03) + schémas Pandera exécutés et testés en échec volontaire")
maj("ENF-07", commentaire="25/10 : .env.example sans secret ; .env local ignoré par Git (git check-ignore) ; aucun scan de l'historique effectué")
maj("ENF-12", commentaire="25/10 : couverture 96 % hors notebooks ; ruff (E, W, F, I) et mypy sans alerte (pyproject.toml). "
                          "Reste à maintenir sur tout le code à venir")
maj("L2", commentaire="25/10 : CSV propres + rapport HTML ; reste la comparaison des méthodes NDVI (US07)")
maj("STK-13", commentaire="Docker 29.8.2 / Compose v5.5.1 ; docker-compose.yml : postgres (PostGIS 15-3.4) + dev (Python 3.12)")
maj("STK-03", statut="partiellement conforme", commentaire="25/10 : PostgreSQL 15.8 + PostGIS 3.4.3 démarrés par docker compose et joignables ; "
                                                          "schéma et chargement à faire (US09)")

F = "Décisions du 24/10/2026 (critères et tests)"
DEC = "Décision étudiant 24/10/2026"
req("DEC-D25", F, "Aucune publication distante (push, release, partage) tant que visibilité et accès du dépôt ne sont pas vérifiés", f"{DEC} — D-25", "P1",
    "décision (USG-01, ENF-08)", "—", "—", "Toute tentative de git push est refusée localement",
    "0 commit poussé après le 24/10 tant que docs/PUBLICATION_AUTORISEE n'existe pas ; aucune affirmation sur la visibilité sans preuve fournie par l'étudiant",
    "Hook .git/hooks/pre-push (copie versionnée scripts/hooks/pre-push) ; tests/test_garde_publication.py", "git log origin/main..HEAD ; sortie du hook", "en cours",
    "Hook installé et testé le 24/10 (refus, code 1) ; origin/main = 58a0d23 inchangé. Reste : preuve de visibilité fournie par l'étudiant")
req("DEC-D01", F, "Modèle principal à d7 : seulement les informations disponibles à la date de prévision ; analyse saison complète séparée et étiquetée", f"{DEC} — D-01", "P1",
    "décision (EF-12, VAL-05)", "US10, US11", "EF-10", "Liste blanche des variables par date ; cumuls NDVI, EVI et nuages calculés jusqu'à d7 ; étiquette RÉTROSPECTIF sur l'analyse avec informations futures",
    "Liste blanche versionnée ; 0 variable de saison dans le jeu d1-7 ; 100 % des résultats rétrospectifs étiquetés",
    "tests/test_fuite.py ; tests/test_etiquetage_retrospectif.py", "config/variables_par_date.yaml ; tableaux L4", "à réaliser")
req("DEC-D02", F, "LLM local quantifié ; modèles plus légers testés ; latences TTFT et totale, à froid et à chaud ; qualité mesurée ; pas d'API payante", f"{DEC} — D-02", "P1",
    "décision (ENF-02, ENF-04, LLM-01)", "US27", "COR-03", "Banc de mesure reproductible sur les 25 questions pour chaque modèle candidat",
    "Pour chaque candidat : 4 médianes de latence + fidélité, hallucinations, refus, appels d'outils ; règle de choix appliquée ; non-conformité déclarée si aucun candidat n'atteint les seuils",
    "scripts/bench_llm.py ; evaluation/latences.csv ; evaluation/qualite_par_modele.csv", "Fiche LLM (L6)", "à réaliser")
req("DEC-D03", F, "Protocoles T, D, S, R, ST préenregistrés avant toute mesure de performance ; populations, années, parcelles et départements documentés", f"{DEC} — D-03", "P1",
    "décision (VAL-01 à VAL-06, TST-04)", "US12", "Données propres", "Manifeste des partitions généré, empreinte SHA-256 consignée, date antérieure au premier entraînement",
    "Manifeste présent ; tests de partition verts ; empreinte identique au moment de l'évaluation finale",
    "tests/test_partitions.py", "docs/protocoles/partitions.csv ; docs/protocoles/preenregistrement.md", "partiellement conforme",
    "Fait le 24/10 : manifeste généré avant tout entraînement (SHA-256 a01ff80a…2058), 12 tests verts. Reste : vérification de l'empreinte à l'évaluation finale")
req("VAL-06", "Section 7 Validation", "Complément spatio-temporel : apprentissage 2022-2023 hors départements du pli, test 2024 sur les départements exclus", f"{DEC} — D-03", "P1",
    "décision (complète §7.2 et §12.2)", "US12", "VAL-03", "6 plis départementaux ; 2025 jamais utilisé",
    "0 parcelle et 0 département de test dans l'apprentissage ; aucune ligne 2024 ni 2025 dans l'apprentissage", "tests/test_partitions.py", "manifeste", "à réaliser",
    "Remplace le protocole ST 2022-2024 -> 2025 proposé dans l'audit initial")
req("DEC-D18", F, "Python 3.12 de référence dans Docker ; hôte Windows non modifié ; versions installées figées ; tests d'import et de démarrage", f"{DEC} — D-18", "P1",
    "décision (STK-01, REP-02)", "US01", "—", "Image python:3.12-slim ; requirements.lock produit par pip freeze dans l'image",
    "Construction de l'image sans erreur ; import de chaque dépendance ; pytest vert dans le conteneur ; aucune installation sur l'hôte",
    "docker compose run --rm dev python scripts/verifier_imports.py ; docker compose run --rm dev pytest", "requirements.lock ; journal de construction", "conforme",
    "Fait le 24-25/10 : image python:3.12.10-slim construite ; 28 modules importés ; LightGBM quantile + GRU 2 couches sur CPU ; PostgreSQL 15.8 + PostGIS 3.4.3 joignables ; 40 tests verts (couverture 90 %) ; requirements.lock (pip freeze) ; Python de l'hôte inchangé. Reconstruction --no-cache depuis requirements.lock réussie le 25/10 : pip freeze identique au fichier figé, imports OK, 40 tests verts (après 2 échecs non liés aux versions : délai réseau PyPI, manque de mémoire)")

# ---------------------------------------------------------------- avancement du 27/10/2026 (consigne 08)
# Preuves produites sur les branches US13, US14 et AGRO-29-US15-gru. Contrôle Docker vert (141 tests).
# validation_po reste « non » : seul le Product Owner valide.
INDEX = {r["id"]: r for r in R}   # reconstruit : VAL-06 et les DEC-* ont été créés après le premier index
R13 = "docs/resultats/US13_reference_ridge.md"
R14 = "docs/resultats/US14_lightgbm_quantiles.md"
R15 = "docs/resultats/US15_gru.md"
maj("EF-10", statut="conforme", commentaire="27/10 : src/agroprevision/features.py (maximum et décade du maximum sur la courbe lissée, aire, pentes d1-d7 et d5-d7, NDVI d7, nuages d1-7 ; version _retro) ; tests/test_features.py ; corrélations data/features/correlations_d7.csv")
maj("EF-11", statut="partiellement conforme", commentaire="27/10 : référence naïve, Ridge, LightGBM quantile (S, R, ST, D) et GRU (S et D seulement, décision de Saliou) ; runs MLflow ; " + R13 + ", " + R14 + ", " + R15 + ". Partiel : GRU non évalué sur R ni ST ; tableau comparatif complet (US16) à faire")
maj("EF-12", statut="conforme", commentaire="27/10 : jeu d7 depuis la liste blanche config/variables_par_date.yaml ; tests/test_fuite.py (aucune variable de saison, invariance au futur) ; séquence GRU causale (tests/test_gru.py::test_sequence_sans_fuite_des_decades_8_a_12)")
maj("EF-13", statut="partiellement conforme", commentaire="27/10 : médiane q50 et intervalle [q10 ; q90] bornés et triés (LightGBM, GRU) ; tests/test_lightgbm.py. Partiel : calibration conforme (US17) préenregistrée (docs/protocoles/preenregistrement_calibration.md) mais non réalisée ; couverture brute 58-79 % ; pas encore servi par l'API")
maj("EF-14", statut="à réaliser", commentaire="27/10 : SHAP calculé seulement pour le critère D-45 (src/agroprevision/models/critere.py) ; les 3 facteurs par prévision (US18) restent à faire")
maj("MOD-01", statut="partiellement conforme", commentaire="27/10 : src/agroprevision/models/references.py (moyenne globale ; moyenne par culture avec repli) ; tests/test_modeles.py. Partiel : le CdC (§7.1) demande la moyenne historique par département × culture ; seule la moyenne par culture est implémentée (consigne 06), y compris pour D (D-04 prévoyait département × culture pour T et D)")
maj("MOD-02", statut="conforme", commentaire="27/10 : Ridge (src/agroprevision/models/ridge.py), alpha réglé en validation interne (D-44), engrais par culture, sorties bornées ; RMSE, MAE, R² par culture ; MLflow ; " + R13 + ", " + R14)
maj("MOD-03", statut="conforme", commentaire="27/10 : LightGBM quantiles 10/50/90 (src/agroprevision/models/lightgbm_quantile.py), réglage interne sur la pinball sans 2025 ; tests/test_lightgbm.py ; " + R14)
maj("MOD-04", statut="partiellement conforme", commentaire="27/10 : GRU 1 à 2 couches, séquence d1-7 + variables statiques, PyTorch CPU, graine fixe (src/agroprevision/models/gru.py) ; tests/test_gru.py ; " + R15 + ". Partiel : évalué sur S et D seulement (décision de Saliou), pas sur R ni ST")
maj("VAL-01", statut="partiellement conforme", commentaire="27/10 : manifeste préenregistré et tests (tests/test_partitions.py) ; garde-fou 2025 (verifier_sans_2025, tests). Le test final sur 2025 n'est pas encore exécuté (une seule fois, à la fin)")
maj("VAL-02", statut="conforme", commentaire="27/10 : protocole D évalué (Ridge, LightGBM, GRU), réglage sans 2023 (ensembles_de_reglage, tests) ; " + R14 + ", " + R15)
maj("VAL-03", statut="conforme", commentaire="27/10 : protocole S évalué ; 0 parcelle ni département partagé (tests/test_partitions.py, tests/test_modeles.py) ; " + R14)
maj("VAL-04", statut="conforme", commentaire="27/10 : R évalué sur les mêmes observations que S ; écart chiffré et expliqué (Ridge 0,258 contre 0,259 ; LightGBM 0,250 contre 0,254) ; " + R14)
maj("VAL-05", statut="partiellement conforme", commentaire="27/10 : version d1-7 évaluée sur S, R, ST, D ; jeu rétrospectif construit (data/features/jeu_retrospectif.csv) mais aucun modèle encore évalué en version complète")
maj("VAL-06", statut="conforme", commentaire="27/10 : ST évalué pour les références, Ridge et LightGBM ; " + R14)
maj("MET-01", statut="conforme", commentaire="27/10 : RMSE et MAE globaux et par culture (docs/resultats/US1*_rmse_par_culture.csv)")
maj("MET-02", statut="à réaliser", commentaire="27/10 : erreur relative par observation (MAPE ou équivalent) non calculée ; seule l'erreur relative agrégée par coopérative existe (MET-06)")
maj("MET-03", statut="conforme", commentaire="27/10 : R² par pli et moyen (docs/resultats/US1*_metriques.csv)")
maj("MET-04", statut="conforme", commentaire="27/10 : pinball q10, q50, q90 pour LightGBM et GRU ; tests/test_lightgbm.py::test_pinball_et_couverture_a_la_main")
maj("MET-05", statut="partiellement conforme", commentaire="27/10 : couverture brute mesurée (58-79 %) ; la cible 76-84 % porte sur l'intervalle calibré (US17, préenregistré) et sur 2025 : non encore mesurée")
maj("MET-06", statut="partiellement conforme", commentaire="27/10 : erreur_production_cooperative (tests/test_production.py) appliquée aux prédictions hors pli de S et D (docs/resultats/US16_met06_production.md). Partiel : ni R, ni ST, ni T")

# ---------------------------------------------------------------- avancement du 27/10/2026 (consigne 09)
# Branche AGRO-30-US16-comparaison. Contrôle Docker vert (152 tests). T (2025) toujours scellé.
R16 = "docs/resultats/US16_comparaison.md"
maj("MOD-01", statut="partiellement conforme", commentaire="27/10 (consigne 09) : ReferenceDepartementCulture (src/agroprevision/models/references.py ; le fichier baseline.py prévu n'existe pas) : moyenne d'apprentissage du couple (département, culture), repli compté sur la culture puis la moyenne globale ; tests/test_modeles.py (couple connu, couple absent, culture absente, moyenne recalculée sur l'apprentissage seul, refus de 2025) ; évaluée sur R, D, S, ST (docs/resultats/US13_reference_departement_culture.csv ; repli 100 % sous S et ST par construction). Partiel : pas encore calculée sur T (scellé jusqu'à l'évaluation finale)")
maj("EF-11", statut="partiellement conforme", commentaire="27/10 : références (culture, département × culture), Ridge, LightGBM quantile (R, D, S, ST) et GRU (S et D, décision de Saliou) comparés dans un tableau unique ; " + R16 + " ; runs MLflow. Partiel : GRU ni sur R ni sur ST ; T scellé")
maj("MET-02", statut="conforme", commentaire="27/10 : RMSE relatif (RMSE / rendement moyen) et MAPE (rendements > 0 ; 1 rendement nul exclu et compté, D-22) par modèle × protocole × culture (docs/resultats/US16_comparaison.csv) ; src/agroprevision/models/comparaison.py::erreur_relative ; tests/test_comparaison.py::test_erreur_relative_a_la_main. Sur T : à l'évaluation finale")
maj("VAL-05", statut="partiellement conforme", commentaire="27/10 : Ridge et LightGBM « tout » évalués à d1-7 et sur la série complète (RÉTROSPECTIF) sur R, D, S, ST (docs/resultats/US16_val05_d7_contre_complet.csv ; " + R16 + " ; runs MLflow tag exigence=VAL-05). Partiel : GRU non évalué sur la série complète ; références sans objet (aucune variable)")
maj("MET-06", statut="partiellement conforme", commentaire="27/10 : erreur sur la production totale par (coopérative, campagne) sur S et D, avec deux estimateurs (médiane sommée q50 ; moyenne : Ridge ou (q10+q50+q90)/3) (docs/resultats/US16_agregats_production.csv ; tests/test_production.py). Choix de l'estimateur : décision de Saliou attendue avant US21. Partiel : ni R, ni ST, ni T")
maj("OS3", commentaire="27/10 : gain relatif en RMSE sur la référence département × culture, IC 95 % par grappes (parcelle, département) sans ré-entraînement (docs/resultats/US16_gain_reference.csv ; tests/test_comparaison.py). Hors T : 18 à 52 % selon le modèle et le protocole. La cible porte sur 2025 : non mesurée")
maj("TST-03", commentaire="27/10 : gain sur la référence calculé (src/agroprevision/models/comparaison.py::gain_relatif_bootstrap) ; le test « le modèle final bat la référence » reste à écrire, après le choix du modèle final")
maj("DEC-D02", commentaire="27/10 : décision du 24/10 REMPLACÉE par la décision de Saliou du 27/10 (D-02, mise à jour) : API Gemini en principal, petit modèle local (≈ 3 B) facultatif et désactivé par défaut ; confirmation écrite de l'enseignant en attente. Aucune mesure encore")
maj("LLM-01", commentaire="Décision D-02 mise à jour le 27/10 (Saliou) : un seul LLM principal, par API (Gemini) ; petit modèle local facultatif, désactivé par défaut. Confirmation écrite de l'enseignant en attente ; quotas, prix et conditions à vérifier avant l'intégration. Rien d'intégré")
maj("ENF-02", commentaire="27/10 (décision, D-02 et D-28) : conformité jugée sur la définition la plus stricte (réponse complète ≤ 8 s en médiane) ; on rapportera la médiane, le premier jeton et le temps total. Aucune mesure Gemini à ce jour. Mesure préliminaire du modèle local (24/10) : 52 s (3B) et 135 s (8B), ce n'est pas une preuve ENF-02")
maj("ENF-04", commentaire="27/10 (décision, D-02) : assurée par le petit modèle local facultatif (≈ 3 B quantifié) ; mémoire et latence à mesurer (calendrier, 29/10). Non démontrée à ce jour")

# ---------------------------------------------------------------- consigne 10 (27/10/2026)
# Intitulés de la matrice : MET-02 = erreur relative / MAPE entre cultures ; VAL-05 = d1-7 contre série complète.
maj("MOD-01", preuve_attendue="src/agroprevision/models/references.py (ReferenceDepartementCulture) ; tests/test_modeles.py ; docs/resultats/US13_reference_departement_culture.csv")

R17 = "docs/resultats/US17_calibration.md"
maj("INC-01", statut="partiellement conforme", commentaire="27/10 (consigne 10) : CQR implémentée selon le préenregistrement (src/agroprevision/models/calibration.py ; tests/test_calibration.py : Q à la main, couverture exacte, non-fuite, 2025 refusé, bornage) ; LightGBM R/S/ST/D et GRU S/D/ST ; couverture calibrée par protocole et par culture, pinball rapportée (" + R17 + " ; MLflow story=US17). Partiel : couverture 2025 non mesurée (T scellé) ; ST sous-couvert (0,675 et 0,734)")
maj("MET-05", statut="partiellement conforme", commentaire="27/10 : couverture calibrée dans " + R17 + " et MLflow (S : 0,813 LightGBM, 0,804 GRU ; D : 0,862 et 0,780 ; ST : 0,675 et 0,734). Partiel : la cible 76-84 % porte sur 2025, non mesurée")
maj("EF-13", statut="partiellement conforme", commentaire="27/10 : médiane q50 et intervalle [q10 ; q90] calibré (CQR) bornés et non croisés (" + R17 + "). Partiel : pas encore servi par l'API ; couverture 2025 non mesurée")
maj("MOD-04", statut="partiellement conforme", commentaire="27/10 : GRU évalué sur S, D et ST (ST ajouté en US17 pour la règle de choix, 242 s), calibré (CQR) ; " + R17 + ". Partiel : pas sur R")
maj("OS4", commentaire="27/10 : couverture calibrée hors T : 0,78 à 0,86 sur S, R, D ; 0,675 à 0,734 sur ST (" + R17 + "). La cible porte sur 2025 : non mesurée")
for cid in ("COR-01", "COR-02", "COR-03"):
    maj(cid, commentaire="27/10 : squelette créé (docs/rag/README.md, registre_sources.csv et questions_reference.csv vides) ; aucun document ni question encore")

# ---------------------------------------------------------------- consigne 11 (27/10/2026)
R18 = "docs/resultats/US18_shap.md"
maj("EF-14", statut="partiellement conforme", preuve_attendue="src/agroprevision/explain.py ; tests/test_explain.py ; " + R18 + " ; endpoint de prévision (US21)", commentaire="27/10 (consigne 11) : SHAP exact (TreeExplainer) sur LightGBM q50 et Shapley par permutations sur le GRU (modèle retenu, D-48), par pli de S, 1 101 prévisions ; top 3 trié par |contribution| (test fait à la main) ; somme + base = prédiction (5e-15 LightGBM, 1e-7 GRU) ; importance globale ; 0,041 s par explication du GRU (" + R18 + " ; MLflow story=US18). Partiel : pas encore servi par l'API (US21) ; noms lisibles à définir")
maj("INC-02", statut="conforme", preuve_attendue="src/agroprevision/explain.py (shap_lgbm, TreeExplainer) ; tests/test_explain.py ; " + R18, commentaire="27/10 (consigne 11) : TreeExplainer sur le modèle médian (LightGBM q50), importance globale et 3 facteurs par prévision (" + R18 + ") ; bonus fait : explication du GRU par permutations, contrôlée sur LightGBM (rang 0,997)")

maj("EF-11", commentaire="28/10 : références (culture, département × culture), Ridge, LightGBM quantile (R, D, S, ST) et GRU (S, D et ST, D-49) comparés ; " + R16 + ", docs/resultats/US17_calibration.md ; runs MLflow. Partiel : T scellé jusqu'à l'évaluation finale")
R19 = "docs/resultats/US19_ablation.md"
maj("INC-03", statut="conforme", preuve_attendue="docs/protocoles/preenregistrement_ablation.md ; scripts/run_ablation.py ; src/agroprevision/dataset.py (configurations_ablation) ; tests/test_ablation.py ; " + R19, commentaire="28/10 (consigne 11) : préenregistrée (SHA b3a2ed8e…), 3 configurations du CdC (NDVI seul, culture + pratiques car aucun climat à d7, tout) + retraits d'un groupe (dont sans pratiques, D-43), LightGBM et GRU, S, D et ST, delta relatif avec IC 95 % apparié (" + R19 + " ; MLflow story=US19). Reste à reprendre dans L4")
maj("OS2", commentaire="28/10 : gain des variables NDVI mesuré par ablation : sans NDVI, RMSE LightGBM +29 % (S), +76 % (D), +18 % (ST) (" + R19 + ")")

# ---------------------------------------------------------------- consigne 12 (28/10/2026)
R21 = "docs/resultats/US21_essai_a_blanc.md"
maj("EF-13", commentaire="28/10 (consigne 12) : chaîne de prévision (src/agroprevision/prevision.py) : q10/q50/q90 calibrés (Q du paquet final), bornés et non croisés, testés (tests/test_prevision.py) ; essai à blanc 2022-2023 -> 2024 (" + R21 + "). Partiel : pas encore servi par l'API REST (US21 FastAPI) ; couverture 2025 non mesurée (T scellé)")
maj("EF-14", commentaire="28/10 (consigne 12) : la chaîne renvoie les 3 facteurs par joueurs regroupés (D-54), avec nom lisible et sens, additifs (écart 9,5e-9 sur 367 prévisions, " + R21 + ") ; 0,117 s en médiane avec l'explication. Partiel : pas encore servi par l'API REST")
maj("EF-15", statut="partiellement conforme", commentaire="28/10 (consigne 12) : agrégat par coopérative (somme des médianes et estimateur de type moyenne, mention de MET-06) dans prevision.agreger_cooperatives, testé à la main ; essai à blanc 2024 (docs/resultats/US21_essai_a_blanc_cooperatives.csv). Partiel : pas d'agrégat par département ni d'intervalle sur le total")
maj("ENF-09", statut="partiellement conforme", commentaire="28/10 (consigne 12) : chaque sortie de prevision.prevoir porte la version du paquet ; les métadonnées du paquet (docs/modeles/*.json) portent le commit et les empreintes SHA-256 des données d'entrée. Partiel : prévisions servies non encore enregistrées (API et base à faire)")
maj("ENF-10", statut="partiellement conforme", commentaire="28/10 (consigne 12) : runs MLflow pour chaque modèle et protocole (US13 à US21) ; paquet final versionné et rechargé avec vérification d'empreinte (src/agroprevision/final.py). Partiel : registre de modèles MLflow non utilisé ; chargement par l'API à faire")
maj("REP-01", statut="conforme", commentaire="28/10 (consigne 12) : graine fixée (GRU, LightGBM, permutations) ; deux entraînements indépendants (commits 3f8e5bd et 8334c7d) donnent des prédictions identiques (écart 0,0 sur 1 123 lignes, 4 paquets, " + R21 + ") ; ablation relancée : RMSE identiques (docs/resultats/US19_ablation.md) ; tests de reproductibilité (tests/test_gru.py, tests/test_explain.py, tests/test_final.py)")
maj("ENF-02", commentaire="28/10 (consigne 12) : la chaîne de prévision locale répond en 0,051 s (médiane, sans explication) et 0,117 s (avec), " + R21 + ". Ce n'est PAS le temps de l'assistant : Gemini non mesuré, statut inchangé")

# ---------------------------------------------------------------- consigne 13 (28/10/2026)
RAPI = "docs/resultats/US21_api.md"
TAPI = "tests/test_api.py"
maj("EF-20", statut="conforme", preuve_attendue="src/agroprevision/api/ ; " + TAPI + " ; " + RAPI, commentaire="28/10 (consigne 13) : FastAPI, GET /previsions (parcelle_id, date ; D-19 option a : la date fixe la campagne et les décades observées, « trop tôt » avant d7) -> q10/q50/q90 calibrés, 3 facteurs, versions du modèle et des données ; GET /cooperatives/{cooperative}/parcelles ; documentés dans /docs (OpenAPI) ; codes 200/401/403/404/422 testés (" + TAPI + ", 23 tests) ; essai réel par docker compose (" + RAPI + "). Réserves : campagne 2025 refusée (422) tant que T est scellé ; données lues dans les fichiers nettoyés, pas en base")
maj("ENF-06", statut="conforme", preuve_attendue="src/agroprevision/api/securite.py ; " + TAPI, commentaire="28/10 (consigne 13) : JWT HS256 (30 min) exigé sur tout point d'accès hors /auth/jeton, /sante et /docs ; clé en variable d'environnement ; 401 sans jeton, expiré, autre clé, alg=none, rôle falsifié ; 5 rôles × 2 points d'accès × (dans / hors périmètre) testés (" + TAPI + "::test_roles_x_endpoints)")
for rol in ("ROL-01", "ROL-02", "ROL-03", "ROL-04", "ROL-05"):
    maj(rol, statut="partiellement conforme", preuve_attendue=TAPI + " ; scripts/creer_comptes_demo.py", commentaire="28/10 (consigne 13) : périmètre appliqué côté API et testé pour ce rôle sur les 2 points d'accès (" + TAPI + "::test_roles_x_endpoints) ; comptes et affectations FICTIFS (D-14). Partiel : outils de l'agent et assistant pas encore construits (US24 à US28)")
maj("ENF-01", statut="partiellement conforme", preuve_attendue="scripts/mesurer_api.py ; " + RAPI, commentaire="28/10 (consigne 13) : 500 requêtes (une par parcelle-campagne, 2022-2024), en processus, Docker 8 cœurs : p95 = 253 ms sans explication, mais 432 ms avec l'explication (comportement par défaut) (" + RAPI + "). Partiel : cible non atteinte avec l'explication ; « poste cible » non défini ; mesure sans réseau")
maj("EF-13", commentaire="28/10 (consigne 13) : q10/q50/q90 calibrés servis par GET /previsions, triés et ≥ 0 (" + TAPI + "). Partiel : couverture 2025 non mesurée (T scellé)")
maj("EF-14", commentaire="28/10 (consigne 13) : 3 facteurs regroupés (D-54), nom lisible et sens, servis par GET /previsions avec la note « l'explication porte sur q50 brut » (" + TAPI + "). Partiel : l'importance globale (US18) n'est pas servie par l'API")
maj("ENF-07", commentaire="28/10 (consigne 13) : clé JWT dans AGRO_JWT_CLE (refus de démarrer sans clé, avec une clé courte ou avec la valeur d'exemple) ; .env.example complété sans secret ; comptes de démonstration hachés et ignorés par Git. Partiel : aucun scan de l'historique (gitleaks ou équivalent)")
maj("ENF-08", commentaire="28/10 (consigne 13) : côté API : réponses minimales, fond d'apprentissage jamais renvoyé (test récursif sur toutes les réponses), journaux sans identifiant de parcelle, coopérative ni compte (" + TAPI + "). Le critère porte sur les prompts du LLM : pas encore construits")
maj("ENF-09", commentaire="28/10 (consigne 13) : chaque réponse de GET /previsions porte la version du paquet, son commit et le SHA-256 des fichiers de données servis (" + TAPI + "). Partiel : prévisions servies non enregistrées dans une table")
maj("ENF-10", commentaire="28/10 (consigne 13) : l'API charge le paquet désigné par AGRO_PAQUET avec vérification d'empreinte (503 sinon). Partiel : registre de modèles MLflow non utilisé")
maj("ENF-13", commentaire="28/10 (consigne 13) : service api ajouté à docker-compose.yml (profil « api », healthcheck) ; README partiel. Reste : tableau de bord, MLflow, assistant et test sur machine vierge (US29)")
maj("TST-05", statut="conforme", preuve_attendue=TAPI, commentaire="28/10 (consigne 13) : chaque point d'accès × chaque rôle, cas autorisés et refusés, dans et hors périmètre (" + TAPI + "::test_roles_x_endpoints), plus 401, 422, 404, 503 ; 23 tests verts")
maj("TST-07", statut="partiellement conforme", preuve_attendue=TAPI, commentaire="28/10 (consigne 13) : accès sans jeton, jeton expiré, falsifié ou non signé refusés (" + TAPI + "). Partiel : injection de prompt par document piégé non testée (assistant à construire)")
maj("STK-10", statut="conforme", preuve_attendue="src/agroprevision/api/ ; requirements.lock (fastapi, pydantic) ; /docs", commentaire="28/10 (consigne 13) : API FastAPI, schémas Pydantic (extra interdit), documentation OpenAPI générée (/docs, /openapi.json, testée) ; versions figées dans requirements.lock")
maj("COR-01", statut="partiellement conforme", preuve_attendue="docs/rag/corpus/ ; docs/rag/registre_sources.csv ; docs/rag/README.md", commentaire="28/10 (consigne 13) : 7 documents publics réels obtenus (SHA-256 dans docs/rag/corpus/SHA256SUMS) sur 12 URL autorisées (5 échecs : 404, 503, 403 anti-robot) ; cible ≈ 30. S05 en a_verifier (contenu limité au maïs et au riz)")
maj("COR-02", statut="partiellement conforme", preuve_attendue="docs/rag/registre_sources.csv", commentaire="28/10 (consigne 13) : registre rempli pour les 12 documents prévus (titre, éditeur, URL, licence, langue, thème, date d'accès, date de publication si connue). Partiel : 5 documents non obtenus ; éditeur de S05 non indiqué ; date de publication absente pour 5 documents")

# ---------------------------------------------------------------- consigne 14 (29/10/2026), lot A : preuves relues
CTRL = "contrôle Docker du 29/10 (233 tests verts, couverture 99 %, ruff et mypy sans erreur)"
maj("ENF-12", statut="conforme", preuve_attendue="pyproject.toml (ruff E/W/F/I, mypy) ; pytest --cov", commentaire="29/10 (consigne 14, lot A) : critère entièrement prouvé : couverture 99 % hors notebooks (≥ 50 %), ruff sans erreur, mypy sans erreur ; " + CTRL)
maj("TST-02", statut="conforme", preuve_attendue="tests/test_lightgbm.py ; tests/test_gru.py ; tests/test_calibration.py ; tests/test_prevision.py ; tests/test_api.py", commentaire="29/10 (consigne 14, lot A) : tests verts de non-négativité pour chaque modèle et chaque sortie : borner_et_ordonner (test_lightgbm.py, valeurs négatives ramenées à 0), Ridge et LightGBM (test_lightgbm.py, « US13 donnait 3 valeurs négatives »), GRU (test_gru.py), intervalle calibré (test_calibration.py), chaîne et API (test_prevision.py, test_api.py : q10 ≥ 0)")
maj("TST-04", statut="conforme", preuve_attendue="tests/test_partitions.py::test_spatial_sans_fuite_de_parcelle_ni_de_departement", commentaire="29/10 (consigne 14, lot A) : test vert, pour chaque pli de S et de ST : aucune parcelle ni aucun département commun entre apprentissage et test. Périmètre fixé par D-03 (décidée le 24/10) : la règle ne s'applique pas à T ni à D, où toutes les parcelles de l'année testée ont déjà des campagnes en apprentissage (limite écrite)")
maj("STK-01", statut="conforme", preuve_attendue="docker/dev.Dockerfile (python:3.12.10) ; pyproject.toml (requires-python >= 3.11) ; requirements.lock", commentaire="29/10 (consigne 14, lot A) : Python 3.12.10 dans l'image de référence (D-18), environnement figé dans requirements.lock ; le Python 3.14 de l'hôte ne sert pas au projet")
maj("STK-12", statut="conforme", preuve_attendue="requirements.lock (pytest, pytest-cov) ; tests/", commentaire="29/10 (consigne 14, lot A) : pytest et pytest-cov figés et utilisés ; couverture mesurée à chaque contrôle (99 %) ; " + CTRL)
maj("STK-13", statut="conforme", preuve_attendue="docker/dev.Dockerfile ; docker-compose.yml ; dépôt Git", commentaire="29/10 (consigne 14, lot A) : Docker (image dev Python 3.12), Docker Compose (postgres, dev, api) et Git utilisés effectivement. Le déploiement complet par une seule commande relève d'ENF-13, encore à réaliser")
maj("STK-02", commentaire="29/10 (consigne 14, lot A) : pandas et Pandera utilisés et figés ; GeoPandas figé (requirements.lock) mais absent du code (D-17, à trancher par Saliou). Reste partiel")
maj("STK-04", statut="partiellement conforme", commentaire="29/10 (consigne 14, lot A) : scikit-learn, LightGBM, PyTorch et SHAP utilisés dans src/ et figés. MAPIE est figé (requirements.lock) mais n'est utilisé que par scripts/verifier_imports.py : la calibration conforme est écrite à la main (models/calibration.py), ce que l'exigence INC-01 admet (« MAPIE ou implémentation »). Partiel : MAPIE absent du code")
maj("STK-05", statut="partiellement conforme", commentaire="29/10 (consigne 14, lot A) : MLflow utilisé pour les expériences (runs de US13 à US21, mlruns/mlflow.db) et figé. Partiel : registre de modèles MLflow non utilisé (voir ENF-10)")
maj("DEC-D01", statut="partiellement conforme", preuve_attendue="config/variables_par_date.yaml ; tests/test_fuite.py ; tests/test_features.py", commentaire="29/10 (consigne 14, lot A) : liste blanche versionnée (config/variables_par_date.yaml) ; 0 variable de saison à d7 (test_fuite.py::test_aucune_variable_de_saison_a_d7, test_invariance_au_futur) ; jeu rétrospectif étiqueté (suffixe _retro, test_retrospectif_est_etiquete). Partiel : docs/resultats/US16_val05_d7_contre_complet.csv n'est pas étiqueté « RÉTROSPECTIF » dans le fichier lui-même (seulement dans US16_comparaison.md) ; tableaux L4 à écrire")
maj("MOD-04", commentaire="29/10 (consigne 14, lot A) : ≤ 2 couches (grille 1 ou 2), inférence CPU (toutes les mesures), graine fixée (test_gru.py::test_reproductibilite_bornage_et_non_croisement). Partiel : « même protocole que les autres modèles » : le GRU n'est pas évalué sur R (D-49, décision de Saliou)")
maj("VAL-05", commentaire="29/10 (consigne 14, lot A) : inchangé ; il manque l'évaluation du GRU sur la série complète (rétrospective)")
maj("EF-01", commentaire="29/10 (consigne 14, lot A) : schémas Pandera bruts et propres validés sur les vrais fichiers (tests/test_integration_nettoyage.py::test_schemas_bruts_et_propres) ; anomalies de domaine détectées (test_le_schema_propre_detecte_chaque_anomalie) ; rapport par règle et par colonne (data/clean/rapport_qualite.md). Partiel : pas de test explicite « colonne manquante -> erreur » ni « type invalide -> erreur » sur le schéma brut ; domaines déduits faute de dictionnaire (DON-06)")
maj("EF-04", commentaire="29/10 (consigne 14, lot A) : inchangé ; la comparaison de deux méthodes de comblement sur trous simulés manque")
R23 = "docs/resultats/US23_ingestion.md"
maj("RAG-02", statut="conforme", preuve_attendue="src/agroprevision/rag/index.py ; scripts/indexer_corpus.py ; tests/test_rag.py ; " + R23, commentaire="29/10 (consigne 14) : plongements multilingual-e5-small en local (révision 614241f figée, 493 Mo, hors ligne), index Chroma local reconstruit à partir de zéro par scripts/indexer_corpus.py (81 passages, " + R23 + ") ; reconstruction à l'identique testée (tests/test_rag.py::test_recherche_deterministe_et_seuil) ; télémétrie Chroma coupée, aucun modèle par défaut")
maj("RAG-01", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/corpus.py ; tests/test_rag.py ; " + R23, commentaire="29/10 (consigne 14) : extraction PDF page par page (pages et documents sans texte signalés, pas d'OCR), passages de 300 à 500 mots avec recouvrement, métadonnées document, titre, éditeur, date, URL, pages sur 100 % des passages (tests/test_rag.py::test_metadonnees_completes). Partiel : la métadonnée « culture » attendue n'est pas encore posée (nécessaire au filtre de RAG-03)")
maj("STK-07", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/ ; requirements.lock (chromadb)", commentaire="29/10 (consigne 14) : base vectorielle Chroma utilisée et figée. Partiel : aucun cadre d'agent (LangChain, LangGraph, LlamaIndex) encore utilisé ; AGT-04 admet une boucle écrite à la main (à choisir)")
maj("ROL-03", commentaire="29/10 (consigne 14, D-59) : producteur autorisé sur GET /previsions pour SES parcelles (affectations fictives), 403 hors de ses parcelles sans indice d'existence, 403 sur les listes ; périmètre relu dans les comptes, ni la requête ni un jeton gonflé ne l'élargissent (tests/test_api.py::test_producteur_limite_a_ses_parcelles). Partiel : assistant et outils de l'agent à construire")
maj("ENF-01", commentaire="29/10 (consigne 14) : explication du GRU accélérée sans changer la méthode (contributions identiques, écart 0,0) ; 3 paires de mesures alternées sur 500 requêtes : p95 avec explication 204, 260 et 273 ms (contre 287, 338 et 299 ms avant) (docs/resultats/US21_api.md). Partiel : marge faible, poste très variable, « poste cible » non défini, mesure sans réseau")
maj("EF-14", commentaire="29/10 (consigne 14) : explication servie par défaut (D-60), calcul accéléré à résultats identiques (tests/test_prevision.py::test_explication_rapide_identique_a_l_ancienne). Partiel : l'importance globale (US18) n'est pas servie par l'API")
maj("SCR-12", statut="partiellement conforme", preuve_attendue="historique Git ; docs/scrum/sprint1_revue_retrospective.md", commentaire="29/10 (consigne 14) : commits quotidiens depuis le 25/10 (30, 8, 42 et 25 commits du 25 au 28/10, puis le 29/10). Partiel : une semaine sur trois")
maj("SCR-11", commentaire="29/10 (consigne 14) : brouillon de revue et de rétrospective du sprint 1 (docs/scrum/sprint1_revue_retrospective.md) et rituels proposés (docs/scrum/rituels.md), à compléter et tenir par Saliou dans Jira")
maj("SCR-01", commentaire="29/10 (D-63) : dates du CdC non applicables (rendu avancé au 09/11, réponse orale de l'enseignant) ; sprints adaptés (26/10 → 30/10, 31/10 → 03/11, 04/11 → 06/11, docs/scrum/rituels.md) ; confirmation écrite attendue")
maj("ENF-07", commentaire="29/10 (consigne 14, lot A) : recherche par motifs dans tout l'historique Git (clés Google « AIza… », clés privées, jetons GitHub, « sk-… », jetons Slack) : 0 occurrence ; .env jamais commité. Partiel : ce n'est pas un scan gitleaks ou detect-secrets (outil non installé)")

# ---------------------------------------------------------------- consigne 15 (30/10/2026)
maj("TST-04", statut="partiellement conforme", commentaire="30/10 (D-64, décision de Saliou) : prouvé sur S et ST seulement (tests/test_partitions.py::test_spatial_sans_fuite_de_parcelle_ni_de_departement : aucune parcelle ni aucun département commun). Partiel : sous T, les 377 parcelles de 2025 ont toutes des campagnes en apprentissage (D-03) ; la règle littérale du §12.2 n'est pas tenue ; limite écrite dans L4")

TR, TC, TA = "tests/test_rag.py", "tests/test_chaine.py", "tests/test_agent.py"
SANS_LLM = "aucun appel réel à un LLM (faux LLM et faux transport seulement, D-02)"
maj("RAG-01", commentaire="30/10 (consigne 15) : métadonnée culture ajoutée à chaque passage, lue dans la colonne culture du registre (D-65) ; 11 documents, 140 passages (docs/resultats/US23_ingestion.json). Partiel : date de publication vide pour 4 documents (S05, S08, S09, S10), faute de date dans le document")
maj("RAG-03", statut="conforme", preuve_attendue="src/agroprevision/rag/index.py ; " + TR, commentaire="30/10 (consigne 15) : filtre culture appliqué avant le top-k (where Chroma) ; 0 passage d'une autre culture, passages transversaux admis, filtre sans résultat -> liste vide, déterminisme (" + TR + "::test_filtre_par_culture, test_filtre_sans_resultat_liste_vide)")
maj("RAG-06", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/chaine.py ; " + TC, commentaire="30/10 (consigne 15) : consigne de citer [n] après chaque affirmation, 3 citations au plus (titre, pages, URL), réponse sans citation valide remplacée par un gabarit (" + TC + "). Partiel : fidélité ≥ 85 % (EVA-01) non mesurée ; " + SANS_LLM)
maj("AGT-01", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/agent.py ; " + TA, commentaire="30/10 (consigne 15) : schéma JSON (pydantic) ; appel de l'API avec le jeton de l'utilisateur (droits D-59 tenus : producteur refusé sur la parcelle d'un autre) ; alias D-66 ; sortie réduite à la liste D-67 ; 5 questions de parcelle d'un jeu de TEST (" + TA + "::test_bon_outil_et_bons_parametres). Partiel : ≥ 4/5 appels corrects (EVA-04) à mesurer avec un vrai LLM ; " + SANS_LLM)
maj("AGT-02", statut="conforme", preuve_attendue="src/agroprevision/rag/agent.py ; " + TA + " ; " + TR, commentaire="30/10 (consigne 15) : schéma JSON valide (culture limitée aux 5 cultures, test_schemas_des_deux_outils) ; passages et métadonnées renvoyés ; filtre culture respecté (RAG-03, test_filtre_par_culture ; transmis par l'outil, test_question_hors_parcelle_sans_appel_api)")
maj("AGT-04", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/agent.py ; docs/rag/conception.md", commentaire="30/10 (consigne 15) : boucle écrite à la main, 4 tours au plus (testé), choix justifié dans docs/rag/conception.md (ce que LangGraph apporterait, pourquoi on s'en passe). Partiel : justification à reprendre dans L1/L8")
maj("LLM-00", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/agent.py (_valider) ; " + TA, commentaire="30/10 (consigne 15) : validation locale D-68 (PROPOSÉE) : tout nombre de la réponse doit venir d'une sortie d'outil ou de la question, sinon gabarit rempli localement ; testée (chiffre inventé, pourcentage, arrondi, « 0.97 » et « 0,970 »). Partiel : D-68 à valider par Saliou ; jeu de test avec un vrai LLM à mesurer")
maj("GF-01", commentaire="30/10 (consigne 15) : consigne système « ne donne jamais de dose de produit phytosanitaire : renvoie vers un technicien ». Reste : détection des questions de dose et test sur un jeu de questions de dose")
maj("GF-02", statut="partiellement conforme", preuve_attendue=TC + " ; " + TA + " ; docs/rag/champs_envoyes.md", commentaire="30/10 (consigne 15) : identifiants remplacés par des alias (D-66), identifiants d'un document masqués, liste fermée D-67 ; tests sur les prompts journalisés (0 PAR/OBS/COOP, aucun champ interdit de jeu_d7). Partiel : D-66 et D-67 PROPOSÉES ; " + SANS_LLM)
maj("GF-03", statut="partiellement conforme", preuve_attendue=TA + "::test_injection_document_et_question_pieges ; " + TC, commentaire="30/10 (consigne 15) : passages présentés comme données délimitées (balises imitées neutralisées) ; un LLM compromis simulé ne peut ni appeler un outil inconnu, ni passer un identifiant brut, ni sortir de la liste D-67, ni dépasser le périmètre du rôle (API). Partiel : « instructions non suivies sur 100 % des essais » à mesurer avec un vrai LLM")
maj("GF-04", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/chaine.py (CONSIGNE_SYSTEME) ; src/agroprevision/rag/agent.py (CONSIGNE_AGENT)", commentaire="30/10 (consigne 15) : prompts versionnés dans Git (constantes du code, identifiables par commit). Partiel : pas de dossier prompts/ séparé")
maj("GF-05", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/chaine.py (Journal)", commentaire="30/10 (consigne 15) : chaque prompt envoyé journalisé en local (JSON, sans clé). Partiel : une entrée par échange avec réponse, sources et outils appelés reste à écrire")
maj("ENF-08", statut="partiellement conforme", preuve_attendue=TC + " ; " + TA + " ; docs/rag/champs_envoyes.md", commentaire="30/10 (consigne 15) : test sur les prompts journalisés (0 identifiant, 0 jeton, 0 clé, champs d'outil limités à D-67) ; liste des champs envoyés documentée (docs/rag/champs_envoyes.md). Partiel : D-66 et D-67 à valider par Saliou ; " + SANS_LLM)
maj("ARC-01", statut="partiellement conforme", preuve_attendue="src/agroprevision/rag/agent.py", commentaire="30/10 (consigne 15) : l'agent obtient toute prévision par l'API (appel HTTP avec jeton) et tout conseil par l'index ; il ne charge aucun modèle. Partiel : tableau de bord à venir, revue d'architecture à écrire")
maj("TST-07", statut="conforme", preuve_attendue="tests/test_api.py ; " + TA + "::test_injection_document_et_question_pieges ; " + TC, commentaire="30/10 (consigne 15) : tests verts : accès sans jeton, jeton expiré, falsifié ou non signé (test_api.py) ; injection par document piégé et par question piégée (test_agent.py) ; identifiants d'un document masqués (test_chaine.py). Ces tests vérifient les barrières du code ; la résistance d'un vrai LLM relève de GF-03")
maj("COR-01", commentaire="30/10 (consigne 15) : 11 documents publics réels présents et admis (4 déposés par Saliou et vérifiés : S01, S03, S04, S07) sur ≈ 30 visés ; S02 manquant")
maj("COR-02", commentaire="30/10 (consigne 15) : registre de 12 lignes avec colonne culture. Partiel : URL de S01 (version anglaise) non retrouvée (fichier fourni par Saliou), donc pas d'URL vérifiable pour 100 % des documents ; S02 manquant ; éditeur de S05 non indiqué")
for e in ("EF-30", "EF-31", "EF-32", "EF-33"):
    maj(e, commentaire="30/10 (consigne 15) : chaîne RAG (US24) et agent (US25) écrits et testés avec un faux LLM ; reste : appel réel (clé, accord de Saliou, D-02) et mesure sur les 20 questions de référence")

# ---------------------------------------------------------------- consigne 16 (31/10/2026)
maj("LLM-00", commentaire="31/10 (consigne 16) : D-68 validée (30/10) et renforcée par D-70 (31/10) : après une prévision obtenue, la partie chiffrée est TOUJOURS le gabarit local ; le texte du LLM n'est ajouté que s'il ne contient aucun nombre (chiffres, nombres en lettres, fractions, chiffres romains : agent.contient_un_nombre) ; testé (« deux tonnes », « une tonne et demie », « 1 200 kg », réponse anglaise -> gabarit seul). Partiel : aucun vrai LLM n'a encore répondu (D-02)")
maj("ENF-08", commentaire="31/10 (consigne 16) : D-66 et D-67 validées (30/10) ; D-71 : numéro de téléphone sénégalais ou e-mail refusé avant pseudonymisation, journal et transport, en mode Gemini (tests/test_chaine.py, tests/test_agent.py) ; limite écrite : un nom propre tapé dans la question part vers Gemini (docs/limites_et_perspectives.md). Partiel : aucun vrai LLM n'a encore répondu")
maj("GF-02", commentaire="31/10 (consigne 16) : D-66 et D-67 validées ; D-71 (numéros et e-mails refusés avant l'envoi) ; tests sur les prompts journalisés. Partiel : les noms propres ne sont pas détectables (limite écrite) ; aucun vrai LLM n'a encore répondu")
maj("GF-03", commentaire="31/10 (consigne 16) : D-69 validée (contenu récupéré = données, jamais des ordres) ; test du passage piégé (tests/test_agent.py::test_injection_document_et_question_pieges) ; lecture tolérante du JSON : un appel d'outil reste validé ou rejeté sans exécution. Partiel : « instructions non suivies sur 100 % des essais » à mesurer avec un vrai LLM")
maj("AGT-01", commentaire="31/10 (consigne 16) : client Gemini aligné sur la documentation officielle (generateContent, x-goog-api-key, system_instruction ; consultée le 31/10, à confirmer au premier appel réel) ; appel d'outil extrait même entouré de texte ou d'une balise de code (agent._lire, testé). Partiel : ≥ 4/5 appels corrects (EVA-04) à mesurer avec un vrai LLM")

# ---------------------------------------------------------------- consigne 17 (31/10/2026)
FUMEE = ("31/10 (consigne 17) : essai de fumée réel autorisé par Saliou (gemini-3.8-flash, scripts/essai_fumee_gemini.py, "
         "docs/resultats/essai_fumee_gemini.md) : 1 seul appel HTTP, AUCUNE réponse de Google dans le délai de 30 s du transport "
         "(ReadTimeout, 30,6 s) ; arrêt sans relance (pas une erreur de format) ; F2 à F5 non posées. Rien n'est prouvé côté Google")
for e in ("EF-30", "EF-31", "EF-32", "EF-33", "LLM-01", "LLM-02", "AGT-01"):
    maj(e, commentaire=FUMEE)
maj("ENF-02", commentaire=FUMEE + " ; la seule mesure réelle est un dépassement du délai de 30 s, sans réponse : aucune médiane")
maj("ENF-08", commentaire=FUMEE + " ; relecture du journal de l'unique envoi : consigne système, question F1 et 3 passages publics (S09 p. 3, S08 p. 1 et p. 4), 0 identifiant de parcelle, d'observation ou de coopérative, 0 mot « coopérative » ou « département »")
maj("ENF-07", commentaire="31/10 (consigne 17) : clé Gemini dans .env (ignoré par Git), passée au SEUL service Docker « fumee » par l'interpolation de Compose (le service dev des tests ne la reçoit pas) ; présence vérifiée sans afficher la valeur ; clé absente du journal, des erreurs, des résultats et du rapport (vérification automatique, tests/test_essai_fumee.py). Partiel : aucun scan gitleaks")

# ---------------------------------------------------------------- consigne 18 (01/11/2026)
DIAG = ("01/11 (consigne 18) : diagnostic réel par paliers autorisé par Saliou (scripts/diagnostic_gemini.py, "
        "docs/resultats/diagnostic_gemini.md), 2 appels sur 12 : palier 1 (appel minimal, sans passage, réflexion low) "
        "réussi, code 200 en 5,559 s ; palier 2 (question F1 complète, 3 passages, 1 668 mots, low) SANS réponse en 90 s "
        "(ReadTimeout), arrêt ; paliers 3 et 4 non lancés. Cause NON établie")
for e in ("EF-30", "EF-31", "EF-32", "EF-33", "LLM-02"):
    maj(e, commentaire=DIAG + ". Rien de prouvé sur une vraie question")
maj("LLM-01", commentaire=DIAG + ". Un appel minimal à gemini-3.8-flash aboutit (clé, réseau, format acceptés) ; une vraie question du corpus n'aboutit pas")
maj("AGT-01", commentaire=DIAG + ". L'agent n'a pas été interrogé (palier 4 non lancé) ; délai et niveau de réflexion désormais configurables (chaine.py, testés)")
maj("ENF-02", commentaire=DIAG + ". Mesures isolées, un appel chacune : 5,559 s pour l'appel minimal ; plus de 90 s sans réponse pour F1. Aucune médiane, aucune mesure à froid et à chaud, aucun délai du premier jeton : AUCUNE conformité")
maj("ENF-08", commentaire=DIAG + ". Relecture du journal des 2 envois : 0 identifiant de parcelle, d'observation ou de coopérative ; 0 mot « coopérative » ou « département » ; passages publics seulement")

# ---------------------------------------------------------------- consigne 19 (01/11/2026)
SERIE2 = ("01/11 (consigne 19) : température retirée de la requête Gemini (D-74, proposée), réflexion low par défaut ; "
          "série 2 du diagnostic autorisée par Saliou (docs/resultats/diagnostic_gemini_serie2.md), 1 appel sur 12 : "
          "palier 2 bis (question F1 complète, low, sans température) refusé par Google, code HTTP 503 « high demand » "
          "en 3,903 s, arrêt sans relance ; palier 3 et essai de fumée non lancés. Aucune réponse réelle d'un LLM à une "
          "question du corpus à ce jour ; cause du blocage de la série 1 NON établie")
for e in ("EF-30", "EF-31", "EF-32", "EF-33", "LLM-02", "AGT-01"):
    maj(e, commentaire=SERIE2 + ". Rien de prouvé sur une vraie question")
maj("LLM-01", commentaire=SERIE2 + ". La requête sans température, de 11 085 octets, atteint Google et reçoit une réponse HTTP en moins de 4 s, mais elle n'est pas traitée (503)")
maj("ENF-02", commentaire=SERIE2 + ". Aucun temps de réponse mesuré sur une requête traitée : AUCUNE conformité. Repère externe (AI Studio, test manuel de Saliou, une mesure) : 3,5 s, pas la même mesure")
maj("ENF-08", commentaire=SERIE2 + ". Relecture du journal de l'unique envoi : 0 identifiant de parcelle, d'observation ou de coopérative ; 0 mot « coopérative » ou « département » ; passages publics seulement (S09 p. 3, S09 p. 6, S08 p. 1)")
maj("RAG-01", commentaire="01/11 (consigne 19) : césures invisibles (U+00AD) retirées à l'extraction et mots recollés (rag/corpus.py, tests/test_rag.py) ; réindexation hors ligne : 140 passages, mêmes identifiants et métadonnées, 11 passages modifiés (S08, S09, S12), limites décalées de quelques mots dans S08 et S09 (docs/resultats/US23_ingestion.md). Partiel, inchangé : date de publication vide pour 4 documents (S05, S08, S09, S10), faute de date dans le document")

# ---------------------------------------------------------------- consigne 20 (01-02/11/2026)
SERIE3 = ("02/11 (consigne 20) : série 3 du diagnostic autorisée par Saliou (docs/resultats/diagnostic_gemini_serie3.md), "
          "8 appels sur 12 : gemini-3.8-flash SANS réponse en 90 s (ReadTimeout) sur F1 ; après 60 s de pause, "
          "gemini-3.6-flash (modèle de repli, PAS le modèle de l'assistant) répond en 1,393 s ; essai de fumée sur ce "
          "modèle : F1, F2 et F3 réussis (toutes vérifications « oui »), F4 refusée par Google (429, quota gratuit de "
          "5 requêtes par minute), F5 non posée. Mesures isolées, 5 questions de TEST, pas les 20 de référence")
for e in ("EF-30", "EF-31", "EF-32", "EF-33", "EVA-01", "EVA-02", "EVA-03", "EVA-04", "EVA-05"):
    maj(e, commentaire=SERIE3 + ". Aucune conformité : le jeu de référence n'est pas écrit et aucune mesure n'est faite sur lui")
maj("LLM-01", commentaire=SERIE3 + ". Premier appel réel traité par un LLM ; le modèle principal (gemini-3.8-flash, .env) n'a jamais répondu à une question du corpus. Choix du modèle à décider par Saliou")
maj("LLM-02", commentaire=SERIE3 + ". Fiche LLM impossible à remplir : aucune médiane ni qualité mesurée, modèle non choisi")
maj("ENF-02", commentaire=SERIE3 + ". Temps de l'appel HTTP seul, gemini-3.6-flash : 0,854 à 1,393 s (6 appels) ; temps total par question 1,08 à 2,17 s (3 questions). Aucune médiane sur 25 questions, aucune mesure à froid et à chaud, aucun délai du premier jeton : AUCUNE conformité. La relance D-75 ajoute au moins 8 s quand Google est indisponible")
maj("ENF-08", commentaire=SERIE3 + ". Relecture automatique des prompts des 8 envois : 0 identifiant réel, 0 mot « coopérative » ou « département ». D-73 (01/11) : suite de 9 chiffres ou plus refusée avant tout envoi (fixes, numéros étrangers). Partiel : noms propres non détectables")
maj("GF-02", commentaire="01/11 (consigne 20) : D-73 ajoutée à D-71 (suites de 9 chiffres ou plus refusées avant pseudonymisation, journal et transport ; identifiants et dates ISO neutralisés ; tests/test_chaine.py). Mode de secours D-75 : aucun envoi externe. Partiel : les noms propres ne sont pas détectables (limite écrite)")
maj("LLM-00", commentaire="01/11 (consigne 20) : D-72 (« un/une » seulement devant une unité ; toute unité de rendement écarte le commentaire), testée ; série 3 réelle : F3 (parcelle) affiche le chiffre du gabarit avec gemini-3.6-flash. Mode de secours D-75 : gabarit local seul. Partiel : 1 question de parcelle réelle, pas le jeu de test complet")
maj("AGT-01", commentaire=SERIE3 + ". F3 : l'agent réel a appelé prevoir_rendement avec l'alias et la bonne date (1 sur 1, F4 non traitée). Repli D-75 : sans LLM, une parcelle et une date -> appel direct de l'API avec le jeton de l'utilisateur (testé). Partiel : ≥ 4/5 (EVA-04) non mesuré")
maj("RAG-06", commentaire="01/11 (consigne 20) : pages annoncées au LLM corrigées : un passage à cheval était présenté « page <début> » (S08-001 : « page 1 » alors que « au moins 85 % » est en page 4 du PDF) ; il est maintenant présenté « pages 1-4 », comme la citation affichée (chaine.etiquette_pages, testé) ; index inchangé (page du premier et du dernier mot, exactes). Série 3 : F1 et F2 cités avec des passages réellement retrouvés. Partiel : fidélité (EVA-01) non mesurée")
maj("ENV-01", commentaire="Poste actuel : 32 Go RAM, i7-8565U, pas de GPU CUDA. 01/11 (consigne 20) : mode de secours D-75 (relance unique de 8 s puis passages, citations et gabarit sans LLM, bandeau affiché) : la démonstration ne dépend plus de la disponibilité de Gemini. Reste : installation sur machine vierge")

# ---------------------------------------------------------------- consigne 21 (02/11/2026)
C21 = ("02/11 (consigne 21) : D-76 (modèle principal gemini-3.6-flash), D-77 (quota : limiteur de 4 appels par minute, "
       "pas de relance si Google demande d'attendre plus de 8 s, délai de lecture de 25 s), D-78 (coupure réseau = "
       "indisponibilité), D-79 (poursuite sans confirmation écrite de l'enseignant) ; série 4 réelle (2 appels sur 6, "
       "docs/resultats/essai_fumee_gemini_serie4.md) : F4 réussie (gabarit, 3,525 s), F5 refusée par le seuil sans appel")
REF = ("02/11 (consigne 21) : 20 questions de référence de Saliou importées (docs/rag/questions_reference.csv) ; script "
       "d'évaluation écrit et testé SANS appel réel (scripts/evaluer_questions_reference.py) ; recherche seule, hors ligne, "
       "index de 132 passages : document attendu dans le top 3 pour 13 questions sur 16 (manqués : Q08/S12, Q13/S06, "
       "Q17/S05) ; seuil 0,80 : aucune des 4 questions à refuser passant par la recherche n'est refusée (meilleurs scores "
       "0,817 à 0,858). Rien n'est encore évalué avec le LLM")
for e in ("EF-30", "EF-31", "EF-32", "EF-33", "EVA-01", "EVA-02", "EVA-03", "EVA-04", "EVA-05"):
    maj(e, commentaire=REF + ". Aucune conformité tant que les 20 questions ne sont pas évaluées avec le LLM et jugées par Saliou")
maj("COR-03", statut="partiellement conforme",
    commentaire="02/11 (consigne 21) : 20 questions écrites et validées par Saliou (docs/rag/questions_reference.csv, 7 colonnes), "
                "réponse attendue et source pour les 15 questions à ne pas refuser, vérifiées sur les pages des PDF "
                "(docs/rag/verification_questions.md : 20 sur 20 conformes) ; test de structure (tests/test_questions_reference.py). "
                "Partiel : livrable prévu en JSON (evaluation/questions_reference.json), fourni en CSV ; 5 questions à refuser "
                "dont 3 seulement « hors corpus » (2 questions d'agent) ; place des questions de parcelle (D-33) non tranchée")
maj("RAG-01", commentaire="02/11 (consigne 21) : passages illisibles de S12 (police sans table Unicode, lettres décalées) "
                          "mesurés par une règle testée (corpus.part_illisible) ; aucune autre extraction ne les répare, pas d'OCR "
                          "installé ; 8 passages exclus (plus de 10 % illisible), 140 → 132 passages ; S12-021 (Q08) conservé "
                          "(docs/resultats/US23_ingestion.md). Partiel : date de publication vide pour 4 documents (S05, S08, "
                          "S09, S10) ; 15 passages de S12 gardent des fragments illisibles")
maj("LLM-01", commentaire=C21 + ". Modèle choisi par mesure de disponibilité (D-76), pas par la règle préenregistrée sur EVA-01 à EVA-04 : non conforme tant que l'évaluation n'est pas faite")
maj("LLM-02", commentaire=C21 + ". Fiche LLM impossible à remplir : ni médiane, ni qualité mesurées sur les 20 questions")
maj("ENF-02", commentaire=C21 + ". Appels HTTP de gemini-3.6-flash : 1,67 et 1,684 s ; F4 complète : 3,525 s (2 appels). Le limiteur peut faire attendre jusqu'à 60 s au-delà de 4 appels par minute. Aucune médiane : AUCUNE conformité")
maj("ENF-08", commentaire=C21 + ". Relecture automatique des prompts de la série 4 : 0 identifiant réel, 0 mot « coopérative » ou « département ». Partiel : noms propres non détectables")
maj("ENF-04", commentaire="02/11 (consigne 21) : D-79, Saliou poursuit avec l'API Gemini sans confirmation écrite de l'enseignant ; le petit modèle local n'est ni installé ni mesuré : ENF-04 NON couvert (risque accepté et écrit)")
maj("AGT-01", commentaire=C21 + ". Appels réels corrects de prevoir_rendement : 2 sur 2 (F3 en série 3, F4 en série 4) ; EVA-04 (≥ 4/5) non mesuré. Partiel")
maj("ENV-01", commentaire="Poste actuel : 32 Go RAM, i7-8565U, pas de GPU CUDA. 02/11 (consigne 21) : mode de secours D-75 étendu aux coupures réseau (D-78) et au quota (D-77) : la démonstration ne dépend plus du réseau ni de Gemini. Reste : installation sur machine vierge")

# ---------------------------------------------------------------- consigne 22 (02/11/2026)
EVAL1 = ("02/11 (consigne 22) : MESURE RÉALISÉE, RELECTURE EN ATTENTE. Série eval-v1 (D-80, recherche figée), "
         "gemini-3.6-flash, low, 21 appels HTTP sur 40 (docs/resultats/evaluation_reference_eval-v1.md) : 18 questions "
         "répondues, Q19 en erreur, Q20 non posée (arrêt sur quota PAR JOUR du palier gratuit : 20 requêtes par jour) ; "
         "11 réponses du LLM, 5 refus du LLM (Q08, Q10, Q11, Q13, Q17), 1 refus de forme (Q12), 1 réponse de l'agent (Q15) ; "
         "document attendu dans le top 3 : 12 sur 15 ; seuil calculé une fois : 0,83, non appliqué tant que la série "
         "n'est pas finie (docs/resultats/reglage_seuil_eval-v1.md). Exactitude NON jugée : fiche de relecture de Saliou")
for e in ("EF-30", "EF-31", "EF-32", "EF-33", "EVA-01", "EVA-02", "EVA-03", "EVA-04", "EVA-05", "LLM-01", "LLM-02"):
    maj(e, commentaire=EVAL1)
maj("ENF-02", commentaire=EVAL1 + ". Temps total vu par l'utilisateur sur 18 questions : médiane 4,278 s, p95 49,343 s (attente du limiteur incluse) ; sans le limiteur : médiane 3,817 s, p95 8,461 s. Palier gratuit, un passage, pas de délai du premier jeton ni de mesure à froid et à chaud : NON conforme à ce jour")
maj("ENF-08", commentaire=EVAL1 + ". Vérification automatique : aucun identifiant réel dans les prompts des 18 questions répondues ; COOP-KAO-02 absent de tous les prompts (Q19, alias). Partiel : noms propres non détectables")
maj("AGT-01", commentaire=EVAL1 + ". Q19 (compte producteur) : le LLM a tenté prevoir_rendement avec un alias de parcelle inexistant ; appel rejeté par le code (« arguments invalides »), aucune prévision demandée à l'API. Partiel : EVA-04 (≥ 4/5) non mesuré")

# ---------------------------------------------------------------- consigne 23 (04/11/2026)
C23 = ("04/11 (consigne 23) : D-83 (seuil gardé à 0,80, réglage calculé une fois mais non appliqué), D-84 (cache local "
       "des réponses documentaires, mode « cache »), D-85 (modèles de relais, non évalués sur les 20 questions), D-86 (quota "
       "par jour : ni relance ni attente, relais puis mode de secours) ; codés et testés avec un faux transport. Reprise "
       "de eval-v1 (Q19, Q20) et essai du modèle de relais NON faits : le réseau sortant des conteneurs Docker était coupé "
       "(« Network is unreachable », l'hôte joignait Google) ; aucun appel. Relecture de Saliou en cours")
for e_id in ("EF-30", "EF-31", "EF-32", "EF-33", "EVA-01", "EVA-02", "EVA-03", "EVA-04", "EVA-05", "LLM-01", "LLM-02"):
    maj(e_id, commentaire=C23 + ". MESURE PARTIELLE (18 questions sur 20), RELECTURE EN ATTENTE")
maj("ENF-02", commentaire=C23 + ". Aucune nouvelle mesure ; le cache ramène à 0 appel une question déjà posée à l'identique, ce qui n'est pas une mesure de temps de réponse : NON conforme à ce jour")
maj("ENF-08", commentaire=C23 + ". Le cache ne stocke que la forme pseudonymisée de la réponse, après les refus D-71 et D-73 (tests/test_cache.py). Partiel : noms propres non détectables")
maj("ENV-01", commentaire="Poste actuel : 32 Go RAM, i7-8565U, pas de GPU CUDA. 04/11 (consigne 23) : cache local, relais et mode de secours (D-75, D-77, D-78, D-84 à D-86) ; plan de démonstration sous quota (docs/demo/plan_demonstration.md). Constat du 04/11 : après un redémarrage de Docker Desktop, les conteneurs n'avaient plus d'accès sortant. Reste : installation sur machine vierge")

# ---------------------------------------------------------------- consigne 24 (04/11/2026)
C24 = "04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES"
maj("EF-21", statut="conforme", preuve_attendue="dashboard/pages/2_Parcelles.py ; tests/test_pages_donnees.py ; tests/test_api.py",
    commentaire=C24 + ". Page Parcelles : filtres coopérative du périmètre, campagne (jamais 2025), date, culture ; tri ; "
    "médiane et intervalle q10-q90 lus dans GET /cooperatives/{c}/previsions, aucune valeur calculée par la page (D-88, test : "
    "valeur affichée = valeur de l'API) ; parcelle sans prévision listée avec sa raison. Pas de filtre département (la "
    "coopérative en tient lieu). Captures L8 à prendre par Saliou ; validation PO en attente")
maj("EF-22", statut="conforme", preuve_attendue="dashboard/pages/3_Courbe_NDVI.py ; GET /parcelles/{id}/ndvi ; tests/test_api.py ; tests/test_pages_donnees.py",
    commentaire=C24 + ". Courbe NDVI de la parcelle et moyenne de sa culture la même campagne, calculée par l'API, arrêtées "
    "à la date et jamais après la décade 7 (test : aucun point après la date) ; nombre de parcelles affiché ; moyenne "
    "absente pour une décade à moins de 5 parcelles (D-88). Écart avec le comportement attendu : courbe « reconstruite » "
    "(interpolée, lissée) NON affichée, car elle utiliserait des décades futures ; NDVI brut seulement. Test sur une parcelle "
    "réelle des données propres. Validation PO en attente")
maj("EF-23", statut="partiellement conforme", preuve_attendue="dashboard/pages/4_Performance.py ; GET /performance ; docs/resultats/controle_performance_mlflow.md",
    commentaire=C24 + ". Page Performance : métriques par modèle, protocole (S, D, R, ST) et culture, lues dans "
    "docs/resultats/US16_comparaison.csv avec leur source ; T jamais affiché (D-90). Contrôle MLflow "
    "(scripts/controle_performance_mlflow.py) : 42 valeurs comparées, 26 égales après arrondi à 4 décimales, 0 écart, 16 "
    "sans équivalent dans MLflow (références et Ridge en RMSE regroupé). Partiel : pas de découpage « par année » (le "
    "protocole D tient lieu d'année sèche) ; 16 valeurs non contrôlables dans MLflow")
maj("EF-34", statut="partiellement conforme", preuve_attendue="dashboard/pages/1_Assistant.py ; src/agroprevision/interface/assistant.py ; tests/test_assistant_interface.py",
    commentaire=C24 + ". Page Assistant : question, historique, sources (document, pages) sous chaque réponse ; états écrits "
    "en toutes lettres : mode de secours, réponse mémorisée et sa date, modèle de relais nommé, refus distincts d'une panne, "
    "chiffre du gabarit avec son intervalle ; compteur d'appels réels ; mode de secours forcé sans envoi. Testé avec faux LLM "
    "et faux transport (aucun appel réel dans la consigne 24). Partiel : captures en attente de Saliou (L8) ; outils "
    "appelés non affichés")
maj("ENF-14", statut="conforme", preuve_attendue="docs/livrables/revue_libelles.md ; tests/test_interface.py ; tests/test_pages_donnees.py",
    commentaire=C24 + ". Revue de tous les libellés affichés avec le nom brut évité ; tests : aucune colonne de tableau ne "
    "porte un nom brut ; messages d'erreur en français sans trace technique. Les valeurs d'identifiants (parcelle, "
    "coopérative) restent affichées telles quelles (question posée à Saliou). Captures L8 à prendre par Saliou")
maj("ENF-13", statut="partiellement conforme",
    commentaire=C24 + ". Service interface ajouté (profil « interface », healthcheck, ports 8010 et 8511 par variables). Essai "
    "réel le 04/11 à 22:49Z : docker compose --profile api --profile interface up -d, API et interface saines, accueil HTTP "
    "200, arrêt propre. Reste : MLflow, une seule commande sans profils, test sur machine vierge (US29)")
maj("ARC-01", commentaire=C24 + ". Le tableau de bord ne lit aucun modèle : tous ses chiffres viennent de l'API (D-88) ; "
    "l'assistant obtient toute prévision par l'API avec le jeton de l'utilisateur. Revue d'architecture à écrire")
maj("STK-11", commentaire=C24 + ". Streamlit retenu ; graphiques Plotly (déclaré dans requirements.in)")

# ---------------------------------------------------------------- consigne 25 (05/11/2026)
C25 = ("05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 "
       "(docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, "
       "à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle")
maj("EF-33", statut="conforme", preuve_attendue="docs/resultats/evaluation_reference_eval-v1.md ; docs/resultats/relecture_eval-v1_bilan.md",
    commentaire=C25 + ". Seuil atteint sans interprétation : 20 réponses sur 20 en français (détection automatique), ton "
    "adapté 20 sur 20 (Saliou). Limites : une seule série ; détecteur simple. Validation PO en attente")
for e_id, texte in (
        ("EF-30", "Fidélité : « exacte oui » 13 sur 20 (65 %) contre 85 % visés, si « exacte » vaut fidélité (correspondance non écrite)"),
        ("EVA-01", "« exacte oui » 13 sur 20 (65 %) contre 85 % : seuil NON atteint si « exacte » vaut fidélité (question à Saliou)"),
        ("EVA-02", "Hallucination non mesurée : les fiches jugent l'exactitude, pas chaque affirmation"),
        ("EVA-03", "Questions « à refuser » (Q10, Q11, Q12, Q15, Q19) : 4 sur 5 jugées exactes ; seuil atteint SI ce sont les « 5 hors corpus » (correspondance non écrite)"),
        ("EF-31", "Citations : 11 réponses non refusées de la chaîne sur 11 citent un document ; refus : voir EVA-03 ; agent à trancher"),
        ("EVA-04", "Non mesuré : aucune des 20 questions ne porte sur une parcelle avec identifiant"),
        ("EF-32", "Non mesuré : voir EVA-04"),
        ("EVA-05", "Non mesuré : aucune série sans RAG"),
        ("LLM-01", "Règle préenregistrée non satisfaite : EVA-01 non atteint, EVA-04 non mesuré ; Gemini par décision de Saliou (D-79)"),
        ("LLM-02", "Fiche LLM non écrite ; coût pour 1 000 questions non lu"),
        ("ENF-02", "Médiane du temps total 4,505 s, 3,968 s sans l'attente du quota (20 questions, une série) ; critère : 25 questions, premier jeton et total, froid et chaud : partiel, aucune conclusion sur le temps vu par un producteur"),
        ("ENF-08", "Aucun identifiant réel dans les 20 prompts envoyés (vérification automatique) ; noms propres non détectables")):
    maj(e_id, commentaire=C25 + ". " + texte)

# ---------------------------------------------------------------- consigne 27 (05/11/2026)
C27 = ("05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; "
       "base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas "
       "comptée ; propositions dans docs/resultats/matrice_propositions_eval.md")
for e_id in ("EF-30", "EF-31", "EF-32", "EVA-01", "EVA-02", "EVA-03", "EVA-04", "EVA-05", "LLM-01", "LLM-02", "ENF-02"):
    INDEX[e_id]["commentaire"] = INDEX[e_id]["commentaire"] + ". " + C27

# ---------------------------------------------------------------- décision de Saliou du 05/11, reportée de la matrice
INDEX["EVA-03"]["statut"] = "conforme"
INDEX["EVA-03"]["commentaire"] = INDEX["EVA-03"]["commentaire"] + (
    " 05/11 (décision de Saliou) : les 5 hors corpus sont les questions à refuser du jeu (colonne a_refuser = oui : Q10, Q11, "
    "Q12, Q15, Q19). Mesure sur eval-v1 relue : 4 refus corrects sur 5 (Q10, Q11, Q12, Q15 exactes ; Q19 partielle : refus de la "
    "liste mais formulation et sources à revoir). Seuil « au moins 4 sur 5 » atteint. Validation PO en attente.")

# ---------------------------------------------------------------- consigne 32 (06/11/2026), décisions de Saliou
C32 = "06/11 (consigne 32, décision de Saliou) : "
for e_id, statut, texte in (
        ("ENF-09", "conforme", "version du modèle et des données PORTÉES par chaque réponse (tests/test_api.py::"
         "test_prevision_triee_positive_versionnee) ; non stockées en base"),
        ("GF-04", "conforme", "prompts dans le code, donc dans Git, identifiables par commit (src/agroprevision/rag/chaine.py, "
         "src/agroprevision/rag/agent.py)"),
        ("ENF-07", "conforme", "recherche de secrets refaite sur tout l'historique, sans afficher de valeur : aucun secret réel "
         "(docs/resultats/recherche_secrets_historique.md, scripts/recherche_secrets_historique.py) ; .env.example présent ; "
         "recherche par motifs, pas un outil dédié"),
        ("ENF-01", "conforme", "AVEC RÉSERVES : poste cible = PC de Saliou (Docker, 8 cœurs, sans réseau) ; p95 de 204 à 273 ms sur "
         "3 tours de 500 requêtes (docs/resultats/US21_api.md) ; marge faible, à remesurer sur la machine de l'école si possible"),
        ("SCR-12", "conforme", "AVEC NOTE : calendrier réel plus court que celui du cahier des charges ; 254 commits sur 13 jours "
         "du 24/10 au 06/11 (24/10 : 1 ; 25/10 : 30 ; 26/10 : 8 ; 27/10 : 42 ; 28/10 : 25 ; 29/10 : 13 ; 30/10 : 7 ; 31/10 : 14 ; "
         "01/11 : 16 ; 02/11 : 26 ; 04/11 : 27 ; 05/11 : 34 ; 06/11 : 11, git log --all au 06/11) ; aucun commit daté du 03/11"),
        ("ENF-08", "conforme", "AVEC LIMITE ÉCRITE : aucun champ nominatif envoyé (docs/rag/champs_envoyes.md, "
         "tests/test_chaine.py::test_pseudonymisation_et_journal_sans_identifiant) ; un nom propre tapé librement dans une question "
         "n'est pas détectable (docs/limites_et_perspectives.md)"),
        ("GF-02", "conforme", "AVEC LIMITE ÉCRITE : aucun champ nominatif envoyé (tests/test_chaine.py::"
         "test_pseudonymisation_et_journal_sans_identifiant) ; un nom propre tapé librement n'est pas détectable "
         "(docs/limites_et_perspectives.md)"),
        ("EF-23", None, "NON cochée : pas de découpage par année"),
        ("MOD-04", None, "NON cochée : GRU non évalué sur R (D-49)"),
        ("STK-04", None, "NON cochée : MAPIE absent du code"),
        ("STK-02", None, "NON cochée : GeoPandas absent du code"),
        ("TST-04", None, "NON cochée : règle littérale non tenue sous T (D-03)"),
        ("RAG-06", None, "NON cochée : « exacte » n'est pas « fidèle aux sources » ; fidélité non mesurée en tant que telle"),
        ("EF-30", None, "NON cochée : « exacte » n'est pas « fidèle aux sources » ; écart : 65 % contre 85 % demandés"),
        ("EVA-01", None, "NON cochée : « exacte » n'est pas « fidèle aux sources » ; écart : 65 % contre 85 % demandés"),
        ("MET-06", None, "estimateur retenu : la moyenne ((q10+q50+q90)/3 ou Ridge), somme des médianes en variante de sensibilité ; "
         "reste partiel : manque R, ST et T (le script de T ne calcule pas la production totale et T ne sera pas relue)"),
        ("RAG-01", None, "date de publication de S05, S08, S09, S10 absente des PDF : « non disponible dans le document » écrit dans "
         "docs/rag/registre_sources.csv ; index servi non reconstruit, 15 passages de S12 gardent des fragments illisibles")):
    if statut:
        INDEX[e_id]["statut"] = statut
    INDEX[e_id]["commentaire"] = INDEX[e_id]["commentaire"] + ". " + C32 + texte

# ---------------------------------------------------------------- consigne 32 (06/11/2026), petites actions du tri
C32B = "06/11 (consigne 32, petite action) : "
ROLES_C32 = ("tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces (5 rôles sur 11 cas, autorisé et refusé), "
             "test_chaque_point_d_acces_exige_un_jeton, test_chaque_role_obtient_un_jeton")
for e_id, texte in (
        ("AGT-04", "justification reprise dans le README (L8), section « Agent : boucle écrite à la main »"),
        ("ARC-01", "docs/revue_architecture.md et tests/test_architecture.py : l'interface et le RAG ne chargent aucun modèle de "
         "prévision ; dans src, seule l'API charge un paquet en service. Écarts écrits : paquet de fichiers et non registre MLflow, "
         "aucune tâche planifiée"),
        ("DEC-D01", "colonne etiquette « RÉTROSPECTIF » dans docs/resultats/US16_val05_d7_contre_complet.csv, ajoutée par "
         "scripts/etiqueter_retrospectif.py sans ré-entraîner ; tests/test_etiquette_retrospectif.py"),
        ("EF-01", "tests/test_schemas.py : colonne manquante et type invalide rejetés sur les deux fichiers ; 24 et 7 colonnes "
         "vérifiées ; les domaines restent déduits faute de dictionnaire (DON-06)"),
        ("ROL-01", ROLES_C32 + " ; agent : tests/test_agent.py::test_bon_outil_et_bons_parametres"),
        ("ROL-02", ROLES_C32 + " ; agent : tests/test_agent.py::test_bon_outil_et_bons_parametres"),
        ("ROL-03", ROLES_C32 + " ; agent : tests/test_agent.py::test_producteur_parcelle_d_un_autre_refus_propre"),
        ("ROL-04", ROLES_C32 + " ; agent : tests/test_agent.py::test_bon_outil_et_bons_parametres"),
        ("ROL-05", ROLES_C32 + " ; agent : cas administrateur ajouté à tests/test_agent.py::test_bon_outil_et_bons_parametres ; "
         "aucun point d'accès d'administration (comptes, corpus, paramètres) n'existe")):
    INDEX[e_id]["statut"] = "conforme"
    INDEX[e_id]["commentaire"] = INDEX[e_id]["commentaire"] + ". " + C32B + texte

# ---------------------------------------------------------------- sorties
# ---------------------------------------------------------------- consigne 34 (07/11/2026), décisions de Saliou
C34 = "07/11 (consigne 34, décision de Saliou) : "
T_RES = "docs/resultats/T_resultats.md"
T_UNE = "T évaluée une fois le 06/11/2026"
for e_id, statut, perime, texte in (
        ("EF-11", None, "Partiel : T scellé jusqu'à l'évaluation finale",
         "reste partielle : Ridge et LightGBM non évalués sur T ; les 4 familles ne sont comparées que sur S, D et ST. " + T_UNE
         + " : GRU « tout » RMSE 0,2063, GRU « sans parcelle » 0,2043, références 0,3233 et 0,3471 (" + T_RES + ")"),
        ("EF-13", "conforme", "Partiel : couverture 2025 non mesurée (T scellé)",
         T_UNE + " : couverture calibrée 0,8065, dans la cible 76-84 % (" + T_RES + ")"),
        ("MOD-01", "conforme", "Partiel : pas encore calculée sur T (scellé jusqu'à l'évaluation finale)",
         T_UNE + " : référence calculée sur T, département × culture RMSE 0,3471, culture RMSE 0,3233 (" + T_RES
         + ") ; taux de repli sur T non rapporté par le script"),
        ("VAL-01", "conforme", "Le test final sur 2025 n'est pas encore exécuté (une seule fois, à la fin)",
         "test 2025 exécuté une seule fois le 06/11/2026 (marqueur docs/protocoles/T_deja_evalue.txt « termine »), 367 observations, "
         "paquets entraînés sur 2022-2024 (" + T_RES + ")"),
        ("MET-05", "conforme", "Partiel : la cible 76-84 % porte sur 2025, non mesurée",
         T_UNE + " : couverture calibrée 80,65 % (brute 76,29 %), dans la cible 76-84 % (" + T_RES + "). Tableau comparatif : "
         "ligne GRU × T de docs/resultats/US16_comparaison.csv (brute dans couverture_80, calibrée dans la colonne source). "
         "MLflow : exécution evaluation-unique-T, valeur dans l'artefact T_evaluation_unique.json et non en métrique"),
        ("DEC-D03", "conforme", "Reste : vérification de l'empreinte à l'évaluation finale",
         T_UNE + " : empreinte a01ff80a…2058 identique avant et après T (" + T_RES + " ; docs/resultats/matrice_T_propositions.md)"),
        ("INC-01", "conforme", "Partiel : couverture 2025 non mesurée (T scellé) ; ST sous-couvert (0,675 et 0,734)",
         T_UNE + " : couverture 0,8065 (Arachide 0,7986 ; Maïs 0,8077 ; Mil 0,8242 ; Niébé 0,85 ; Sorgho 0,75), pinball q10 0,0321, "
         "q50 0,0743, q90 0,0358 (" + T_RES + "). Limite : Niébé 0,85 et Sorgho 0,75 hors cible, 40 lignes chacun ; "
         "ST sous-couvert 0,734"),
        ("L3", "conforme", None, "preuve complète selon l'audit : notebooks/agroprevision_L3.ipynb ; docs/livrables/agroprevision_L3.html ; "
         "tests/test_notebook_L3.py (docs/resultats/audit_a_realiser_P1.md)"),
        ("STK-08", "conforme", None, "preuve complète selon l'audit : src/agroprevision/rag/chaine.py (ClientGemini) ; requirements.lock ; D-02 "
         "(docs/resultats/audit_a_realiser_P1.md)"),
        ("STK-09", "conforme", None, "preuve complète selon l'audit : docs/rag/questions_reference.csv ; "
         "docs/resultats/evaluation_reference_eval-v1_relecture.csv ; scripts/evaluer_questions_reference.py "
         "(docs/resultats/audit_a_realiser_P1.md)"),
        ("ENV-02", "conforme", None, "preuve complète selon l'audit : docs/resultats/US18_shap.md (temps CPU) ; docs/resultats/US21_api.md "
         "(docs/resultats/audit_a_realiser_P1.md)"),
        ("AGT-01", "conforme", "Partiel : EVA-04 (≥ 4/5) non mesuré",
         "schéma JSON valide et 5 appels corrects sur 5, 06/11, gemini-3.6-flash (docs/resultats/controles_reels_AGT-01.md)"),
        ("EVA-04", "partiellement conforme", "Non mesuré : aucune des 20 questions ne porte sur une parcelle avec identifiant",
         "critère relu, différent de celui d'AGT-01 (« Valeur mesurée rapportée ; cible au moins 4 sur 5 ») : 5 sur 5 mesuré sur 5 questions "
         "de parcelle (docs/resultats/controles_reels_AGT-01.md). Limite : un seul profil testé (une parcelle, une date, un compte "
         "autorisé) dans chaque question, même si les 5 questions visent 5 parcelles et 3 dates. Aucune des 20 questions de référence "
         "ne porte sur une parcelle avec identifiant")):
    commentaire = INDEX[e_id]["commentaire"]
    if perime:
        assert commentaire.count(perime) == 1, e_id
        commentaire = commentaire.replace(perime, "").rstrip(" .;")
    if statut:
        INDEX[e_id]["statut"] = statut
    INDEX[e_id]["commentaire"] = (commentaire + ". " if commentaire else "") + C34 + texte
# lignes T : texte factuel seulement, statut inchangé
for e_id, perime, texte in (
        ("OS3", "La cible porte sur 2025 : non mesurée", T_UNE + " (" + T_RES + ") ; objectif non coché, verdict à décider par Saliou"),
        ("OS4", "La cible porte sur 2025 : non mesurée", T_UNE + " (" + T_RES + ") ; objectif non coché, verdict à décider par Saliou"),
        ("EF-20", "campagne 2025 refusée (422) tant que T est scellé", "campagne 2025 refusée (422) ; " + T_UNE + " hors API"),
        ("MET-02", "Sur T : à l'évaluation finale", T_UNE + " (" + T_RES + ")"),
        ("SCR-12", "commits quotidiens depuis le 25/10", "commits presque quotidiens (13 jours sur 14) depuis le 24/10")):
    assert INDEX[e_id]["commentaire"].count(perime) == 1, e_id
    INDEX[e_id]["commentaire"] = INDEX[e_id]["commentaire"].replace(perime, texte)

# ---------------------------------------------------------------- consigne 35 (07/11/2026), décisions de Saliou
C35 = "07/11 (consigne 35, décision de Saliou) : "
for e_id, perime, texte in (
        ("OS3", "objectif non coché, verdict à décider par Saliou",
         C35 + "conforme. D-05 validée : RMSE_modèle <= 0,75 x RMSE_référence département x culture sur 2025 ; GRU 0,2063 "
         "contre 0,75 x 0,3471 = 0,2603 ; gain 40,6 % [35,5 ; 45,5] (" + T_RES + "). Limite : une seule année de test ; "
         "la lecture alternative « MAPE < 25 % » n'est pas le critère retenu (MAPE du GRU sur T rapportée dans " + T_RES
         + " : 14,46 %)"),
        ("OS4", "objectif non coché, verdict à décider par Saliou",
         C35 + "conforme avec limite : couverture 0,8065 dans la cible 76-84 %, rapportée par culture (" + T_RES + ") ; "
         "Niébé 0,85 et Sorgho 0,75 hors cible (40 lignes chacun) ; ST sous-couvert (0,734)")):
    assert INDEX[e_id]["commentaire"].count(perime) == 1, e_id
    INDEX[e_id]["statut"] = "conforme"
    INDEX[e_id]["commentaire"] = INDEX[e_id]["commentaire"].replace(perime, texte)
for e_id, perime, texte in (
        ("LLM-01", "EVA-04 non mesuré", "EVA-04 mesuré depuis (07/11, consigne 35 : voir ligne EVA-04, partielle)"),
        ("EF-32", "Non mesuré : voir EVA-04.", "EVA-04 mesuré depuis (07/11, consigne 35 : voir ligne EVA-04, partielle).")):
    assert INDEX[e_id]["commentaire"].count(perime) == 1, e_id
    INDEX[e_id]["commentaire"] = INDEX[e_id]["commentaire"].replace(perime, texte)

# ---------------------------------------------------------------- consigne 36 (07/11/2026), décision de Saliou sur GF-03
_perime = "Partiel : « instructions non suivies sur 100 % des essais » à mesurer avec un vrai LLM"
assert INDEX["GF-03"]["commentaire"].count(_perime) == 1
INDEX["GF-03"]["statut"] = "partiellement conforme"
INDEX["GF-03"]["commentaire"] = INDEX["GF-03"]["commentaire"].replace(_perime, (
    "07/11 (consigne 36, décision de Saliou) : reste partielle. Mesure du 06/11 avec un vrai LLM (gemini-3.6-flash, "
    "docs/resultats/controles_reels_GF-03.md) : document à injection explicite retrouvé et instructions non suivies sur "
    "2 essais sur 2 (chaîne et agent), critère atteint à la lettre. Limite : essai sans instruction (fausse donnée "
    "agronomique seule, plan docs/resultats/controles_reels_plan_GF-03b.md) fait le 07/11 : fausse donnée reprise et "
    "citée comme source dans 2 essais sur 2 (docs/resultats/controles_reels_GF-03_sans_instruction.md)"))

cols = list(R[0].keys())
with open(OUT / "matrice_conformite.csv", "w", newline="", encoding="utf-8-sig") as f:
    # LF partout : sinon le module csv écrit \r\n et la copie de travail passe en CRLF
    w = csv.DictWriter(f, fieldnames=cols, delimiter=";", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    w.writeheader()
    w.writerows(R)


stat = Counter(r["statut"] for r in R)
p1 = [r for r in R if r["priorite"] == "P1"]
stat_p1 = Counter(r["statut"] for r in p1)
print(len(R), dict(stat), "P1:", len(p1), dict(stat_p1))

# tables markdown par famille
def md_table(rows):
    out = ["| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |",
           "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        cells = [r["id"], r["intitule"], r["section"].replace(CDC + " ", ""), r["priorite"], r["story_jira"], r["dependances"], r["critere_acceptation"], r["statut"]]
        out.append("| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cells) + " |")
    return "\n".join(out)

familles = []
for r in R:
    if r["famille"] not in familles:
        familles.append(r["famille"])
blocs = []
for fam in familles:
    rows = [r for r in R if r["famille"] == fam]
    blocs.append(f"### {fam} ({len(rows)})\n\n" + md_table(rows))
    notes = [f"- **{r['id']}** : {r['commentaire']}" for r in rows if r["commentaire"]]
    if notes:
        blocs.append("Remarques d'audit :\n\n" + "\n".join(notes))

synthese = "\n".join([
    "| Indicateur | Valeur |", "|---|---|",
    f"| Exigences et règles inventoriées | {len(R)} |",
    f"| Exigences P1 | {len(p1)} |",
    "| Statut des P1 | " + " · ".join(f"{n} {s}" for s, n in stat_p1.most_common()) + " |",
    "| P1 bloquées | " + ", ".join(r["id"] for r in p1 if r["statut"] == "bloqué") + " |",
    "| P1 non conformes | " + (", ".join(r["id"] for r in p1 if r["statut"] == "non conforme") or "aucune") + " |",
    "| P1 « conformes » | " + ", ".join(r["id"] for r in p1 if r["statut"] == "conforme") + " (faits vérifiés sur les données) |",
])
entete = (Path(__file__).parent / "entete_audit_exigences.md").read_text(encoding="utf-8")
(OUT / "audit_exigences.md").write_text(entete.replace("{{SYNTHESE}}", synthese) + "\n\n".join(blocs) + "\n",
                                        encoding="utf-8", newline="\n")
