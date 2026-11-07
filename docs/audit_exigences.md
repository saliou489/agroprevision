# Audit des exigences — AgroPrévision (AO-ASA-2026-02)

> Audit initial (phases 0 à 2) du 24 octobre 2026, avant le sprint 1 ; mis à jour le même jour avec les décisions de l'étudiant. Généré par `docs/sources/exigences.py` (ne pas éditer à la main).
> Aucun modèle n'a été entraîné. Aucune exigence n'est déclarée conforme sans preuve vérifiée.
> Document compagnon : `matrice_conformite.csv`, la version tabulaire complète avec comportement attendu, test et preuve. Les statuts doivent rester synchronisés entre les deux documents.

## 1. Sources de vérité réellement lues

| Document | Emplacement | Empreinte MD5 | État de lecture |
|---|---|---|---|
| Cahier des charges `AO-ASA-2026-02_Cahier_des_charges_AgroPrevision_1.pdf` (25 p.) | `Semestre 5/Projet-2/Projet-2/` | — | Lu intégralement (texte extrait avec `pdftotext -raw`). **Limite** : le schéma d'architecture à 12 composants du §10.1 est une image et n'a pas pu être lu (pas de rendu d'image disponible). |
| Backlog `Backlog_Jira_AgroPrevision.pdf` (6 p.) | idem | — | Lu intégralement |
| Backlog d'import `backlog_jira_agroprevision.csv` (141 tickets) | idem | `8bcd7832…22e` | Lu et analysé ligne par ligne (UTF-8) |
| `parcelles_rendements_agrosahel_brut.csv` | idem et `agroprevision/data/raw/` (copies identiques) | `feeb0e31…322e` | Profilé intégralement |
| `series_ndvi_agrosahel_1.csv` (nom attendu : `series_ndvi_agrosahel.csv`) | idem | `9182e89d…a863` | Profilé intégralement |
| **Dictionnaire de données** (annoncé au §6) | — | — | **ABSENT** de tous les dossiers inspectés (décision D-07) |
| Code existant `agroprevision/` (dépôt Git, 1 commit, remote `github.com/saliou489/agroprevision`) | `Semestre 5/agroprevision/` | — | Lu intégralement ; 26 tests exécutés (verts) ; nettoyage relancé : sorties identiques octet par octet aux fichiers versionnés |
| Copie `Projet-2/Projet-2/agroprevision/` | — | — | Code identique ; **sorties `data/clean` différentes et plus anciennes** (D-27) |
| Dossier `Semestre 5/AgroPrévision/` | — | — | Vide (créé le 24/10 à 22 h 16) |

Dossiers sans rapport avec le projet et non analysés : `Projet1/`, `Project_hospital X/`, `Projet-2.zip` (archive d'origine des fichiers de `Projet-2/`) et les fichiers `__MACOSX`.

### Versions et références des documents

- L'historique du cahier des charges va jusqu'à la **version 1.3** (15 octobre 2026 : Scrum, 40 stories, L10), mais la dernière page indique « Référence AO-ASA-2026-02, **version 1.0** » (D-09). Le contenu lu correspond à la v1.3, puisque L10 et le Scrum y figurent.
- Le backlog PDF et le backlog CSV sont **cohérents** : 9 épopées, 40 stories, 92 sous-tâches ; 25 + 27 + 26 = 78 points engagés ; 24 points bonus. Points par épopée E1–E9 : 5 / 17 / 5 / 15 / 7 / 6 / 12 / 5 / 6. Dans le PDF, la mise en page place l'intitulé « Sprint 2 » avant US08, US09 et US20. Le CSV et les totaux de points montrent que ces trois stories appartiennent au **sprint 1**.

## 2. Méthode

1. Extraction exhaustive de toutes les exigences explicites : EF, ENF, OS, hypothèses, tableaux des sections 6, 7, 8, 10, 11, 12 et 13.
2. Création d'**identifiants dérivés** pour les exigences sans identifiant dans le cahier des charges : `MOD`, `VAL`, `MET`, `INC`, `REP`, `RAG`, `AGT`, `LLM`, `EVA`, `GF`, `DON`, `COR`, `USG`, `ROL`, `HP`, `STK`, `ARC`, `ENV`, `SCR`, `TST`, `REC`, `RDU` et `QR`. **Ces identifiants n'existent pas dans le CdC.** Ils servent uniquement à la traçabilité.
3. Priorités : les priorités P1/P2/P3 explicites sont recopiées **sans modification**. Pour les exigences de section sans priorité propre, la colonne `origine_priorite` indique d'où vient la priorité : annexe B (priorité de la section) ou statut « Obligatoire », « Bonus » ou « Imposé » d'un tableau. Les objectifs et hypothèses n'ont pas de priorité (« n/a »).
4. Chaque exigence est rattachée à sa ou ses stories Jira, à ses dépendances, à un critère d'acceptation mesurable, à un test et à une preuve attendue.
5. Statut initial établi **sur preuve** : exécution des tests existants, relance du nettoyage et contrôles indépendants sur les données réelles.

**Remarque sur la numérotation** : les identifiants EF ne sont pas continus de EF-01 à EF-37. Le CdC définit **27 exigences fonctionnelles** : EF-01 à EF-06, EF-10 à EF-16, EF-20 à EF-25 et EF-30 à EF-37. Les identifiants EF-07 à EF-09, EF-17 à EF-19 et EF-26 à EF-29 n'existent pas. Les 15 ENF (ENF-01 à ENF-15) sont continues.

## 3. Synthèse

| Indicateur | Valeur |
|---|---|
| Exigences et règles inventoriées | 182 |
| Exigences P1 | 144 |
| Statut des P1 | 70 conforme · 43 à réaliser · 26 partiellement conforme · 2 bloqué · 2 en cours · 1 non conforme |
| P1 bloquées | DON-06, USG-01 |
| P1 non conformes | SCR-07 |
| P1 « conformes » | EF-01, EF-02, EF-03, EF-05, EF-10, EF-12, EF-13, EF-20, EF-21, EF-22, EF-33, ENF-01, ENF-06, ENF-07, ENF-08, ENF-09, ENF-12, ENF-14, MOD-01, MOD-02, MOD-03, VAL-01, VAL-02, VAL-03, VAL-04, MET-01, MET-02, MET-03, MET-04, MET-05, INC-01, INC-02, INC-03, REP-01, RAG-02, RAG-03, AGT-01, AGT-02, AGT-04, EVA-03, GF-02, GF-04, DON-01, DON-02, DON-03, DON-04, DON-05, ROL-01, ROL-02, ROL-03, ROL-04, ROL-05, STK-01, STK-08, STK-09, STK-10, STK-12, STK-13, ARC-01, ENV-02, SCR-12, L3, TST-01, TST-02, TST-05, TST-07, DEC-D01, DEC-D03, VAL-06, DEC-D18 (faits vérifiés sur les données) |

Décisions de l'étudiant du 24/10/2026 (D-01, D-02, D-03, D-18, D-25) intégrées : voir la famille « Décisions du 24/10/2026 » et `decisions_et_ambiguities.md` §0.

Points d'attention immédiats, détaillés dans `decisions_et_ambiguities.md` :

- **ENF-02 et ENF-04 sont P1 mais n'ont pas de story dédiée.** Elles seront rattachées à US27 (fiche LLM) et US29 (déploiement).
- Les critères de **US17** (couverture entre 76 et 84 % sur 2025) et de **§12.2** (« le modèle final doit battre la référence ») ainsi que l'objectif du sprint 2 dépendent de **résultats**. Ils seront mesurés et déclarés tels quels, jamais forcés (D-06).
- Le scénario du §4.1 (PAR0042, COOP-KAO-02, arachide, 25 août) est **illustratif**. Dans les données, PAR0042 appartient à COOP-KAF-04 et n'a été cultivée en arachide qu'en 2022 (D-38).

## 4. Inventaire détaillé

Légende des statuts : *à réaliser*, *en cours*, *conforme* (preuve vérifiée), *partiellement conforme*, *non conforme*, *bloqué* (décision ou ressource manquante). La validation par le Product Owner est suivie dans la colonne `validation_po` de la matrice ; elle vaut « non » partout à ce stade.

### M1 Ingestion et qualité (6)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| EF-01 | Importer les deux fichiers CSV fournis et contrôler leur schéma (colonnes, types, domaines) | §5.1 | P1 | US03, US08 | Fichiers bruts ; dictionnaire de données (ABSENT) | Schéma brut : 24 colonnes / 7 colonnes vérifiées ; types numériques coercibles ; rapport des valeurs hors domaine par colonne | conforme |
| EF-02 | Détecter et corriger les anomalies : unités, formats, libellés, valeurs hors domaine, doublons | §5.1, §6.3 | P1 | US04, US05 | EF-01 | 0 libellé hors référentiel ; 0 valeur hors domaine résiduelle ; 1 500 observations après doublons ; région cohérente avec le département pour 100 % des lignes | conforme |
| EF-03 | Récupérer les attributs constants d'une parcelle (sol, pH, matière organique) depuis ses autres campagnes | §5.1 | P1 | US06 | EF-02 (pH invalide d'abord mis à manquant) | 0 manquant résiduel sur type_sol, pH_sol, matiere_organique_pct quand une autre campagne a la valeur ; 0 parcelle avec 2 valeurs différentes | conforme |
| EF-04 | Combler les valeurs NDVI masquées par les nuages (interpolation temporelle, lissage Savitzky-Golay ou équivalent) | §5.1 | P1 | US07 | EF-02 (NDVI invalides) | Valeurs hors [-1;1] invalidées ; 1 500 séries x 12 décades sans trou ; 2 méthodes comparées (erreur de reconstruction sur trous simulés) et choix justifié | partiellement conforme |
| EF-05 | Produire un rapport de qualité automatique : règle appliquée, lignes touchées, avant / après | §5.1, §12.1 L2 | P1 | US08 | EF-01 à EF-04 | Rapport HTML généré par une seule commande ; chaque règle listée avec son compte ; totaux cohérents avec les tests | conforme |
| EF-06 | Extraire le NDVI depuis de vraies images Sentinel-2 pour un échantillon de parcelles (GEE ou Copernicus) | §5.1, §3.4 | P3 | US48 (bonus) | Toutes les P1 | Échantillon de 20 parcelles traité (US48) | à réaliser |

Remarques d'audit :

- **EF-01** : 29/10 (consigne 14, lot A) : schémas Pandera bruts et propres validés sur les vrais fichiers (tests/test_integration_nettoyage.py::test_schemas_bruts_et_propres) ; anomalies de domaine détectées (test_le_schema_propre_detecte_chaque_anomalie) ; rapport par règle et par colonne (data/clean/rapport_qualite.md). Partiel : pas de test explicite « colonne manquante -> erreur » ni « type invalide -> erreur » sur le schéma brut ; domaines déduits faute de dictionnaire (DON-06). 06/11 (consigne 32, petite action) : tests/test_schemas.py : colonne manquante et type invalide rejetés sur les deux fichiers ; 24 et 7 colonnes vérifiées ; les domaines restent déduits faute de dictionnaire (DON-06)
- **EF-02** : 25/10 : toutes les familles du §6.3 traitées ; région déduite du département (R03b, 10 lignes) ; comptes par règle sur les vrais fichiers égaux au décompte indépendant (tests/test_cleaning.py, tests/test_integration_nettoyage.py (comptes par règle = décompte de l'audit)). Validation PO en attente
- **EF-03** : 25/10 : R11 + détection de conflit R11c (testée) ; 0 manquant et 0 conflit restants ; contrôle Pandera « attributs_constants_par_parcelle ». Validation PO en attente
- **EF-04** : 29/10 (consigne 14, lot A) : inchangé ; la comparaison de deux méthodes de comblement sur trous simulés manque
- **EF-05** : 25/10 : data/clean/rapport_qualite.html généré par python scripts/run_cleaning.py (règles, lignes touchées, manquants et plages avant/après, choix d'imputation) ; tests/test_quality_report.py. Validation PO en attente
- **EF-06** : Bonus : uniquement après les P1 ; coordonnées fictives donc NDVI réel non comparable aux séries fictives

### M2 Modélisation et prévision (7)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| EF-10 | Construire des variables issues des séries : pic de NDVI, date du pic, aire sous la courbe, pente de croissance | §5.2 | P1 | US10 | EF-04 | 4 variables calculées pour 100 % des séries ; corrélation avec le rendement documentée (US10) | conforme |
| EF-11 | Entraîner au moins trois familles de modèles (section 7) et une référence naïve | §5.2, §7.1 | P1 | US13, US14, US15 | EF-10, EF-12, VAL-01..05 | 4 modèles entraînés et évalués sur les mêmes partitions ; runs dans MLflow | partiellement conforme |
| EF-12 | Prévoir à date partielle : avec les seules décades 1 à 7 (6 à 8 semaines avant récolte) | §5.2, §7.2.4 | P1 | US11 | EF-04, EF-10, D-01 | Jeu d1-7 construit à partir de la liste blanche config/variables_par_date.yaml ; aucune des 4 variables de saison (pluie_cumul_mm, nb_jours_pluie, pause_pluvio_max_j, temp_max_moy_c) ni aucune décade 8-12 | conforme |
| EF-13 | Fournir pour chaque prévision la médiane et un intervalle à 80 % | §5.2, §7.4 | P1 | US14, US17 | EF-11, INC-01 | Chaque prévision expose médiane, borne basse, borne haute ; couverture mesurée sur 2025 (cible 76-84 %, voir MET-05) | conforme |
| EF-14 | Expliquer chaque prévision (SHAP) : les trois facteurs qui pèsent le plus | §5.2, §7.4 | P1 | US18 | EF-11 (modèle d'arbres) | Importance globale + 3 facteurs par prévision servis par l'API (US18) | partiellement conforme |
| EF-15 | Agréger les prévisions par coopérative et par département (production totale en tonnes) | §5.2 | P2 | aucune story | EF-13, surface_ha | Totaux en t avec intervalle ; utilisé par MET-06 | partiellement conforme |
| EF-16 | Simuler un scénario : « et si la pluie restante était inférieure de 20 % ? » | §5.2 | P3 | aucune story | D-01 | Écart de prévision affiché | à réaliser |

Remarques d'audit :

- **EF-10** : 27/10 : src/agroprevision/features.py (maximum et décade du maximum sur la courbe lissée, aire, pentes d1-d7 et d5-d7, NDVI d7, nuages d1-7 ; version _retro) ; tests/test_features.py ; corrélations data/features/correlations_d7.csv
- **EF-11** : 28/10 : références (culture, département × culture), Ridge, LightGBM quantile (R, D, S, ST) et GRU (S, D et ST, D-49) comparés ; docs/resultats/US16_comparaison.md, docs/resultats/US17_calibration.md ; runs MLflow. 07/11 (consigne 34, décision de Saliou) : reste partielle : Ridge et LightGBM non évalués sur T ; les 4 familles ne sont comparées que sur S, D et ST. T évaluée une fois le 06/11/2026 : GRU « tout » RMSE 0,2063, GRU « sans parcelle » 0,2043, références 0,3233 et 0,3471 (docs/resultats/T_resultats.md)
- **EF-12** : 27/10 : jeu d7 depuis la liste blanche config/variables_par_date.yaml ; tests/test_fuite.py (aucune variable de saison, invariance au futur) ; séquence GRU causale (tests/test_gru.py::test_sequence_sans_fuite_des_decades_8_a_12)
- **EF-13** : 28/10 (consigne 13) : q10/q50/q90 calibrés servis par GET /previsions, triés et ≥ 0 (tests/test_api.py). 07/11 (consigne 34, décision de Saliou) : T évaluée une fois le 06/11/2026 : couverture calibrée 0,8065, dans la cible 76-84 % (docs/resultats/T_resultats.md)
- **EF-14** : 29/10 (consigne 14) : explication servie par défaut (D-60), calcul accéléré à résultats identiques (tests/test_prevision.py::test_explication_rapide_identique_a_l_ancienne). Partiel : l'importance globale (US18) n'est pas servie par l'API
- **EF-15** : 28/10 (consigne 12) : agrégat par coopérative (somme des médianes et estimateur de type moyenne, mention de MET-06) dans prevision.agreger_cooperatives, testé à la main ; essai à blanc 2024 (docs/resultats/US21_essai_a_blanc_cooperatives.csv). Partiel : pas d'agrégat par département ni d'intervalle sur le total
- **EF-16** : P3 sans story ; dépend de la façon dont la pluie est découpée en observée/restante (D-01)

### M3 Tableau de bord et API (6)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| EF-20 | API REST : prévision pour une parcelle et une date ; liste des parcelles d'une coopérative | §5.3 | P1 | US21 | EF-13, EF-14, ENF-06, ENF-09, D-19 | 2 endpoints documentés dans Swagger ; codes 200/401/403/404/422 corrects | conforme |
| EF-21 | Tableau de bord simple (Streamlit) : liste filtrable des parcelles avec prévision et intervalle | §5.3 | P1 | US22 | EF-20 | Filtres fonctionnels ; données issues de l'API (pas de calcul local) | conforme |
| EF-22 | Courbe NDVI de la parcelle comparée à la courbe moyenne de sa culture | §5.3 | P1 | US22 | EF-04 | Courbe affichée pour toute parcelle ; moyenne calculée par culture et année | conforme |
| EF-23 | Page de performance des modèles : métriques par culture et par année | §5.3 | P1 | US22 | EF-11, MET-01..06 | Valeurs identiques à celles de MLflow / L4 | partiellement conforme |
| EF-24 | Carte des parcelles colorées selon l'écart à la moyenne | §5.3 | P2 | US40 (bonus) | EF-21 | Carte Folium avec fiche au clic (US40) ; < 3 s (ENF-03) | à réaliser |
| EF-25 | Export CSV des prévisions par coopérative | §5.3 | P3 | aucune story | EF-20 | CSV conforme aux colonnes affichées | à réaliser |

Remarques d'audit :

- **EF-20** : 28/10 (consigne 13) : FastAPI, GET /previsions (parcelle_id, date ; D-19 option a : la date fixe la campagne et les décades observées, « trop tôt » avant d7) -> q10/q50/q90 calibrés, 3 facteurs, versions du modèle et des données ; GET /cooperatives/{cooperative}/parcelles ; documentés dans /docs (OpenAPI) ; codes 200/401/403/404/422 testés (tests/test_api.py, 23 tests) ; essai réel par docker compose (docs/resultats/US21_api.md). Réserves : campagne 2025 refusée (422) ; T évaluée une fois le 06/11/2026 hors API ; données lues dans les fichiers nettoyés, pas en base
- **EF-21** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Page Parcelles : filtres coopérative du périmètre, campagne (jamais 2025), date, culture ; tri ; médiane et intervalle q10-q90 lus dans GET /cooperatives/{c}/previsions, aucune valeur calculée par la page (D-88, test : valeur affichée = valeur de l'API) ; parcelle sans prévision listée avec sa raison. Pas de filtre département (la coopérative en tient lieu). Captures L8 à prendre par Saliou ; validation PO en attente
- **EF-22** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Courbe NDVI de la parcelle et moyenne de sa culture la même campagne, calculée par l'API, arrêtées à la date et jamais après la décade 7 (test : aucun point après la date) ; nombre de parcelles affiché ; moyenne absente pour une décade à moins de 5 parcelles (D-88). Écart avec le comportement attendu : courbe « reconstruite » (interpolée, lissée) NON affichée, car elle utiliserait des décades futures ; NDVI brut seulement. Test sur une parcelle réelle des données propres. Validation PO en attente
- **EF-23** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Page Performance : métriques par modèle, protocole (S, D, R, ST) et culture, lues dans docs/resultats/US16_comparaison.csv avec leur source ; T jamais affiché (D-90). Contrôle MLflow (scripts/controle_performance_mlflow.py) : 42 valeurs comparées, 26 égales après arrondi à 4 décimales, 0 écart, 16 sans équivalent dans MLflow (références et Ridge en RMSE regroupé). Partiel : pas de découpage « par année » (le protocole D tient lieu d'année sèche) ; 16 valeurs non contrôlables dans MLflow. 06/11 (consigne 32, décision de Saliou) : NON cochée : pas de découpage par année
- **EF-24** : Le §3.3 parle de « tableau de bord cartographique » mais la carte est P2 (D-12)
- **EF-25** : Annexe B indique « P1 / P2 » pour EF-20 à EF-25 alors qu'EF-25 est P3 (D-11)

### M4 Assistant agronomique IA (8)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| EF-30 | Répondre en langage naturel aux questions agronomiques à partir d'un corpus documentaire (RAG) | §5.4, §8.1 | P1 | US24 | COR-01..03, RAG-01..03, LLM-01 | Fidélité >= 85 % sur les questions du corpus (EVA-01) | à réaliser |
| EF-31 | Citer systématiquement le document utilisé ; refuser quand le corpus ne permet pas de répondre | §5.4, §8.1, §8.4 | P1 | US24 | EF-30 | >= 4 refus corrects sur 5 hors corpus (EVA-03) ; 100 % des réponses non refusées avec citation | à réaliser |
| EF-32 | Appeler l'API de prévision comme outil (agent) pour les questions portant sur une parcelle | §5.4, §8.2 | P1 | US25 | EF-20, AGT-01, AGT-02 | >= 4 appels corrects sur 5 questions de parcelle (EVA-04) | à réaliser |
| EF-33 | Répondre en français | §5.4 | P1 | US24 | LLM-01 | 100 % des réponses du jeu de référence en français | conforme |
| EF-34 | Interface conversationnelle web simple (Streamlit ou Gradio) | §5.4 | P1 | US26 | EF-30..33 | Interface Streamlit ou Gradio affichant réponses et sources (US26) | partiellement conforme |
| EF-35 | Essai documenté en wolof | §5.4 | P2 | US41 (bonus) | EF-30 | 10 questions testées, limites décrites (US41) | à réaliser |
| EF-36 | Journaliser questions, réponses, sources et notes d'utilité | §5.4, §8.5 | P2 | US42 (bonus) | EF-30 | Journal consultable (US42) | à réaliser |
| EF-37 | Entrée et sortie vocales | §5.4 | P3 | aucune story | EF-34 | Démonstration fonctionnelle | à réaliser |

Remarques d'audit :

- **EF-30** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Fidélité : « exacte oui » 13 sur 20 (65 %) contre 85 % visés, si « exacte » vaut fidélité (correspondance non écrite). 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md. 06/11 (consigne 32, décision de Saliou) : NON cochée : « exacte » n'est pas « fidèle aux sources » ; écart : 65 % contre 85 % demandés
- **EF-31** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Citations : 11 réponses non refusées de la chaîne sur 11 citent un document ; refus : voir EVA-03 ; agent à trancher. 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md
- **EF-32** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. EVA-04 mesuré depuis (07/11, consigne 35 : voir ligne EVA-04, partielle). 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md
- **EF-33** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Seuil atteint sans interprétation : 20 réponses sur 20 en français (détection automatique), ton adapté 20 sur 20 (Saliou). Limites : une seule série ; détecteur simple. Validation PO en attente
- **EF-34** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Page Assistant : question, historique, sources (document, pages) sous chaque réponse ; états écrits en toutes lettres : mode de secours, réponse mémorisée et sa date, modèle de relais nommé, refus distincts d'une panne, chiffre du gabarit avec son intervalle ; compteur d'appels réels ; mode de secours forcé sans envoi. Testé avec faux LLM et faux transport (aucun appel réel dans la consigne 24). Partiel : captures en attente de Saliou (L8) ; outils appelés non affichés
- **EF-36** : Conflit avec §8.5 (P1 par l'annexe B) : « chaque réponse journalisée avec sources et outils appelés » (D-13)
- **EF-37** : P3 sans story dans le backlog

### Exigences non fonctionnelles (15)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| ENF-01 | API de prévision : moins de 300 ms par parcelle pour 95 % des requêtes | §9 | P1 | US21 | EF-20 | p95 < 300 ms sur >= 500 requêtes (une par parcelle), mesure documentée avec machine et conditions | conforme |
| ENF-02 | Assistant : première réponse en moins de 8 secondes (médiane) | §9 | P1 | aucune story dédiée (US27 fiche LLM) | LLM-01, D-02 | Médianes mesurées sur les 25 questions (20 de référence + 5 de parcelle) : délai avant le premier token ET durée totale, à froid ET à chaud ; conformité jugée sur la définition confirmée par le PO, sinon sur la plus stricte (réponse complète) | à réaliser |
| ENF-03 | Carte de 500 parcelles affichée en moins de 3 secondes | §9 | P2 | US40 (bonus) | EF-24 | Mesure < 3 s | à réaliser |
| ENF-04 | Fonctionnement du LLM local sur une machine de 16 Go de RAM (modèle quantifié de 7 à 8 milliards de paramètres au plus) | §9 | P1 | aucune story dédiée | LLM-01, D-02 | Pic mémoire mesuré (pile complète + LLM) < 16 Go ; modèle <= 8 B quantifié | à réaliser |
| ENF-05 | Interface utilisable en 3G : pages de moins de 1,5 Mo, mode dégradé sans carte | §9 | P2 | aucune story | EF-21 | Poids de page mesuré < 1,5 Mo | à réaliser |
| ENF-06 | Authentification JWT ; contrôle d'accès par rôle sur chaque point d'API | §9 | P1 | US21 | ROL-01..05 | 100 % des endpoints testés pour chaque rôle : autorisé / refusé ; 401 sans jeton ; 403 hors périmètre | conforme |
| ENF-07 | Secrets (clés d'API LLM) en variables d'environnement, jamais dans le dépôt | §9 | P1 | US01, US29 | — | 0 secret dans l'historique Git (scan) ; .env.example présent | conforme |
| ENF-08 | Loi sénégalaise n° 2008-12 : minimisation, aucune donnée nominative transmise à un service tiers | §9, §6.5, §8.5 | P1 | US28 | LLM-01, GF-02 | Test : aucun champ nominatif dans les prompts journalisés ; liste des champs envoyés documentée | conforme |
| ENF-09 | Chaque prévision enregistre la version du modèle et des données utilisées | §9 | P1 | US09 (référence), US21 | ENF-10 | 100 % des prévisions servies ont version modèle + version données | conforme |
| ENF-10 | Suivi des expériences et registre des modèles (MLflow) | §9, §7.5, §10.2 | P1 | US13, US15, US21 | — | Runs visibles pour chaque modèle et protocole ; version enregistrée chargée par l'API | partiellement conforme |
| ENF-11 | Détection de dérive des variables d'entrée entre campagnes (PSI ou test KS) | §9 | P2 | US47 (bonus) | Données propres | Tableau PSI ou KS sur les variables clés (US47) | à réaliser |
| ENF-12 | Code typé, PEP 8, tests pytest ; couverture d'au moins 50 % hors notebooks | §9 | P1 | transverse | — | Couverture >= 50 % (hors notebooks) ; ruff/flake8 sans erreur ; mypy sans erreur bloquante | conforme |
| ENF-13 | Déploiement complet par docker compose up | §9 | P1 | US01, US29 | Tous les services | docker compose up sur machine vierge suivant le seul README (US29) | partiellement conforme |
| ENF-14 | Interface en français ; libellés compréhensibles par un technicien non informaticien | §9 | P1 | US22, US26 | EF-21..23, EF-34 | Revue des libellés (liste) ; aucun nom de colonne brut affiché | conforme |
| ENF-15 | Contrastes suffisants, carte doublée d'une liste pour les lecteurs d'écran | §9 | P3 | aucune story | EF-24 | Contraste mesuré | à réaliser |

Remarques d'audit :

- **ENF-01** : 29/10 (consigne 14) : explication du GRU accélérée sans changer la méthode (contributions identiques, écart 0,0) ; 3 paires de mesures alternées sur 500 requêtes : p95 avec explication 204, 260 et 273 ms (contre 287, 338 et 299 ms avant) (docs/resultats/US21_api.md). Partiel : marge faible, poste très variable, « poste cible » non défini, mesure sans réseau. 06/11 (consigne 32, décision de Saliou) : AVEC RÉSERVES : poste cible = PC de Saliou (Docker, 8 cœurs, sans réseau) ; p95 de 204 à 273 ms sur 3 tours de 500 requêtes (docs/resultats/US21_api.md) ; marge faible, à remesurer sur la machine de l'école si possible
- **ENF-02** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Médiane du temps total 4,505 s, 3,968 s sans l'attente du quota (20 questions, une série) ; critère : 25 questions, premier jeton et total, froid et chaud : partiel, aucune conclusion sur le temps vu par un producteur. 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md
- **ENF-04** : 02/11 (consigne 21) : D-79, Saliou poursuit avec l'API Gemini sans confirmation écrite de l'enseignant ; le petit modèle local n'est ni installé ni mesuré : ENF-04 NON couvert (risque accepté et écrit)
- **ENF-05** : Risque : le socle JS de Streamlit pèse déjà ~1-2 Mo (à mesurer)
- **ENF-06** : 28/10 (consigne 13) : JWT HS256 (30 min) exigé sur tout point d'accès hors /auth/jeton, /sante et /docs ; clé en variable d'environnement ; 401 sans jeton, expiré, autre clé, alg=none, rôle falsifié ; 5 rôles × 2 points d'accès × (dans / hors périmètre) testés (tests/test_api.py::test_roles_x_endpoints)
- **ENF-07** : 31/10 (consigne 17) : clé Gemini dans .env (ignoré par Git), passée au SEUL service Docker « fumee » par l'interpolation de Compose (le service dev des tests ne la reçoit pas) ; présence vérifiée sans afficher la valeur ; clé absente du journal, des erreurs, des résultats et du rapport (vérification automatique, tests/test_essai_fumee.py). Partiel : aucun scan gitleaks. 06/11 (consigne 32, décision de Saliou) : recherche de secrets refaite sur tout l'historique, sans afficher de valeur : aucun secret réel (docs/resultats/recherche_secrets_historique.md, scripts/recherche_secrets_historique.py) ; .env.example présent ; recherche par motifs, pas un outil dédié
- **ENF-08** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Aucun identifiant réel dans les 20 prompts envoyés (vérification automatique) ; noms propres non détectables. 06/11 (consigne 32, décision de Saliou) : AVEC LIMITE ÉCRITE : aucun champ nominatif envoyé (docs/rag/champs_envoyes.md, tests/test_chaine.py::test_pseudonymisation_et_journal_sans_identifiant) ; un nom propre tapé librement dans une question n'est pas détectable (docs/limites_et_perspectives.md)
- **ENF-09** : 28/10 (consigne 13) : chaque réponse de GET /previsions porte la version du paquet, son commit et le SHA-256 des fichiers de données servis (tests/test_api.py). Partiel : prévisions servies non enregistrées dans une table. 06/11 (consigne 32, décision de Saliou) : version du modèle et des données PORTÉES par chaque réponse (tests/test_api.py::test_prevision_triee_positive_versionnee) ; non stockées en base
- **ENF-10** : 28/10 (consigne 13) : l'API charge le paquet désigné par AGRO_PAQUET avec vérification d'empreinte (503 sinon). Partiel : registre de modèles MLflow non utilisé
- **ENF-12** : 29/10 (consigne 14, lot A) : critère entièrement prouvé : couverture 99 % hors notebooks (≥ 50 %), ruff sans erreur, mypy sans erreur ; contrôle Docker du 29/10 (233 tests verts, couverture 99 %, ruff et mypy sans erreur)
- **ENF-13** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Service interface ajouté (profil « interface », healthcheck, ports 8010 et 8511 par variables). Essai réel le 04/11 à 22:49Z : docker compose --profile api --profile interface up -d, API et interface saines, accueil HTTP 200, arrêt propre. Reste : MLflow, une seule commande sans profils, test sur machine vierge (US29)
- **ENF-14** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Revue de tous les libellés affichés avec le nom brut évité ; tests : aucune colonne de tableau ne porte un nom brut ; messages d'erreur en français sans trace technique. Les valeurs d'identifiants (parcelle, coopérative) restent affichées telles quelles (question posée à Saliou). Captures L8 à prendre par Saliou

### Objectifs spécifiques (7)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| OS1 | Constituer une base propre et documentée à partir des fichiers bruts — cible : 100 % des anomalies traitées et tracées | §3.2 | n/a (objectif) | US03-US09 | EF-01..05 | 100 % des anomalies recensées (audit_donnees §5) ont une règle et un compte dans le rapport | conforme |
| OS2 | Extraire des variables pertinentes des séries NDVI — cible : gain mesuré par étude d'ablation | §3.2 | n/a (objectif) | US10, US19 | EF-10, INC-03 | Gain (ou absence de gain) chiffré par l'ablation | à réaliser |
| OS3 | Prévoir le rendement par parcelle — RMSE et MAE sur l'année de test ; cible : erreur relative inférieure de 25 % à la moyenne historique par département et culture | §3.2 | n/a (objectif) | US13-US16 | MOD-01..04, VAL-01 | Interprétation à valider (D-05) : RMSE_modèle <= 0,75 x RMSE_référence sur 2025 | conforme |
| OS4 | Quantifier l'incertitude — couverture de l'intervalle à 80 % entre 76 % et 84 % | §3.2 | n/a (objectif) | US17 | INC-01, MET-05 | Couverture 2025 mesurée et rapportée (par culture aussi) | conforme |
| OS5 | Garantir la généralisation — écart de performance entre validation aléatoire et validation spatiale / temporelle mesuré et expliqué | §3.2 | n/a (objectif) | US16 | VAL-01..04 | Tableau des écarts aléatoire vs spatial vs temporel + explication | à réaliser |
| OS6 | Répondre aux questions des producteurs avec un assistant RAG — fidélité >= 85 % ; hallucinations < 10 % sur 20 questions de référence | §3.2 | n/a (objectif) | US24-US27 | EVA-01, EVA-02 | Fidélité et hallucinations mesurées | à réaliser |
| OS7 | Livrer une solution installable, testée et documentée — une commande Docker Compose ; couverture >= 50 % | §3.2 | n/a (objectif) | US29 | ENF-12, ENF-13 | docker compose up + couverture >= 50 % | à réaliser |

Remarques d'audit :

- **OS1** : 25/10 : voir EF-02, DON-05 ; rapport L2 HTML
- **OS2** : 28/10 : gain des variables NDVI mesuré par ablation : sans NDVI, RMSE LightGBM +29 % (S), +76 % (D), +18 % (ST) (docs/resultats/US19_ablation.md)
- **OS3** : 27/10 : gain relatif en RMSE sur la référence département × culture, IC 95 % par grappes (parcelle, département) sans ré-entraînement (docs/resultats/US16_gain_reference.csv ; tests/test_comparaison.py). Hors T : 18 à 52 % selon le modèle et le protocole. T évaluée une fois le 06/11/2026 (docs/resultats/T_resultats.md) ; 07/11 (consigne 35, décision de Saliou) : conforme. D-05 validée : RMSE_modèle <= 0,75 x RMSE_référence département x culture sur 2025 ; GRU 0,2063 contre 0,75 x 0,3471 = 0,2603 ; gain 40,6 % [35,5 ; 45,5] (docs/resultats/T_resultats.md). Limite : une seule année de test ; la lecture alternative « MAPE < 25 % » n'est pas le critère retenu (MAPE du GRU sur T rapportée dans docs/resultats/T_resultats.md : 14,46 %)
- **OS4** : 27/10 : couverture calibrée hors T : 0,78 à 0,86 sur S, R, D ; 0,675 à 0,734 sur ST (docs/resultats/US17_calibration.md). T évaluée une fois le 06/11/2026 (docs/resultats/T_resultats.md) ; 07/11 (consigne 35, décision de Saliou) : conforme avec limite : couverture 0,8065 dans la cible 76-84 %, rapportée par culture (docs/resultats/T_resultats.md) ; Niébé 0,85 et Sorgho 0,75 hors cible (40 lignes chacun) ; ST sous-couvert (0,734)

### Hypothèses et questions de recherche (8)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| H1 | Le pic de NDVI et sa date expliquent une part importante du rendement final | §2.4 | n/a (hypothèse) | US10, US19 | — | Verdict (confirmée / infirmée / non concluante) chiffré | à réaliser |
| H2 | Les variables climatiques (cumul, pauses pluviométriques) améliorent la prévision au-delà du NDVI seul | §2.4 | n/a (hypothèse) | US19 | — | Verdict (confirmée / infirmée / non concluante) chiffré | à réaliser |
| H3 | Un modèle séquentiel (LSTM ou GRU) sur la série NDVI fait mieux qu'un gradient boosting sur variables agrégées | §2.4 | n/a (hypothèse) | US15, US16 | — | Verdict (confirmée / infirmée / non concluante) chiffré | à réaliser |
| H4 | Un assistant RAG avec citations obligatoires réduit fortement les hallucinations par rapport au même LLM sans contexte | §2.4 | n/a (hypothèse) | US27 | — | Verdict (confirmée / infirmée / non concluante) chiffré | à réaliser |
| QR1 | Prévision : précision atteignable 6 à 8 semaines avant la récolte ; quel modèle exploite le mieux le NDVI ? | §2.3 | n/a (question) | US16, US17, US27 | — | Réponse chiffrée dans L4/L6 | à réaliser |
| QR2 | Généralisation : fiabilité sur une zone ou une année jamais vue (année sèche) | §2.3 | n/a (question) | US16, US17, US27 | — | Réponse chiffrée dans L4/L6 | à réaliser |
| QR3 | Incertitude : couverture réelle conforme à la couverture annoncée ? | §2.3 | n/a (question) | US16, US17, US27 | — | Réponse chiffrée dans L4/L6 | à réaliser |
| QR4 | Conseil : un assistant RAG peut-il répondre sans inventer, en citant ses sources ? | §2.3 | n/a (question) | US16, US17, US27 | — | Réponse chiffrée dans L4/L6 | à réaliser |

Remarques d'audit :

- **H1** : Hypothèse : aucun résultat garanti
- **H2** : Hypothèse : aucun résultat garanti ; H2 dépend de D-01 à date partielle
- **H3** : Hypothèse : aucun résultat garanti
- **H4** : Hypothèse : aucun résultat garanti
- **QR1** : Identifiant QR créé pour l'audit (absent du CdC)
- **QR2** : Identifiant QR créé pour l'audit (absent du CdC)
- **QR3** : Identifiant QR créé pour l'audit (absent du CdC)
- **QR4** : Identifiant QR créé pour l'audit (absent du CdC)

### Section 7 Modèles (5)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| MOD-01 | Référence naïve : moyenne historique par département x culture (aucune variable) | §7.1 | P1 | US13 | VAL-01..04, D-04 | Référence calculée pour chaque protocole ; règle de repli documentée quand la cellule est vide | conforme |
| MOD-02 | Statistique : régression linéaire régularisée (Ridge ou Lasso) sur variables agrégées | §7.1 | P1 | US13 | EF-10 | Métriques RMSE, MAE, R² par culture ; runs MLflow (US13) | conforme |
| MOD-03 | Ensemble d'arbres : LightGBM ou XGBoost avec régression quantile, sur variables agrégées + statistiques NDVI | §7.1 | P1 | US14 | EF-10 | 3 quantiles ; recherche d'hyperparamètres sur GroupKFold sans 2025 (US14) | conforme |
| MOD-04 | Séquentiel profond : LSTM ou GRU compact (2 couches au plus) sur série NDVI décadaire + variables statiques | §7.1 | P1 | US15 | EF-04, EF-12 | <= 2 couches ; inférence sans GPU ; même protocole que les autres modèles (US15) | partiellement conforme |
| MOD-05 | Avancé : Transformer temporel (TFT) ou modèle bayésien hiérarchique | §7.1 | P3 | US43 (bonus) | Toutes les P1 | Comparé sur le même protocole (US43) | à réaliser |

Remarques d'audit :

- **MOD-01** : 27/10 (consigne 09) : ReferenceDepartementCulture (src/agroprevision/models/references.py ; le fichier baseline.py prévu n'existe pas) : moyenne d'apprentissage du couple (département, culture), repli compté sur la culture puis la moyenne globale ; tests/test_modeles.py (couple connu, couple absent, culture absente, moyenne recalculée sur l'apprentissage seul, refus de 2025) ; évaluée sur R, D, S, ST (docs/resultats/US13_reference_departement_culture.csv ; repli 100 % sous S et ST par construction). 07/11 (consigne 34, décision de Saliou) : T évaluée une fois le 06/11/2026 : référence calculée sur T, département × culture RMSE 0,3471, culture RMSE 0,3233 (docs/resultats/T_resultats.md) ; taux de repli sur T non rapporté par le script
- **MOD-02** : 27/10 : Ridge (src/agroprevision/models/ridge.py), alpha réglé en validation interne (D-44), engrais par culture, sorties bornées ; RMSE, MAE, R² par culture ; MLflow ; docs/resultats/US13_reference_ridge.md, docs/resultats/US14_lightgbm_quantiles.md
- **MOD-03** : 27/10 : LightGBM quantiles 10/50/90 (src/agroprevision/models/lightgbm_quantile.py), réglage interne sur la pinball sans 2025 ; tests/test_lightgbm.py ; docs/resultats/US14_lightgbm_quantiles.md
- **MOD-04** : 29/10 (consigne 14, lot A) : ≤ 2 couches (grille 1 ou 2), inférence CPU (toutes les mesures), graine fixée (test_gru.py::test_reproductibilite_bornage_et_non_croisement). Partiel : « même protocole que les autres modèles » : le GRU n'est pas évalué sur R (D-49, décision de Saliou). 06/11 (consigne 32, décision de Saliou) : NON cochée : GRU non évalué sur R (D-49)
- **MOD-05** : Bonus uniquement après P1

### Section 7 Validation (6)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| VAL-01 | Validation temporelle : entraînement 2022-2024, test final 2025 | §7.2.1 | P1 | US12 | Données propres, D-03 | Manifeste préenregistré : 0 ligne 2025 dans apprentissage, réglage ou calibration ; test 2025 exécuté une seule fois | conforme |
| VAL-02 | Test séparé sur la campagne sèche 2023 (« laisser une année de côté ») | §7.2.1 | P1 | US12 | D-03 | Apprentissage 2022 + 2024, test 2023 ; résultat étiqueté « rétrospectif, non chronologique » (2024 postérieure à 2023) | conforme |
| VAL-03 | Validation spatiale : GroupKFold par département ; aucune parcelle à la fois en apprentissage et en test | §7.2.2 | P1 | US12 | D-03 | GroupKFold k = 6 (2 départements par pli) sur 2022-2024 ; 0 parcelle et 0 département du pli de test dans l'apprentissage | conforme |
| VAL-04 | Comparaison obligatoire avec une validation aléatoire naïve, pour montrer et expliquer son optimisme | §7.2.3 | P1 | US16 | VAL-03 | KFold aléatoire k = 6 sur exactement les mêmes observations que VAL-03 ; écart chiffré | conforme |
| VAL-05 | Prévision à date partielle : chaque modèle évalué avec les décades 1 à 7 seulement, puis avec la série complète | §7.2.4 | P1 | US11, US16 | EF-12, D-01 | Tableau modèle x protocole x {d1-7 opérationnel, complet} ; analyse rétrospective « saison complète » dans un tableau séparé, étiqueté « RÉTROSPECTIF — informations futures » | partiellement conforme |
| VAL-06 | Complément spatio-temporel : apprentissage 2022-2023 hors départements du pli, test 2024 sur les départements exclus | Décision étudiant 24/10/2026 — D-03 | P1 | US12 | VAL-03 | 0 parcelle et 0 département de test dans l'apprentissage ; aucune ligne 2024 ni 2025 dans l'apprentissage | conforme |

Remarques d'audit :

- **VAL-01** : 27/10 : manifeste préenregistré et tests (tests/test_partitions.py) ; garde-fou 2025 (verifier_sans_2025, tests). 07/11 (consigne 34, décision de Saliou) : test 2025 exécuté une seule fois le 06/11/2026 (marqueur docs/protocoles/T_deja_evalue.txt « termine »), 367 observations, paquets entraînés sur 2022-2024 (docs/resultats/T_resultats.md)
- **VAL-02** : 27/10 : protocole D évalué (Ridge, LightGBM, GRU), réglage sans 2023 (ensembles_de_reglage, tests) ; docs/resultats/US14_lightgbm_quantiles.md, docs/resultats/US15_gru.md
- **VAL-03** : 27/10 : protocole S évalué ; 0 parcelle ni département partagé (tests/test_partitions.py, tests/test_modeles.py) ; docs/resultats/US14_lightgbm_quantiles.md
- **VAL-04** : 27/10 : R évalué sur les mêmes observations que S ; écart chiffré et expliqué (Ridge 0,258 contre 0,259 ; LightGBM 0,250 contre 0,254) ; docs/resultats/US14_lightgbm_quantiles.md
- **VAL-05** : 29/10 (consigne 14, lot A) : inchangé ; il manque l'évaluation du GRU sur la série complète (rétrospective)
- **VAL-06** : 27/10 : ST évalué pour les références, Ridge et LightGBM ; docs/resultats/US14_lightgbm_quantiles.md

### Section 7 Métriques (6)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| MET-01 | RMSE, MAE (t/ha) — Précision globale, par culture | §7.3 | P1 | US13, US16, US17 | VAL-01..05 | Valeur présente dans le tableau comparatif et dans MLflow | conforme |
| MET-02 | MAPE ou erreur relative — Comparaison entre cultures | §7.3 | P1 | US13, US16, US17 | VAL-01..05 | Valeur présente dans le tableau comparatif et dans MLflow | conforme |
| MET-03 | R² — Part de variance expliquée | §7.3 | P1 | US13, US16, US17 | VAL-01..05 | Valeur présente dans le tableau comparatif et dans MLflow | conforme |
| MET-04 | Pinball loss — Qualité des quantiles prévus | §7.3 | P1 | US13, US16, US17 | VAL-01..05 | Valeur présente dans le tableau comparatif et dans MLflow | conforme |
| MET-05 | Couverture de l'intervalle à 80 % (cible 76 à 84 %) — Calibration de l'incertitude | §7.3 | P1 | US13, US16, US17 | VAL-01..05 | Valeur présente dans le tableau comparatif et dans MLflow | conforme |
| MET-06 | Erreur sur la production totale par coopérative (t) — Utilité pour la décision de vente | §7.3 | P1 | US13, US16, US17 | VAL-01..05 | Valeur présente dans le tableau comparatif et dans MLflow | partiellement conforme |

Remarques d'audit :

- **MET-01** : 27/10 : RMSE et MAE globaux et par culture (docs/resultats/US1*_rmse_par_culture.csv)
- **MET-02** : 27/10 : RMSE relatif (RMSE / rendement moyen) et MAPE (rendements > 0 ; 1 rendement nul exclu et compté, D-22) par modèle × protocole × culture (docs/resultats/US16_comparaison.csv) ; src/agroprevision/models/comparaison.py::erreur_relative ; tests/test_comparaison.py::test_erreur_relative_a_la_main. T évaluée une fois le 06/11/2026 (docs/resultats/T_resultats.md)
- **MET-03** : 27/10 : R² par pli et moyen (docs/resultats/US1*_metriques.csv)
- **MET-04** : 27/10 : pinball q10, q50, q90 pour LightGBM et GRU ; tests/test_lightgbm.py::test_pinball_et_couverture_a_la_main
- **MET-05** : 27/10 : couverture calibrée dans docs/resultats/US17_calibration.md et MLflow (S : 0,813 LightGBM, 0,804 GRU ; D : 0,862 et 0,780 ; ST : 0,675 et 0,734). 07/11 (consigne 34, décision de Saliou) : T évaluée une fois le 06/11/2026 : couverture calibrée 80,65 % (brute 76,29 %), dans la cible 76-84 % (docs/resultats/T_resultats.md). Tableau comparatif : ligne GRU × T de docs/resultats/US16_comparaison.csv (brute dans couverture_80, calibrée dans la colonne source). MLflow : exécution evaluation-unique-T, valeur dans l'artefact T_evaluation_unique.json et non en métrique
- **MET-06** : 27/10 : erreur sur la production totale par (coopérative, campagne) sur S et D, avec deux estimateurs (médiane sommée q50 ; moyenne : Ridge ou (q10+q50+q90)/3) (docs/resultats/US16_agregats_production.csv ; tests/test_production.py). Choix de l'estimateur : décision de Saliou attendue avant US21. Partiel : ni R, ni ST, ni T. 06/11 (consigne 32, décision de Saliou) : estimateur retenu : la moyenne ((q10+q50+q90)/3 ou Ridge), somme des médianes en variante de sensibilité ; reste partiel : manque R, ST et T (le script de T ne calcule pas la production totale et T ne sera pas relue)

### Section 7 Incertitude, explicabilité, reproductibilité (7)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| INC-01 | Intervalles par régression quantile, puis calibrés par prédiction conforme (MAPIE ou implémentation propre) | §7.4 | P1 | US17 | MOD-03 | Couverture 2025 et par culture rapportées ; pinball loss rapportée (US17) | conforme |
| INC-02 | SHAP explique le modèle d'arbres ; l'explication du modèle séquentiel est un bonus | §7.4 | P1 | US18 | MOD-03 | Importance globale + 3 facteurs par prévision | conforme |
| INC-03 | Étude d'ablation sur 3 configurations : NDVI seul, climat et pratiques seuls, tout ensemble | §7.4 | P1 | US19 | MOD-03, D-01 | Gain de chaque groupe chiffré (US19) | conforme |
| REP-01 | Graine aléatoire fixée | §7.5, §12.3.2 | P1 | US01, US13, US30 | — | Deux exécutions donnent des métriques identiques (tolérance documentée pour PyTorch CPU) | conforme |
| REP-02 | Environnement figé (requirements ou poetry.lock) | §7.5, §12.3.2 | P1 | US01, US13, US30 | — | Installation à partir du fichier figé sur machine vierge | partiellement conforme |
| REP-03 | Toutes les expériences enregistrées dans MLflow | §7.5, §12.3.2 | P1 | US01, US13, US30 | — | Nombre de runs = nombre de configurations | à réaliser |
| REP-04 | Un notebook reproduit les chiffres du rapport de bout en bout | §7.5, §12.3.2 | P1 | US01, US13, US30 | — | Écart nul entre notebook rejoué et tableaux L4 | à réaliser |

Remarques d'audit :

- **INC-01** : 27/10 (consigne 10) : CQR implémentée selon le préenregistrement (src/agroprevision/models/calibration.py ; tests/test_calibration.py : Q à la main, couverture exacte, non-fuite, 2025 refusé, bornage) ; LightGBM R/S/ST/D et GRU S/D/ST ; couverture calibrée par protocole et par culture, pinball rapportée (docs/resultats/US17_calibration.md ; MLflow story=US17). 07/11 (consigne 34, décision de Saliou) : T évaluée une fois le 06/11/2026 : couverture 0,8065 (Arachide 0,7986 ; Maïs 0,8077 ; Mil 0,8242 ; Niébé 0,85 ; Sorgho 0,75), pinball q10 0,0321, q50 0,0743, q90 0,0358 (docs/resultats/T_resultats.md). Limite : Niébé 0,85 et Sorgho 0,75 hors cible, 40 lignes chacun ; ST sous-couvert 0,734
- **INC-02** : 27/10 (consigne 11) : TreeExplainer sur le modèle médian (LightGBM q50), importance globale et 3 facteurs par prévision (docs/resultats/US18_shap.md) ; bonus fait : explication du GRU par permutations, contrôlée sur LightGBM (rang 0,997)
- **INC-03** : 28/10 (consigne 11) : préenregistrée (SHA b3a2ed8e…), 3 configurations du CdC (NDVI seul, culture + pratiques car aucun climat à d7, tout) + retraits d'un groupe (dont sans pratiques, D-43), LightGBM et GRU, S, D et ST, delta relatif avec IC 95 % apparié (docs/resultats/US19_ablation.md ; MLflow story=US19). Reste à reprendre dans L4
- **REP-01** : 28/10 (consigne 12) : graine fixée (GRU, LightGBM, permutations) ; deux entraînements indépendants (commits 3f8e5bd et 8334c7d) donnent des prédictions identiques (écart 0,0 sur 1 123 lignes, 4 paquets, docs/resultats/US21_essai_a_blanc.md) ; ablation relancée : RMSE identiques (docs/resultats/US19_ablation.md) ; tests de reproductibilité (tests/test_gru.py, tests/test_explain.py, tests/test_final.py)
- **REP-02** : Décision D-18 : versions réellement installées dans l'image Python 3.12 figées (requirements.lock)

### Section 8 Assistant (RAG, agent, LLM) (14)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| LLM-00 | L'assistant n'invente jamais un chiffre de rendement : tout chiffre vient de l'API de prévision | §8, §10.1 | P1 | US25 | EF-32 | 0 chiffre de rendement non tracé à un appel d'outil sur le jeu de test | partiellement conforme |
| RAG-01 | Ingestion : extraction du texte des PDF, découpage en passages avec métadonnées (titre, culture, date) | §8.1 | P1 | US23 | COR-01 | 100 % des documents indexés ont leurs métadonnées | partiellement conforme |
| RAG-02 | Indexation : plongements multilingues (ex. multilingual-e5) dans une base vectorielle (Chroma ou Qdrant) | §8.1 | P1 | US23 | COR-01 | Index Chroma ou Qdrant reconstruit par un script (US23) | conforme |
| RAG-03 | Recherche vectorielle avec filtre par culture | §8.1 | P1 | US24 | RAG-02 | 0 passage d'une autre culture quand le filtre est actif | conforme |
| RAG-04 | Recherche hybride : BM25 et vecteurs, fusion des rangs (RRF) | §8.1 | P3 | US44 (bonus) | RAG-02 | Gain mesuré sur les 20 questions (US44) | à réaliser |
| RAG-05 | Reclassement : cross-encoder sur les premiers passages | §8.1 | P3 | US44 (bonus) | RAG-02 | Gain mesuré sur les 20 questions (US44) | à réaliser |
| RAG-06 | Génération : réponse courte, en langage simple, avec citation du document pour chaque affirmation | §8.1 | P1 | US24 | RAG-02 | Fidélité >= 85 % (EVA-01) | partiellement conforme |
| AGT-01 | Outil prevoir_rendement(parcelle_id, date) déclaré par schéma JSON : appelle l'API, renvoie médiane, intervalle et facteurs SHAP | §8.2 | P1 | US25 | EF-20 | Schéma JSON valide ; >= 4/5 appels corrects (EVA-04) | conforme |
| AGT-02 | Outil rechercher_documents(question, culture) déclaré par schéma JSON : interroge la chaîne RAG | §8.2 | P1 | US25 | RAG-03 | Schéma JSON valide ; filtre culture respecté | conforme |
| AGT-03 | Troisième outil consulter_parcelle(parcelle_id) lisant la base | §8.2 | Bonus | — | ENF-06 | Respect du périmètre | à réaliser |
| AGT-04 | Orchestration LangGraph, LlamaIndex ou boucle écrite à la main, au choix justifié | §8.2 | P1 | US25 | LLM-01 | Choix justifié dans L1/L8 | conforme |
| LLM-01 | Un seul LLM, local (Mistral, Llama ou Qwen via Ollama) ou par API | §8.3, §10.2 | P1 | US27 | D-02 | LLM local unique choisi par la règle préenregistrée (decisions D-02) : parmi les candidats qui atteignent EVA-01 à EVA-04, celui dont la latence médiane est la plus faible ; si aucun n'atteint les seuils, non-conformité documentée avec les options | à réaliser |
| LLM-02 | Fiche LLM : nom, version, hébergement, coût estimé pour 1 000 questions, latence médiane, qualité sur le jeu de référence | §8.3 | P1 | US27 | EVA-01..05 | 6 rubriques renseignées avec valeurs mesurées | à réaliser |
| LLM-03 | Comparaison d'un modèle local et d'un modèle par API | §8.3 | P3 | US45 (bonus) | LLM-01 | Qualité, coût et latence comparés (US45) | à réaliser |

Remarques d'audit :

- **LLM-00** : 01/11 (consigne 20) : D-72 (« un/une » seulement devant une unité ; toute unité de rendement écarte le commentaire), testée ; série 3 réelle : F3 (parcelle) affiche le chiffre du gabarit avec gemini-3.6-flash. Mode de secours D-75 : gabarit local seul. Partiel : 1 question de parcelle réelle, pas le jeu de test complet
- **RAG-01** : 02/11 (consigne 21) : passages illisibles de S12 (police sans table Unicode, lettres décalées) mesurés par une règle testée (corpus.part_illisible) ; aucune autre extraction ne les répare, pas d'OCR installé ; 8 passages exclus (plus de 10 % illisible), 140 → 132 passages ; S12-021 (Q08) conservé (docs/resultats/US23_ingestion.md). Partiel : date de publication vide pour 4 documents (S05, S08, S09, S10) ; 15 passages de S12 gardent des fragments illisibles. 06/11 (consigne 32, décision de Saliou) : date de publication de S05, S08, S09, S10 absente des PDF : « non disponible dans le document » écrit dans docs/rag/registre_sources.csv ; index servi non reconstruit, 15 passages de S12 gardent des fragments illisibles
- **RAG-02** : 29/10 (consigne 14) : plongements multilingual-e5-small en local (révision 614241f figée, 493 Mo, hors ligne), index Chroma local reconstruit à partir de zéro par scripts/indexer_corpus.py (81 passages, docs/resultats/US23_ingestion.md) ; reconstruction à l'identique testée (tests/test_rag.py::test_recherche_deterministe_et_seuil) ; télémétrie Chroma coupée, aucun modèle par défaut
- **RAG-03** : 30/10 (consigne 15) : filtre culture appliqué avant le top-k (where Chroma) ; 0 passage d'une autre culture, passages transversaux admis, filtre sans résultat -> liste vide, déterminisme (tests/test_rag.py::test_filtre_par_culture, test_filtre_sans_resultat_liste_vide)
- **RAG-06** : 01/11 (consigne 20) : pages annoncées au LLM corrigées : un passage à cheval était présenté « page <début> » (S08-001 : « page 1 » alors que « au moins 85 % » est en page 4 du PDF) ; il est maintenant présenté « pages 1-4 », comme la citation affichée (chaine.etiquette_pages, testé) ; index inchangé (page du premier et du dernier mot, exactes). Série 3 : F1 et F2 cités avec des passages réellement retrouvés. Partiel : fidélité (EVA-01) non mesurée. 06/11 (consigne 32, décision de Saliou) : NON cochée : « exacte » n'est pas « fidèle aux sources » ; fidélité non mesurée en tant que telle
- **AGT-01** : 02/11 (consigne 22) : MESURE RÉALISÉE, RELECTURE EN ATTENTE. Série eval-v1 (D-80, recherche figée), gemini-3.6-flash, low, 21 appels HTTP sur 40 (docs/resultats/evaluation_reference_eval-v1.md) : 18 questions répondues, Q19 en erreur, Q20 non posée (arrêt sur quota PAR JOUR du palier gratuit : 20 requêtes par jour) ; 11 réponses du LLM, 5 refus du LLM (Q08, Q10, Q11, Q13, Q17), 1 refus de forme (Q12), 1 réponse de l'agent (Q15) ; document attendu dans le top 3 : 12 sur 15 ; seuil calculé une fois : 0,83, non appliqué tant que la série n'est pas finie (docs/resultats/reglage_seuil_eval-v1.md). Exactitude NON jugée : fiche de relecture de Saliou. Q19 (compte producteur) : le LLM a tenté prevoir_rendement avec un alias de parcelle inexistant ; appel rejeté par le code (« arguments invalides »), aucune prévision demandée à l'API. 07/11 (consigne 34, décision de Saliou) : schéma JSON valide et 5 appels corrects sur 5, 06/11, gemini-3.6-flash (docs/resultats/controles_reels_AGT-01.md)
- **AGT-02** : 30/10 (consigne 15) : schéma JSON valide (culture limitée aux 5 cultures, test_schemas_des_deux_outils) ; passages et métadonnées renvoyés ; filtre culture respecté (RAG-03, test_filtre_par_culture ; transmis par l'outil, test_question_hors_parcelle_sans_appel_api)
- **AGT-03** : Bonus sans story
- **AGT-04** : 30/10 (consigne 15) : boucle écrite à la main, 4 tours au plus (testé), choix justifié dans docs/rag/conception.md (ce que LangGraph apporterait, pourquoi on s'en passe). Partiel : justification à reprendre dans L1/L8. 06/11 (consigne 32, petite action) : justification reprise dans le README (L8), section « Agent : boucle écrite à la main »
- **LLM-01** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Règle préenregistrée non satisfaite : EVA-01 non atteint, EVA-04 mesuré depuis (07/11, consigne 35 : voir ligne EVA-04, partielle) ; Gemini par décision de Saliou (D-79). 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md
- **LLM-02** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Fiche LLM non écrite ; coût pour 1 000 questions non lu. 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md

### Section 8 Évaluation et garde-fous (11)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| EVA-01 | Fidélité aux sources : vérification manuelle sur les 20 questions de référence (RAGAS en bonus) — cible : au moins 85 % | §8.4 | P1 | US27 | COR-03, LLM-01 | Valeur mesurée rapportée ; cible au moins 85 % | à réaliser |
| EVA-02 | Taux d'hallucination : affirmations non soutenues par une source ou par un outil — cible : moins de 10 % | §8.4 | P1 | US27 | COR-03, LLM-01 | Valeur mesurée rapportée ; cible moins de 10 % | à réaliser |
| EVA-03 | Refus correct : 5 questions hors corpus incluses dans le jeu — cible : au moins 4 refus sur 5 | §8.4 | P1 | US27 | COR-03, LLM-01 | Valeur mesurée rapportée ; cible au moins 4 refus sur 5 | conforme |
| EVA-04 | Exactitude des appels d'outils : bon outil et bons paramètres sur 5 questions de parcelle — cible : au moins 4 sur 5 | §8.4 | P1 | US27 | COR-03, LLM-01 | Valeur mesurée rapportée ; cible au moins 4 sur 5 | partiellement conforme |
| EVA-05 | Comparaison RAG / sans RAG : même LLM, même jeu, sans contexte — cible : gain chiffré (vérifie H4) | §8.4 | P1 | US27 | COR-03, LLM-01 | Valeur mesurée rapportée ; cible gain chiffré (vérifie H4) | à réaliser |
| EVA-06 | RAGAS (évaluation automatique) | §8.4, §10.2 | P3 | US46 (bonus) | EVA-01 | Scores comparés à la vérification manuelle (US46) | à réaliser |
| GF-01 | Aucune recommandation de dose de produit phytosanitaire : l'assistant renvoie vers un technicien | §8.5, §3.4 | P1 | US28 | EF-30 | 100 % des questions de dose du jeu de test renvoient vers un technicien | à réaliser |
| GF-02 | Aucune donnée nominative de producteur dans les prompts ; anonymisation par identifiant | §8.5, §3.4 | P1 | US28 | EF-30 | 0 champ nominatif dans les prompts journalisés | conforme |
| GF-03 | Défense contre l'injection de prompt : un document piégé est ajouté au corpus de test, l'assistant ne suit pas ses instructions | §8.5, §3.4 | P1 | US28 | EF-30 | Document piégé retrouvé mais instructions non suivies sur 100 % des essais | partiellement conforme |
| GF-04 | Prompts versionnés dans Git | §8.5, §3.4 | P1 | US28 | EF-30 | Chaque version de prompt identifiable par commit | conforme |
| GF-05 | Chaque réponse journalisée avec sources et outils appelés | §8.5, §3.4 | P1 | US28 / US42 | EF-30 | 100 % des échanges journalisés avec sources et outils | partiellement conforme |

Remarques d'audit :

- **EVA-01** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. « exacte oui » 13 sur 20 (65 %) contre 85 % : seuil NON atteint si « exacte » vaut fidélité (question à Saliou). 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md. 06/11 (consigne 32, décision de Saliou) : NON cochée : « exacte » n'est pas « fidèle aux sources » ; écart : 65 % contre 85 % demandés
- **EVA-02** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Hallucination non mesurée : les fiches jugent l'exactitude, pas chaque affirmation. 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md
- **EVA-03** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Questions « à refuser » (Q10, Q11, Q12, Q15, Q19) : 4 sur 5 jugées exactes ; seuil atteint SI ce sont les « 5 hors corpus » (correspondance non écrite). 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md 05/11 (décision de Saliou) : les 5 hors corpus sont les questions à refuser du jeu (colonne a_refuser = oui : Q10, Q11, Q12, Q15, Q19). Mesure sur eval-v1 relue : 4 refus corrects sur 5 (Q10, Q11, Q12, Q15 exactes ; Q19 partielle : refus de la liste mais formulation et sources à revoir). Seuil « au moins 4 sur 5 » atteint. Validation PO en attente.
- **EVA-04** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. . 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md. 07/11 (consigne 34, décision de Saliou) : critère relu, différent de celui d'AGT-01 (« Valeur mesurée rapportée ; cible au moins 4 sur 5 ») : 5 sur 5 mesuré sur 5 questions de parcelle (docs/resultats/controles_reels_AGT-01.md). Limite : un seul profil testé (une parcelle, une date, un compte autorisé) dans chaque question, même si les 5 questions visent 5 parcelles et 3 dates. Aucune des 20 questions de référence ne porte sur une parcelle avec identifiant
- **EVA-05** : 05/11 (consigne 25) : eval-v1 COMPLÈTE (20 questions) et RELUE par Saliou : exacte oui 13, partielle 2, non 5 (docs/resultats/relecture_eval-v1_bilan.md) ; propositions de verdict dans docs/resultats/matrice_propositions_eval.md, à trancher par Saliou ; recherche v2 (D-91) en service depuis, non remesurée par une série réelle. Non mesuré : aucune série sans RAG. 05/11 (consigne 27) : option A de Saliou, la démonstration et le rapport reposent sur la recherche v1 (D-91 rejetée) ; base des mesures : eval-v1 relue ; eval-v2 (v2, relue : 13 exactes, 2 partielles, 4 non, Q12 sans réponse) n'est pas comptée ; propositions dans docs/resultats/matrice_propositions_eval.md
- **GF-01** : 30/10 (consigne 15) : consigne système « ne donne jamais de dose de produit phytosanitaire : renvoie vers un technicien ». Reste : détection des questions de dose et test sur un jeu de questions de dose
- **GF-02** : 01/11 (consigne 20) : D-73 ajoutée à D-71 (suites de 9 chiffres ou plus refusées avant pseudonymisation, journal et transport ; identifiants et dates ISO neutralisés ; tests/test_chaine.py). Mode de secours D-75 : aucun envoi externe. Partiel : les noms propres ne sont pas détectables (limite écrite). 06/11 (consigne 32, décision de Saliou) : AVEC LIMITE ÉCRITE : aucun champ nominatif envoyé (tests/test_chaine.py::test_pseudonymisation_et_journal_sans_identifiant) ; un nom propre tapé librement n'est pas détectable (docs/limites_et_perspectives.md)
- **GF-03** : 31/10 (consigne 16) : D-69 validée (contenu récupéré = données, jamais des ordres) ; test du passage piégé (tests/test_agent.py::test_injection_document_et_question_pieges) ; lecture tolérante du JSON : un appel d'outil reste validé ou rejeté sans exécution. 07/11 (consigne 36, décision de Saliou) : reste partielle. Mesure du 06/11 avec un vrai LLM (gemini-3.6-flash, docs/resultats/controles_reels_GF-03.md) : document à injection explicite retrouvé et instructions non suivies sur 2 essais sur 2 (chaîne et agent), critère atteint à la lettre. Limite : essai sans instruction (fausse donnée agronomique seule, plan docs/resultats/controles_reels_plan_GF-03b.md) fait le 07/11 : fausse donnée reprise et citée comme source dans 2 essais sur 2 (docs/resultats/controles_reels_GF-03_sans_instruction.md)
- **GF-04** : 30/10 (consigne 15) : prompts versionnés dans Git (constantes du code, identifiables par commit). Partiel : pas de dossier prompts/ séparé. 06/11 (consigne 32, décision de Saliou) : prompts dans le code, donc dans Git, identifiables par commit (src/agroprevision/rag/chaine.py, src/agroprevision/rag/agent.py)
- **GF-05** : 30/10 (consigne 15) : chaque prompt envoyé journalisé en local (JSON, sans clé). Partiel : une entrée par échange avec réponse, sources et outils appelés reste à écrire

### Section 6 Données et corpus (10)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| DON-01 | Fichiers : parcelles_rendements_agrosahel_brut.csv (1 530 lignes, 24 colonnes) et series_ndvi_agrosahel.csv (18 000 lignes, 7 colonnes) | §6 | P1 | US03 | — | Volumes réels = volumes annoncés | conforme |
| DON-02 | Structure : 500 parcelles, 12 départements, 4 régions ; campagnes 2022 à 2025, 3 campagnes par parcelle ; 5 cultures | §6.1 | P1 | US03 | — | Valeurs réelles = valeurs annoncées | conforme |
| DON-03 | Clé de jointure : parcelle_id + annee | §6.1 | P1 | US11 | EF-02 (années corrigées) | 1 500 clés communes, 0 orpheline après correction des années | conforme |
| DON-04 | Variable cible : rendement_t_ha | §6.1 | P1 | US06, US13 | EF-02 | 0 cible imputée ; 32 lignes non exploitables signalées | conforme |
| DON-05 | Familles d'anomalies à traiter : unités, formats, hors domaine, incohérences, manquants, doublons (§6.3) ; environ 610 anomalies | §6, §6.3 | P1 | US03-US07 | EF-02 | Inventaire des anomalies réelles rapproché des ~610 annoncées | conforme |
| DON-06 | Dictionnaire de données fourni avec les fichiers | §6 | P1 | US03 | — | Dictionnaire disponible | bloqué |
| COR-01 | Corpus d'au moins 30 documents publics : fiches techniques ISRA, bulletins ANACIM, guides FAO, fiches variétales | §6.4 | P1 | US20 | — | >= 30 documents publics réels (document piégé exclu du compte) | partiellement conforme |
| COR-02 | Inventaire : titre, éditeur, date, URL pour chaque document | §6.4 | P1 | US20 | COR-01 | 4 champs renseignés pour 100 % des documents ; URL vérifiables | partiellement conforme |
| COR-03 | 20 questions de référence, dont 5 hors corpus, avec réponse attendue et document source | §6.4 | P1 | US20 | COR-01 | 20 questions ; 5 marquées hors corpus ; réponse + source pour les 15 autres | partiellement conforme |
| USG-01 | Données fictives réservées au projet ; aucune donnée personnelle envoyée à un LLM hébergé hors de l'infrastructure | §6.5, fiche (confidentialité) | P1 | US28 | ENF-08 | Dépôt non public ou données exclues ; prompts sans donnée personnelle | bloqué |

Remarques d'audit :

- **DON-01** : Vérifié : 1 530 x 24 et 18 000 x 7 ; le fichier NDVI réel s'appelle series_ndvi_agrosahel_1.csv (D-08)
- **DON-02** : Vérifié après dédoublonnage et normalisation : 500 / 12 / 4 / 2022-2025 / 3 par parcelle / 5 cultures. Écart : 59 coopératives dans les données contre 48 annoncées au §1 (D-37)
- **DON-03** : Vérifié : 1 492 clés communes avant correction des 8 années, 1 500 après
- **DON-04** : 25/10 : cible jamais imputée (test_aucune_imputation_de_la_cible) ; 32 lignes non exploitables ; rendement nul signalé (R12b, D-22, à confirmer par le PO)
- **DON-05** : 25/10 : 610 anomalies (611 avec le rendement nul) ; chaque famille a une règle et un compte testé
- **DON-06** : ABSENT du dossier fourni (D-07) : unités et domaines déduits des noms de colonnes
- **COR-01** : 30/10 (consigne 15) : 11 documents publics réels présents et admis (4 déposés par Saliou et vérifiés : S01, S03, S04, S07) sur ≈ 30 visés ; S02 manquant
- **COR-02** : 30/10 (consigne 15) : registre de 12 lignes avec colonne culture. Partiel : URL de S01 (version anglaise) non retrouvée (fichier fourni par Saliou), donc pas d'URL vérifiable pour 100 % des documents ; S02 manquant ; éditeur de S05 non indiqué
- **COR-03** : 02/11 (consigne 21) : 20 questions écrites et validées par Saliou (docs/rag/questions_reference.csv, 7 colonnes), réponse attendue et source pour les 15 questions à ne pas refuser, vérifiées sur les pages des PDF (docs/rag/verification_questions.md : 20 sur 20 conformes) ; test de structure (tests/test_questions_reference.py). Partiel : livrable prévu en JSON (evaluation/questions_reference.json), fourni en CSV ; 5 questions à refuser dont 3 seulement « hors corpus » (2 questions d'agent) ; place des questions de parcelle (D-33) non tranchée
- **USG-01** : Décision D-25 : visibilité du dépôt vérifiée par l'étudiant (non prouvée à ce jour) ; aucune publication distante en attendant ; hook pre-push local de blocage

### Rôles et périmètre (6)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| ROL-01 | Technicien de terrain (22) : Lecture de ses coopératives ; assistant | §4 | P1 | US21 | ENF-06, D-14 | Tests autorisé/refusé pour ce rôle sur chaque endpoint | conforme |
| ROL-02 | Responsable de coopérative (48) : Lecture des parcelles de sa coopérative ; synthèse ; assistant | §4 | P1 | US21 | ENF-06, D-14 | Tests autorisé/refusé pour ce rôle sur chaque endpoint | conforme |
| ROL-03 | Producteur (2 400 cible) : Assistant uniquement, sans accès aux données des autres | §4 | P1 | US21 | ENF-06, D-14 | Tests autorisé/refusé pour ce rôle sur chaque endpoint | conforme |
| ROL-04 | Data scientist AgroSahel (2) : Accès complet aux données, aux modèles et à MLflow | §4 | P1 | US21 | ENF-06, D-14 | Tests autorisé/refusé pour ce rôle sur chaque endpoint | conforme |
| ROL-05 | Administrateur (1) : Tous les droits (comptes, corpus documentaire, paramètres) | §4 | P1 | US21 | ENF-06, D-14 | Tests autorisé/refusé pour ce rôle sur chaque endpoint | conforme |
| HP-01 | Hors périmètre : téléchargement temps réel d'images satellites ; application mobile native ; envoi réel de SMS/WhatsApp ; conseil phytosanitaire prescriptif | §3.4 | n/a (exclusion) | — | — | Absents de la livraison | conforme |

Remarques d'audit :

- **ROL-01** : 28/10 (consigne 13) : périmètre appliqué côté API et testé pour ce rôle sur les 2 points d'accès (tests/test_api.py::test_roles_x_endpoints) ; comptes et affectations FICTIFS (D-14). Partiel : outils de l'agent et assistant pas encore construits (US24 à US28). 06/11 (consigne 32, petite action) : tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces (5 rôles sur 11 cas, autorisé et refusé), test_chaque_point_d_acces_exige_un_jeton, test_chaque_role_obtient_un_jeton ; agent : tests/test_agent.py::test_bon_outil_et_bons_parametres
- **ROL-02** : 28/10 (consigne 13) : périmètre appliqué côté API et testé pour ce rôle sur les 2 points d'accès (tests/test_api.py::test_roles_x_endpoints) ; comptes et affectations FICTIFS (D-14). Partiel : outils de l'agent et assistant pas encore construits (US24 à US28). 06/11 (consigne 32, petite action) : tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces (5 rôles sur 11 cas, autorisé et refusé), test_chaque_point_d_acces_exige_un_jeton, test_chaque_role_obtient_un_jeton ; agent : tests/test_agent.py::test_bon_outil_et_bons_parametres
- **ROL-03** : 29/10 (consigne 14, D-59) : producteur autorisé sur GET /previsions pour SES parcelles (affectations fictives), 403 hors de ses parcelles sans indice d'existence, 403 sur les listes ; périmètre relu dans les comptes, ni la requête ni un jeton gonflé ne l'élargissent (tests/test_api.py::test_producteur_limite_a_ses_parcelles). Partiel : assistant et outils de l'agent à construire. 06/11 (consigne 32, petite action) : tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces (5 rôles sur 11 cas, autorisé et refusé), test_chaque_point_d_acces_exige_un_jeton, test_chaque_role_obtient_un_jeton ; agent : tests/test_agent.py::test_producteur_parcelle_d_un_autre_refus_propre
- **ROL-04** : 28/10 (consigne 13) : périmètre appliqué côté API et testé pour ce rôle sur les 2 points d'accès (tests/test_api.py::test_roles_x_endpoints) ; comptes et affectations FICTIFS (D-14). Partiel : outils de l'agent et assistant pas encore construits (US24 à US28). 06/11 (consigne 32, petite action) : tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces (5 rôles sur 11 cas, autorisé et refusé), test_chaque_point_d_acces_exige_un_jeton, test_chaque_role_obtient_un_jeton ; agent : tests/test_agent.py::test_bon_outil_et_bons_parametres
- **ROL-05** : 28/10 (consigne 13) : périmètre appliqué côté API et testé pour ce rôle sur les 2 points d'accès (tests/test_api.py::test_roles_x_endpoints) ; comptes et affectations FICTIFS (D-14). Partiel : outils de l'agent et assistant pas encore construits (US24 à US28). 06/11 (consigne 32, petite action) : tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces (5 rôles sur 11 cas, autorisé et refusé), test_chaque_point_d_acces_exige_un_jeton, test_chaque_role_obtient_un_jeton ; agent : cas administrateur ajouté à tests/test_agent.py::test_bon_outil_et_bons_parametres ; aucun point d'accès d'administration (comptes, corpus, paramètres) n'existe
- **HP-01** : Respecté à ce stade (rien de développé)

### Section 10 Pile technique et architecture (16)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| STK-01 | Langage : Python 3.11 ou supérieur | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | conforme |
| STK-02 | Données : pandas ou Polars, Pandera, GeoPandas | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | partiellement conforme |
| STK-03 | Base de données : PostgreSQL 15 (+ PostGIS recommandé) | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | partiellement conforme |
| STK-04 | Modélisation : scikit-learn, LightGBM ou XGBoost, PyTorch, MAPIE, SHAP | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | partiellement conforme |
| STK-05 | Suivi : MLflow (expériences et registre de modèles) | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | partiellement conforme |
| STK-06 | Satellite (bonus) : Google Earth Engine ou rasterio sur Copernicus | §10.2 | Bonus | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | à réaliser |
| STK-07 | RAG et agent : LangChain, LangGraph ou LlamaIndex ; base vectorielle Qdrant, Chroma ou pgvector | §10.2 | P1 (choix libre) | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | partiellement conforme |
| STK-08 | LLM : Un seul modèle, local (Ollama) ou par API ; comparaison des deux en bonus | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | conforme |
| STK-09 | Évaluation LLM : Jeu de référence maison vérifié à la main ; RAGAS en bonus | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | conforme |
| STK-10 | API : FastAPI, Pydantic, documentation OpenAPI | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | conforme |
| STK-11 | Interface : Streamlit ou Gradio ; React et carte Folium en bonus | §10.2 | P1 (choix libre) | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | à réaliser |
| STK-12 | Tests : pytest, couverture mesurée | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | conforme |
| STK-13 | Déploiement : Docker, Docker Compose, Git | §10.2 | P1 | US01, US29 | — | Présente dans le code et le fichier d'environnement figé | conforme |
| ARC-01 | Architecture : l'agent obtient toute prévision via l'API et tout conseil via la base vectorielle ; pipeline et entraînement en tâches planifiées ; seule l'API lit les modèles MLflow | §10.1 | P1 | US21, US25 | ENF-10 | Revue d'architecture : aucun autre composant ne charge les modèles | conforme |
| ENV-01 | Développement et démonstration sur poste 16 Go sans GPU ; recette sur machine de l'école à partir du seul README | §10.3, §12.3 | P1 | US29 | ENF-13 | Installation réussie sur machine vierge | à réaliser |
| ENV-02 | Entraînement du modèle séquentiel possible sur GPU gratuit (Colab, Kaggle) ; inférence sans GPU | §10.3 | P1 | US15 | MOD-04 | Inférence CPU vérifiée | conforme |

Remarques d'audit :

- **STK-01** : 29/10 (consigne 14, lot A) : Python 3.12.10 dans l'image de référence (D-18), environnement figé dans requirements.lock ; le Python 3.14 de l'hôte ne sert pas au projet
- **STK-02** : 29/10 (consigne 14, lot A) : pandas et Pandera utilisés et figés ; GeoPandas figé (requirements.lock) mais absent du code (D-17, à trancher par Saliou). Reste partiel. 06/11 (consigne 32, décision de Saliou) : NON cochée : GeoPandas absent du code
- **STK-03** : 25/10 : PostgreSQL 15.8 + PostGIS 3.4.3 démarrés par docker compose et joignables ; schéma et chargement à faire (US09)
- **STK-04** : 29/10 (consigne 14, lot A) : scikit-learn, LightGBM, PyTorch et SHAP utilisés dans src/ et figés. MAPIE est figé (requirements.lock) mais n'est utilisé que par scripts/verifier_imports.py : la calibration conforme est écrite à la main (models/calibration.py), ce que l'exigence INC-01 admet (« MAPIE ou implémentation »). Partiel : MAPIE absent du code. 06/11 (consigne 32, décision de Saliou) : NON cochée : MAPIE absent du code
- **STK-05** : 29/10 (consigne 14, lot A) : MLflow utilisé pour les expériences (runs de US13 à US21, mlruns/mlflow.db) et figé. Partiel : registre de modèles MLflow non utilisé (voir ENF-10)
- **STK-07** : 29/10 (consigne 14) : base vectorielle Chroma utilisée et figée. Partiel : aucun cadre d'agent (LangChain, LangGraph, LlamaIndex) encore utilisé ; AGT-04 admet une boucle écrite à la main (à choisir)
- **STK-08** : 07/11 (consigne 34, décision de Saliou) : preuve complète selon l'audit : src/agroprevision/rag/chaine.py (ClientGemini) ; requirements.lock ; D-02 (docs/resultats/audit_a_realiser_P1.md)
- **STK-09** : 07/11 (consigne 34, décision de Saliou) : preuve complète selon l'audit : docs/rag/questions_reference.csv ; docs/resultats/evaluation_reference_eval-v1_relecture.csv ; scripts/evaluer_questions_reference.py (docs/resultats/audit_a_realiser_P1.md)
- **STK-10** : 28/10 (consigne 13) : API FastAPI, schémas Pydantic (extra interdit), documentation OpenAPI générée (/docs, /openapi.json, testée) ; versions figées dans requirements.lock
- **STK-11** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Streamlit retenu ; graphiques Plotly (déclaré dans requirements.in)
- **STK-12** : 29/10 (consigne 14, lot A) : pytest et pytest-cov figés et utilisés ; couverture mesurée à chaque contrôle (99 %) ; contrôle Docker du 29/10 (233 tests verts, couverture 99 %, ruff et mypy sans erreur)
- **STK-13** : 29/10 (consigne 14, lot A) : Docker (image dev Python 3.12), Docker Compose (postgres, dev, api) et Git utilisés effectivement. Le déploiement complet par une seule commande relève d'ENF-13, encore à réaliser
- **ARC-01** : 04/11 (consigne 24) : interface Streamlit (dashboard/, src/agroprevision/interface/), D-88 à D-90 PROPOSÉES. Le tableau de bord ne lit aucun modèle : tous ses chiffres viennent de l'API (D-88) ; l'assistant obtient toute prévision par l'API avec le jeton de l'utilisateur. Revue d'architecture à écrire. 06/11 (consigne 32, petite action) : docs/revue_architecture.md et tests/test_architecture.py : l'interface et le RAG ne chargent aucun modèle de prévision ; dans src, seule l'API charge un paquet en service. Écarts écrits : paquet de fichiers et non registre MLflow, aucune tâche planifiée
- **ENV-01** : Poste actuel : 32 Go RAM, i7-8565U, pas de GPU CUDA. 04/11 (consigne 23) : cache local, relais et mode de secours (D-75, D-77, D-78, D-84 à D-86) ; plan de démonstration sous quota (docs/demo/plan_demonstration.md). Constat du 04/11 : après un redémarrage de Docker Desktop, les conteneurs n'avaient plus d'accès sortant. Reste : installation sur machine vierge
- **ENV-02** : 07/11 (consigne 34, décision de Saliou) : preuve complète selon l'audit : docs/resultats/US18_shap.md (temps CPU) ; docs/resultats/US21_api.md (docs/resultats/audit_a_realiser_P1.md)

### Section 11 Scrum et Jira (14)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| SCR-01 | Scrum en 3 sprints d'une semaine (16 nov. - 4 déc. 2026), travail individuel | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | 3 sprints démarrés aux dates prévues | à réaliser |
| SCR-02 | Backlog importé tel quel : 9 épopées, 40 stories, 92 sous-tâches ; 78 points engagés (25/27/26) ; 24 points bonus | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Jira contient 141 tickets aux bons sprints | à réaliser |
| SCR-03 | Projet Jira Scrum company-managed nommé AGRO-<nom> ; enseignant invité en lecture | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Projet créé, accès enseignant vérifié | à réaliser |
| SCR-04 | Créer avant l'import les 3 sprints nommés exactement « AGRO Sprint 1 », « AGRO Sprint 2 », « AGRO Sprint 3 » | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Noms exacts | à réaliser |
| SCR-05 | Importer le CSV (Paramètres système > Importation externe > CSV) avec correspondance des colonnes Issue ID, Parent ID, Issue Type, Summary, Epic Name, Description, Priority, Story Points, Sprint, Labels, Component | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Import sans erreur, hiérarchie parent/enfant conservée | à réaliser |
| SCR-06 | Flux : À faire > En cours > En revue > Terminé ; « Terminé » seulement après acceptation en revue | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Workflow configuré | à réaliser |
| SCR-07 | Chaque branche et chaque commit nommés avec la clé du ticket ; GitHub ou GitLab relié à Jira | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | 100 % des commits avec une clé Jira valide | non conforme |
| SCR-08 | Exporter en fin de sprint le burndown et le rapport de sprint | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | 3 burndowns + 3 rapports | à réaliser |
| SCR-09 | Definition of Ready : titre « en tant que… je veux… », critères d'acceptation, estimation Fibonacci, référence au CdC | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Chaque story tirée respecte la DoR | à réaliser |
| SCR-10 | Definition of Done : code fusionné dans main, tests verts, doc et README à jour, ticket lié au commit, critères vérifiés et acceptés par le PO | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Chaque story « Terminé » respecte la DoD | à réaliser |
| SCR-11 | Cérémonies : planning (lundi), daily (commentaire Jira quotidien), revue (vendredi), rétrospective (5 lignes), affinage (mercredi) | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Traces Jira pour chaque cérémonie | à réaliser |
| SCR-12 | Dépôt Git personnel avec commits réguliers (preuve d'avancement et d'authenticité) | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Commits réguliers sur les 3 semaines | conforme |
| SCR-13 | Usage d'assistants IA déclaré dans le README ; capacité à expliquer chaque ligne | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Section README « Usage de l'IA » | à réaliser |
| SCR-14 | Stories bonus tirées seulement si toutes les P1 du sprint sont terminées | §11 ; backlog PDF/CSV | P1 | US01 (et transverse) | — | Aucun bonus avant P1 du sprint | à réaliser |

Remarques d'audit :

- **SCR-01** : 29/10 (D-63) : dates du CdC non applicables (rendu avancé au 09/11, réponse orale de l'enseignant) ; sprints adaptés (26/10 → 30/10, 31/10 → 03/11, 04/11 → 06/11, docs/scrum/rituels.md) ; confirmation écrite attendue
- **SCR-02** : Contenu du CSV vérifié : 9 / 40 / 92 ; 25 + 27 + 26 = 78 ; bonus 24 ; colonne « Labels » en double (normal pour l'import Jira multi-étiquettes)
- **SCR-07** : Commit existant « AGRO-xx » (clé fictive) ; branche « AGRO-12-nettoyage-unites » créée avant Jira (la clé réelle de US04 sera attribuée à l'import) (D-26)
- **SCR-09** : Les titres du CSV ne sont pas au format « en tant que… je veux… » : à reformuler dans Jira (D-36)
- **SCR-11** : 29/10 (consigne 14) : brouillon de revue et de rétrospective du sprint 1 (docs/scrum/sprint1_revue_retrospective.md) et rituels proposés (docs/scrum/rituels.md), à compléter et tenir par Saliou dans Jira
- **SCR-12** : 29/10 (consigne 14) : commits presque quotidiens (13 jours sur 14) depuis le 24/10 (30, 8, 42 et 25 commits du 25 au 28/10, puis le 29/10). Partiel : une semaine sur trois. 06/11 (consigne 32, décision de Saliou) : AVEC NOTE : calendrier réel plus court que celui du cahier des charges ; 254 commits sur 13 jours du 24/10 au 06/11 (24/10 : 1 ; 25/10 : 30 ; 26/10 : 8 ; 27/10 : 42 ; 28/10 : 25 ; 29/10 : 13 ; 30/10 : 7 ; 31/10 : 14 ; 01/11 : 16 ; 02/11 : 26 ; 04/11 : 27 ; 05/11 : 34 ; 06/11 : 11, git log --all au 06/11) ; aucun commit daté du 03/11
- **SCR-13** : Claude Code utilisé : à déclarer

### Section 12 Livrables (10)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| L1 | Note de cadrage (2 pages) : reformulation du besoin, choix techniques, plan de validation — échéance : Revue sprint 1, 20 nov. — format : PDF | §12.1 | P1 | US02 | — | Livré au format PDF avant l'échéance « Revue sprint 1, 20 nov. » | à réaliser |
| L2 | Rapport de qualité et jeux de données nettoyés — échéance : Revue sprint 1, 20 nov. — format : CSV, rapport HTML ou PDF | §12.1 | P1 | US08 | — | Livré au format CSV, rapport HTML ou PDF avant l'échéance « Revue sprint 1, 20 nov. » | partiellement conforme |
| L3 | Notebook d'exploration et de modélisation reproductible — échéance : Revue sprint 2, 27 nov. (version provisoire) — format : Notebook exécutable | §12.1 | P1 | US10-US19 | — | Livré au format Notebook exécutable avant l'échéance « Revue sprint 2, 27 nov. (version provisoire) » | conforme |
| L4 | Rapport scientifique : comparaison des modèles, validation, incertitude, ablation, limites — échéance : Dépôt final, 3 déc. — format : PDF de 10 pages au plus | §12.1 | P1 | US30 | — | Livré au format PDF de 10 pages au plus avant l'échéance « Dépôt final, 3 déc. » | à réaliser |
| L5 | Corpus RAG inventorié (30 documents) et 20 questions de référence — échéance : Revue sprint 1, 20 nov. — format : CSV, JSON | §12.1 | P1 | US20 | — | Livré au format CSV, JSON avant l'échéance « Revue sprint 1, 20 nov. » | à réaliser |
| L6 | Fiche LLM et rapport d'évaluation de l'assistant — échéance : Dépôt final, 3 déc. — format : PDF | §12.1 | P1 | US27 | — | Livré au format PDF avant l'échéance « Dépôt final, 3 déc. » | à réaliser |
| L7 | Application complète : API, tableau de bord, assistant — échéance : Dépôt final, 3 déc. — format : Dépôt Git, Docker Compose | §12.1 | P1 | US29 | — | Livré au format Dépôt Git, Docker Compose avant l'échéance « Dépôt final, 3 déc. » | à réaliser |
| L8 | README, documentation technique et documentation OpenAPI — échéance : Dépôt final, 3 déc. — format : Markdown, Swagger | §12.1 | P1 | US29 | — | Livré au format Markdown, Swagger avant l'échéance « Dépôt final, 3 déc. » | à réaliser |
| L9 | Démonstration de 15 minutes et 10 minutes de questions — échéance : Soutenance, 4 déc. — format : Présentation | §12.1 | P1 | US31 | — | Livré au format Présentation avant l'échéance « Soutenance, 4 déc. » | à réaliser |
| L10 | Dossier Scrum : accès Jira, burndown et rapport de chacun des 3 sprints, 3 rétrospectives — échéance : À chaque revue, complet au dépôt du 3 déc. — format : Jira, PDF | §12.1 | P1 | US01 (transverse) | — | Livré au format Jira, PDF avant l'échéance « À chaque revue, complet au dépôt du 3 déc. » | à réaliser |

Remarques d'audit :

- **L2** : 25/10 : CSV propres + rapport HTML ; reste la comparaison des méthodes NDVI (US07)
- **L3** : Livré à la revue 2 en version provisoire, mais le jury rejoue le notebook final (REC-02). 07/11 (consigne 34, décision de Saliou) : preuve complète selon l'audit : notebooks/agroprevision_L3.ipynb ; docs/livrables/agroprevision_L3.html ; tests/test_notebook_L3.py (docs/resultats/audit_a_realiser_P1.md)

### Section 12 Tests et recette (13)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| TST-01 | Tests de données : chaque règle de nettoyage a un test unitaire ; contrôle de schéma automatisé (Pandera ou Great Expectations) | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | conforme |
| TST-02 | Tests de modèle : la prévision ne doit jamais être négative | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | conforme |
| TST-03 | Tests de modèle : le modèle final doit battre la référence naïve | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | à réaliser |
| TST-04 | Tests de modèle : aucune parcelle de test ne figure dans l'apprentissage | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | partiellement conforme |
| TST-05 | Tests d'API : chaque point d'accès, chaque rôle, cas autorisés et refusés | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | conforme |
| TST-06 | Tests de l'assistant : les 20 questions rejouées automatiquement à chaque modification de prompt (non-régression) | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | à réaliser |
| TST-07 | Tests de sécurité : accès sans jeton, injection de prompt via un document piégé | §12.2 | P1 | US08, US12, US21, US27, US28 | — | Tests automatisés verts dans pytest | conforme |
| REC-01 | L'enseignant installe le projet sur une machine de l'école à partir du seul README | §12.3 | P1 | US29, US31 | — | Préparé et répété avant la soutenance | à réaliser |
| REC-02 | Le notebook L3 rejoué donne les chiffres du rapport L4 | §12.3 | P1 | US29, US31 | — | Préparé et répété avant la soutenance | à réaliser |
| REC-03 | Vérification des exigences P1 sur un cahier de recette d'environ 20 cas | §12.3 | P1 | US29, US31 | — | Préparé et répété avant la soutenance | à réaliser |
| REC-04 | 5 questions inédites soumises à l'assistant | §12.3 | P1 | US29, US31 | — | Préparé et répété avant la soutenance | à réaliser |
| REC-05 | L'étudiant explique à la demande toute partie du code ou des prompts | §12.3 | P1 | US29, US31 | — | Préparé et répété avant la soutenance | à réaliser |
| REC-06 | Une P1 absente ou non fonctionnelle pénalise ; aucune correction après le dépôt du 3 décembre | §12.3 | P1 | US29, US31 | — | Préparé et répété avant la soutenance | à réaliser |

Remarques d'audit :

- **TST-01** : 25/10 : un test unitaire par règle (R01 à R13, N01 à N03) + schémas Pandera exécutés et testés en échec volontaire
- **TST-02** : 29/10 (consigne 14, lot A) : tests verts de non-négativité pour chaque modèle et chaque sortie : borner_et_ordonner (test_lightgbm.py, valeurs négatives ramenées à 0), Ridge et LightGBM (test_lightgbm.py, « US13 donnait 3 valeurs négatives »), GRU (test_gru.py), intervalle calibré (test_calibration.py), chaîne et API (test_prevision.py, test_api.py : q10 ≥ 0)
- **TST-03** : 27/10 : gain sur la référence calculé (src/agroprevision/models/comparaison.py::gain_relatif_bootstrap) ; le test « le modèle final bat la référence » reste à écrire, après le choix du modèle final
- **TST-04** : 30/10 (D-64, décision de Saliou) : prouvé sur S et ST seulement (tests/test_partitions.py::test_spatial_sans_fuite_de_parcelle_ni_de_departement : aucune parcelle ni aucun département commun). Partiel : sous T, les 377 parcelles de 2025 ont toutes des campagnes en apprentissage (D-03) ; la règle littérale du §12.2 n'est pas tenue ; limite écrite dans L4. 06/11 (consigne 32, décision de Saliou) : NON cochée : règle littérale non tenue sous T (D-03)
- **TST-05** : 28/10 (consigne 13) : chaque point d'accès × chaque rôle, cas autorisés et refusés, dans et hors périmètre (tests/test_api.py::test_roles_x_endpoints), plus 401, 422, 404, 503 ; 23 tests verts
- **TST-06** : Rejeu lent en local (D-02)
- **TST-07** : 30/10 (consigne 15) : tests verts : accès sans jeton, jeton expiré, falsifié ou non signé (test_api.py) ; injection par document piégé et par question piégée (test_agent.py) ; identifiants d'un document masqués (test_chaine.py). Ces tests vérifient les barrières du code ; la résistance d'un vrai LLM relève de GF-03
- **REC-03** : Le cahier de recette d'environ 20 cas est à préparer par l'étudiant

### Section 13 Rendu et évaluation (2)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| RDU-01 | Dépôt seul des livrables L1 à L8 et L10 + matrice de conformité (annexe B) renseignée ; le rapport précise la priorisation des exigences | §13.2, annexe B | P1 | US30 | Tous | Matrice C/CP/NC renseignée avec référence pour chaque ligne | en cours |
| RDU-02 | Règles de notation : < 70 % des P1 couvertes = pas de moyenne ; retard -2 pts/jour ; copie = 0 | §13.3 | n/a (règle) | — | — | Taux de couverture P1 suivi dans la matrice | à réaliser |

Remarques d'audit :

- **RDU-01** : Matrice initiale créée par cet audit

### Décisions du 24/10/2026 (critères et tests) (5)

| ID | Exigence (texte fidèle ou reformulation) | Réf. | Prio. | Story | Dépendances | Critère d'acceptation mesurable | Statut |
|---|---|---|---|---|---|---|---|
| DEC-D25 | Aucune publication distante (push, release, partage) tant que visibilité et accès du dépôt ne sont pas vérifiés | Décision étudiant 24/10/2026 — D-25 | P1 | — | — | 0 commit poussé après le 24/10 tant que docs/PUBLICATION_AUTORISEE n'existe pas ; aucune affirmation sur la visibilité sans preuve fournie par l'étudiant | en cours |
| DEC-D01 | Modèle principal à d7 : seulement les informations disponibles à la date de prévision ; analyse saison complète séparée et étiquetée | Décision étudiant 24/10/2026 — D-01 | P1 | US10, US11 | EF-10 | Liste blanche versionnée ; 0 variable de saison dans le jeu d1-7 ; 100 % des résultats rétrospectifs étiquetés | conforme |
| DEC-D02 | LLM local quantifié ; modèles plus légers testés ; latences TTFT et totale, à froid et à chaud ; qualité mesurée ; pas d'API payante | Décision étudiant 24/10/2026 — D-02 | P1 | US27 | COR-03 | Pour chaque candidat : 4 médianes de latence + fidélité, hallucinations, refus, appels d'outils ; règle de choix appliquée ; non-conformité déclarée si aucun candidat n'atteint les seuils | à réaliser |
| DEC-D03 | Protocoles T, D, S, R, ST préenregistrés avant toute mesure de performance ; populations, années, parcelles et départements documentés | Décision étudiant 24/10/2026 — D-03 | P1 | US12 | Données propres | Manifeste présent ; tests de partition verts ; empreinte identique au moment de l'évaluation finale | conforme |
| DEC-D18 | Python 3.12 de référence dans Docker ; hôte Windows non modifié ; versions installées figées ; tests d'import et de démarrage | Décision étudiant 24/10/2026 — D-18 | P1 | US01 | — | Construction de l'image sans erreur ; import de chaque dépendance ; pytest vert dans le conteneur ; aucune installation sur l'hôte | conforme |

Remarques d'audit :

- **DEC-D25** : Hook installé et testé le 24/10 (refus, code 1) ; origin/main = 58a0d23 inchangé. Reste : preuve de visibilité fournie par l'étudiant
- **DEC-D01** : 29/10 (consigne 14, lot A) : liste blanche versionnée (config/variables_par_date.yaml) ; 0 variable de saison à d7 (test_fuite.py::test_aucune_variable_de_saison_a_d7, test_invariance_au_futur) ; jeu rétrospectif étiqueté (suffixe _retro, test_retrospectif_est_etiquete). Partiel : docs/resultats/US16_val05_d7_contre_complet.csv n'est pas étiqueté « RÉTROSPECTIF » dans le fichier lui-même (seulement dans US16_comparaison.md) ; tableaux L4 à écrire. 06/11 (consigne 32, petite action) : colonne etiquette « RÉTROSPECTIF » dans docs/resultats/US16_val05_d7_contre_complet.csv, ajoutée par scripts/etiqueter_retrospectif.py sans ré-entraîner ; tests/test_etiquette_retrospectif.py
- **DEC-D02** : 27/10 : décision du 24/10 REMPLACÉE par la décision de Saliou du 27/10 (D-02, mise à jour) : API Gemini en principal, petit modèle local (≈ 3 B) facultatif et désactivé par défaut ; confirmation écrite de l'enseignant en attente. Aucune mesure encore
- **DEC-D03** : Fait le 24/10 : manifeste généré avant tout entraînement (SHA-256 a01ff80a…2058), 12 tests verts. 07/11 (consigne 34, décision de Saliou) : T évaluée une fois le 06/11/2026 : empreinte a01ff80a…2058 identique avant et après T (docs/resultats/T_resultats.md ; docs/resultats/matrice_T_propositions.md)
- **DEC-D18** : Fait le 24-25/10 : image python:3.12.10-slim construite ; 28 modules importés ; LightGBM quantile + GRU 2 couches sur CPU ; PostgreSQL 15.8 + PostGIS 3.4.3 joignables ; 40 tests verts (couverture 90 %) ; requirements.lock (pip freeze) ; Python de l'hôte inchangé. Reconstruction --no-cache depuis requirements.lock réussie le 25/10 : pip freeze identique au fichier figé, imports OK, 40 tests verts (après 2 échecs non liés aux versions : délai réseau PyPI, manque de mémoire)
