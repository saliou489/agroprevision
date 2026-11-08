# Plan de développement — AgroPrévision

> **Dates réelles : voir [plan_calendrier_09-11.md](plan_calendrier_09-11.md)** (gel du code le 06/11/2026, rendu et présentation le 09/11/2026). Les dates de sprint ci-dessous sont celles du CdC.

> Version initiale du 24 octobre 2026, issue de l'audit.
> Ce plan applique les décisions de `decisions_et_ambiguities.md`. Mise à jour du 24/10/2026 : D-01, D-02, D-03, D-18 et D-25 ont été **décidées par l'étudiant** (§0 de ce document). Seuls D-43 et les questions au PO restent ouverts.
> **Aucune publication distante** tant que D-25 n'est pas levée (hook `pre-push` local actif).
> Principe directeur : toutes les P1 d'abord, sprint par sprint ; les bonus seulement quand les P1 du sprint sont terminées (§11.2).

## 0. Décisions du 24/10/2026 et preuves attendues par étape

| Étape | Contenu | Décision | Preuve attendue (fichier, test ou commande) |
|---|---|---|---|
| A | Documents d'audit mis à jour | toutes | `docs/decisions_et_ambiguities.md` §0 ; `docs/matrice_conformite.csv` (famille DEC) ; générateur `docs/sources/exigences.py` |
| B | Blocage des publications distantes | D-25 | `.git/hooks/pre-push` (copie `scripts/hooks/pre-push`) ; `tests/test_garde_publication.py` ; `origin/main` inchangé (`58a0d23`) |
| C | Protocoles préenregistrés | D-03 | `docs/protocoles/partitions.csv` (SHA-256 consigné) ; `docs/protocoles/preenregistrement.md` ; `tests/test_partitions.py` (12 tests) |
| D | Environnement Python 3.12 de référence | D-18 | `docker/dev.Dockerfile`, `docker-compose.yml`, `requirements.lock` ; sortie de `scripts/verifier_imports.py --db` ; `pytest` dans le conteneur |
| E | Nettoyage complété (sprint 1) | D-20, D-21, D-24 | Nouveaux tests par règle ; rapport HTML L2 ; décompte des anomalies = `audit_donnees.md` §5 |
| F | Liste blanche des variables par date | D-01 | `config/variables_par_date.yaml` ; `tests/test_fuite.py` ; tableaux rétrospectifs étiquetés |
| G | Banc de mesure du LLM | D-02 | `scripts/bench_llm.py` ; `evaluation/latences.csv` ; `evaluation/qualite_par_modele.csv` |

## 1. Architecture cible minimale

Chaque composant correspond à une technologie imposée ou explicitement autorisée par le §10.2.

```
                ┌───────────────────────── docker compose ──────────────────────────┐
                │                                                                    │
  Navigateur ──►│  dashboard (Streamlit)  ── HTTP + JWT ──►  api (FastAPI)            │
                │   · liste parcelles (EF-21)                · /auth/token (JWT)     │
                │   · détail + NDVI (EF-22)                  · /parcelles?cooperative│
                │   · performances (EF-23)                   · /previsions/{id}?date │
                │   · assistant (EF-34)                      · /assistant/question   │
                │                                             │   │      │           │
                │                                  modèles ◄──┘   │      │           │
                │   mlflow (suivi + registre) ◄── seule l'API lit │      │           │
                │        │ (ARC-01)                               │      │           │
                │        ▼                                        ▼      ▼           │
                │   postgres 15 + PostGIS                agent (boucle écrite à la   │
                │    · parcelles, campagnes,             main, dans l'API)           │
                │      series_ndvi (US09)                 outils JSON :              │
                │    · previsions (+ versions, ENF-09)    · prevoir_rendement ──► API │
                │    · journal_assistant (§8.5)           · rechercher_documents ─┐  │
                │    · utilisateurs, affectations         │                       │  │
                │    · base MLflow                        ▼                       ▼  │
                │                                  ollama (LLM local)    chroma (index│
                │                                  [D-02 : à mesurer]    vectoriel,   │
                │                                                        embarqué)   │
                │   init (tâche ponctuelle) : nettoyage → chargement → entraînement   │
                │   du modèle de production → enregistrement MLflow → indexation     │
                │   du corpus (D-30)                                                 │
                └────────────────────────────────────────────────────────────────────┘
  Hors conteneurs : notebook L3 (exploration et comparaison des modèles), qui utilise les mêmes modules src/.
```

Choix et justifications, à reprendre dans la note de cadrage L1 :

| Composant | Choix | Exigences couvertes | Justification |
|---|---|---|---|
| Langage | Python 3.12 dans Docker (D-18 décidée) | STK-01 | ≥ 3.11 ; meilleure disponibilité des roues binaires que 3.14 |
| Données | pandas + Pandera + GeoPandas | STK-02, EF-01, TST-01 | Imposés ; code existant en pandas ; GeoPandas pour le contrôle et l'export des coordonnées (D-17) |
| Base | PostgreSQL 15 + PostGIS (`postgis/postgis:15-3.4`) | STK-03, US09, ENF-09 | Imposé et recommandé ; aussi base de MLflow |
| Modèles | scikit-learn (Ridge), LightGBM (quantiles), PyTorch CPU (GRU 1–2 couches), MAPIE (CQR), SHAP | STK-04, EF-11, EF-13, EF-14 | Imposés ; LightGBM choisi plutôt que XGBoost pour sa régression quantile native et sa rapidité sur CPU |
| Suivi | MLflow (serveur + registre) | STK-05, ENF-10, REP-03 | Imposé |
| RAG | Chroma (embarqué) + `intfloat/multilingual-e5-small` (sentence-transformers, CPU) | RAG-01..03, STK-07 | Respecte §8.1 et US23 (D-16) ; modèle d'embedding multilingue léger |
| Agent | Boucle écrite à la main avec le *function calling* d'Ollama | AGT-01..04, LLM-00 | Explicitement permise par le §8.2 ; chaque étape reste lisible et explicable en soutenance (D-42) |
| LLM | API (Gemini) en principal ; petit modèle local (≈ 3 B, quantifié, via Ollama) facultatif et désactivé par défaut (D-02, décision de Saliou du 27/10 ; confirmation écrite de l'enseignant en attente) | LLM-01, ENF-02, ENF-04, ENF-08 | ENF-02 visée par l'API (définition stricte, D-28) ; ENF-04 et le repli assurés par le modèle local ; quotas, prix et conditions de Gemini à vérifier avant l'intégration |
| API | FastAPI + Pydantic + OpenAPI, JWT (PyJWT) et rôles | STK-10, EF-20, ENF-06 | Imposé |
| Interface | Streamlit (pages : liste, détail, performances, assistant) | EF-21..23, EF-34, ENF-14 | Imposé ou autorisé ; une seule interface pour le tableau de bord et l'assistant |
| Tests | pytest + pytest-cov ; ruff ; mypy | ENF-12, STK-12 | Imposé ; couverture ≥ 50 % hors notebooks |
| Déploiement | Docker Compose ; tâche `init` | ENF-13, STK-13 | Imposé ; machine vierge (D-30) |

## 2. Arborescence cible

La structure existante est conservée et complétée. Aucun fichier existant n'est supprimé.

```
agroprevision/
├── pyproject.toml              # paquet installable, configuration ruff/mypy/pytest
├── requirements.lock           # versions figées (==) — REP-02
├── docker-compose.yml          # postgres, mlflow, api, dashboard, ollama, init
├── .env.example                # sans aucun secret — ENF-07
├── config/
│   ├── referentiels.yaml       # cultures, régions, département→région, variété→culture
│   └── comptes_demo.yaml       # COMPTES FICTIFS de démonstration (D-14)
├── data/raw/ , data/clean/     # existants (visibilité du dépôt : D-25)
├── src/agroprevision/
│   ├── cleaning.py, schemas.py # existants, complétés (US04-US08)
│   ├── quality_report.py       # rapport HTML L2 (US08)
│   ├── db/                     # schéma SQL + chargement (US09)
│   ├── features.py             # variables NDVI d1-7 / complètes (US10, US11)
│   ├── dataset.py              # jeux de modélisation sans fuite (US11)
│   ├── partitions.py           # protocoles T, D, S, R, ST préenregistrés (US12) — FAIT
│   ├── metrics.py              # RMSE, MAE, R², erreur relative, pinball, couverture, production (US13-US17)
│   ├── models/                 # baseline, linear, gbm, sequence (US13-US15)
│   ├── uncertainty.py          # calibration conforme (US17)
│   ├── explain.py              # SHAP, 3 facteurs (US18)
│   ├── api/                    # FastAPI, auth, rôles, endpoints (US21)
│   ├── rag/                    # ingestion, découpage, index, recherche (US23, US24)
│   ├── agent/                  # outils JSON, boucle, garde-fous (US25, US28)
│   └── evaluation/             # rejeu du jeu de référence, notation (US27)
├── prompts/                    # prompts versionnés (GF-04)
├── corpus/                     # inventaire.csv + documents (US20) ; corpus_test/ (document piégé)
├── evaluation/                 # questions_reference.json, questions_parcelle.json, annotations
├── dashboard/                  # application Streamlit (US22, US26)
├── notebooks/                  # L3 (reproductible)
├── scripts/                    # run_cleaning.py (existant), profiler, charger_db, entrainer, indexer
├── tests/                      # existant + nouveaux tests
└── docs/                       # audit, matrice, décisions, plan, livrables L1-L10
```

## 3. Dépendances entre modules

```
EF-01/02/03/04/05 (nettoyage) ─► US09 (base) ─► US21 (API) ─► US22 (tableau de bord)
        │                                          ▲   │
        ▼                                          │   └──► US25 (agent : prevoir_rendement)
US10 (variables NDVI) ─► US11 (jeux d1-7/complet) ─► US12 (protocoles) ─► US13/14/15 (modèles)
                  [D-01 : liste blanche d7]    [D-03 : manifeste figé]         │
                                                                              ▼
                                         US16 (comparaison) ◄── US17 (conforme) ◄── US14
                                                │                US18 (SHAP) ◄── US14
                                                ▼
                                         US19 (ablation) ─► US30 (rapport L4) ◄── L3 notebook
US20 (corpus + questions) ─► US23 (index) ─► US24 (RAG) ─► US25 (agent) ─► US26 (interface)
                                                                      └─► US27 (évaluation, L6) ◄── US28 (garde-fous)
US01 (env.) ─► tout ; US29 (compose + README) ◄── tout
```

Chemin critique : nettoyage → variables → protocoles → LightGBM + calibration + SHAP → API → agent → évaluation. Le LSTM/GRU (US15, 5 points) est **hors** du chemin critique de l'application. Il ne doit pas retarder l'API (D-29).

## 4. Étapes

### Étape 0 — Avant le sprint 1 (maintenant)

- [x] Audit des exigences, des données et des décisions (ce dossier `docs/`).
- [x] Vos décisions sur D-01, D-02, D-03, D-18 et D-25 (24/10), intégrées dans les documents et la matrice.
- [x] D-25 : hook `pre-push` local de blocage + test ; visibilité **à vérifier par vous**.
- [x] D-03 : manifeste des partitions préenregistré (`docs/protocoles/`) + 12 tests.
- [ ] D-18 : image Python 3.12, fichier figé, tests d'import et de démarrage (en cours).
- [ ] D-02 (mise à jour du 27/10) : intégration de Gemini, mesure du temps de réponse (médiane, premier jeton, total) ; mesure mémoire et latence du petit modèle local (ENF-04).
- [ ] Création du projet Jira et import du backlog (votre action : SCR-03 à SCR-05), puis relevé de la table US → clé Jira (D-26).

### Sprint 1 — 16 au 20 novembre (25 points)

| Story | Livrable / sortie | Tests et vérification |
|---|---|---|
| US01 | `pyproject.toml`, versions figées, `.env.example`, compose minimal (PostgreSQL), arborescence, section README « Usage de l'IA (Claude Code) » | `docker compose up postgres` en bonne santé ; scan de secrets |
| US02 | L1 (2 pages) : besoin, pile justifiée (tableau §1), plan de validation (D-03), questions au client | Relecture ; validation par le PO en revue |
| US03 | `scripts/profiler_bruts.py` : reproduit `audit_donnees.md` §2 à §5 | Test : comptes = inventaire §5 |
| US04/US05 | Règles complétées : région = f(département) (D-20) ; référentiels YAML | 1 test par règle ; test d'intégration (comptes réels) |
| US06 | date_semis reconstruite (D-24) ; contrôle de conflit R11 ; stratégie d'imputation documentée | Tests dédiés |
| US07 | Règle NDVI implausible (D-21) ; comparaison linéaire / PCHIP / Savitzky-Golay sur trous simulés ; choix justifié | Tests ; tableau de comparaison dans L2 |
| US08 | Schémas Pandera testés ; `rapport_qualite.html` (L2) en une commande | Tests des schémas ; test du rapport |
| US09 | Schéma SQL (parcelles, campagnes, series_ndvi + tables techniques) ; `scripts/charger_db.py` rejouable (idempotent) | Volumes chargés = 500 / 1 500 / 18 000 ; double chargement sans doublon |
| US20 | `corpus/inventaire.csv` (≥ 30 documents réels, URL vérifiées), `evaluation/questions_reference.json` (20, dont 5 hors corpus) (D-32, D-33) | Test de complétude ; contrôle des URL |

### Sprint 2 — 23 au 27 novembre (27 points)

| Story | Livrable / sortie | Tests et vérification |
|---|---|---|
| US10 | `features.py` : pic, date du pic, AUC, pente (+ NDVI d7, pente d5–d7 : D-41), versions d1–7 et complète | Valeurs connues sur séries synthétiques ; causalité d1–7 |
| US11 | `dataset.py` : jeux d1–7 et complet ; liste blanche des variables par date **[D-01]** | Test de fuite : perturber d8–12 et les agrégats de saison ne change pas le jeu d1–7 |
| US12 | `partitions.py` : T, D, S, R, ST (fait le 24/10, préenregistré) ; utilisation dans l'entraînement | Tests : 2025 absent de tout ajustement ; 0 parcelle ou département partagé en S/ST ; 2023 absent de D-apprentissage ; `--verifier` = IDENTIQUE |
| US13 | Référence (repli culture, D-04) et Ridge ; runs MLflow | Référence recalculée à la main ; préprocesseur ajusté sur l'apprentissage seulement |
| US14 | LightGBM q10/q50/q90 ; réglage sur S (2022–2024) | Quantiles ordonnés ; prévisions ≥ 0 (TST-02) |
| US15 | GRU ≤ 2 couches (série + statiques), inférence CPU, MLflow | Nombre de couches ; graine ; inférence CPU |
| US16 | Tableau modèle × protocole × {d1–7, complet} ; écart R vs S expliqué | Tableau généré par script, identique dans MLflow |
| US17 | CQR (MAPIE) calibrée hors 2025 ; couverture globale et par culture ; pinball | Couverture sur données synthétiques ; valeur 2025 **rapportée, non forcée** (D-06) |
| US18 | SHAP : importance globale + 3 facteurs par prévision (libellés lisibles en français) | Additivité SHAP ; tri des facteurs |
| US23 | Extraction PDF, découpage avec métadonnées, index Chroma reconstruit par un script | Métadonnées sur 100 % des passages ; index reconstruit à l'identique |

### Sprint 3 — 30 novembre au 3 décembre (26 points)

| Story | Livrable / sortie | Tests et vérification |
|---|---|---|
| US19 | Ablation : NDVI seul / climat et pratiques / tout (protocoles T et S) | Gains chiffrés |
| US21 | API : JWT, rôles (D-14), `/previsions` (D-19), `/parcelles`, versions enregistrées (ENF-09), modèle chargé depuis le registre | Tests endpoint × rôle (autorisé / refusé / sans jeton) ; p95 < 300 ms (ENF-01) |
| US22 | Tableau de bord : liste filtrable, détail NDVI vs moyenne de la culture, page de performances | Tests des fonctions de données ; recette manuelle |
| US24 | Chaîne RAG : filtre culture, citations, refus ; prompt système versionné | Non-régression sur le jeu de référence |
| US25 | Agent : 2 outils JSON, boucle bornée ; aucun chiffre sans outil (LLM-00) | 5 questions de parcelle (≥ 4/5) ; test d'extraction des nombres |
| US26 | Page assistant (réponse, sources, outils appelés) | Recette manuelle |
| US27 | Rejeu des 20 questions + 5 de parcelle ; avec et sans RAG ; fiche LLM (L6) | Annotations manuelles versionnées ; latence médiane (ENF-02) |
| US28 | Garde-fous : dose phytosanitaire → technicien ; anonymisation ; document piégé | Tests automatiques de garde-fous |
| US29 | Compose complet + `init` (D-30) ; README d'installation sur machine vierge ; OpenAPI | Installation testée sur une autre machine ou une VM propre |
| US30 | L4 (≤ 10 pages) : modèles, validation, incertitude, ablation, limites, biais, coûts, priorisation | Chiffres = notebook L3 rejoué (REC-02) |
| US31 | Support de soutenance (L9), démonstration répétée, cahier de recette d'environ 20 cas P1 | Répétition chronométrée |

### Bonus, seulement après les P1 (24 points)

Ordre proposé, par rapport valeur/coût : US42 (journal consultable, P2 : 1 point ; le journal minimal est déjà en P1, D-13), US47 (dérive PSI/KS, P2), US40 (carte Folium, P2), US41 (wolof, P2), puis US46, US44, US45, US43 et US48 (P3).

## 5. Stratégie de tests (§12.2), transversale

| Catégorie | Contenu | Seuil |
|---|---|---|
| Données | 1 test par règle ; schémas Pandera ; intégration sur les vrais fichiers | 100 % des règles testées |
| Fuite | d1–7 invariant au futur ; 2025 scellé ; 0 parcelle partagée en S/ST | bloquant (CI rouge) |
| Modèle | prévision ≥ 0 ; quantiles ordonnés ; « bat la référence » rapporté | évaluation (D-06) |
| API | endpoint × rôle × {autorisé, refusé, sans jeton} ; latence | 100 % des endpoints |
| Assistant | non-régression du jeu de référence à chaque modification de prompt ; garde-fous ; injection | rapport chiffré |
| Qualité du code | ruff (PEP 8), mypy, couverture | ≥ 50 % hors notebooks |

Commande unique visée : `pytest` pour les tests rapides, et un marqueur `-m lent` pour le rejeu du LLM et les tests d'intégration lourds.

## 6. Livrables et emplacement prévu

| Livrable | Emplacement | Échéance |
|---|---|---|
| L1 note de cadrage (PDF) | `docs/livrables/L1_note_de_cadrage.md` → PDF | 20 nov. |
| L2 rapport de qualité (HTML) + CSV propres | `data/clean/` | 20 nov. |
| L3 notebook reproductible | `notebooks/L3_modelisation.ipynb` | 27 nov. (provisoire), 3 déc. |
| L4 rapport scientifique (PDF ≤ 10 p.) | `docs/livrables/L4_rapport_scientifique.md` → PDF | 3 déc. |
| L5 corpus + 20 questions (CSV, JSON) | `corpus/`, `evaluation/` | 20 nov. |
| L6 fiche LLM et évaluation (PDF) | `docs/livrables/L6_fiche_llm.md` → PDF | 3 déc. |
| L7 application | dépôt Git + `docker-compose.yml` | 3 déc. |
| L8 README, documentation technique, OpenAPI | `README.md`, `docs/technique.md`, `/docs` | 3 déc. |
| L9 soutenance | `docs/livrables/L9_soutenance` | 4 déc. |
| L10 dossier Scrum (Jira + PDF) | `docs/livrables/L10_dossier_scrum.md` → PDF | à chaque revue, puis 3 déc. |
| Matrice de conformité (annexe B) | `docs/matrice_conformite.csv` (+ synthèse C/CP/NC par section) | 3 déc. |

## 7. Dépendances logicielles à installer (avec votre accord)

Ajout progressif, story par story, avec épinglage dans le fichier figé : `geopandas`, `sqlalchemy`, `psycopg[binary]`, `scikit-learn`, `lightgbm`, `torch` (CPU), `mapie`, `shap`, `mlflow`, `fastapi`, `uvicorn`, `pyjwt`, `bcrypt`, `httpx`, `streamlit`, `plotly`, `chromadb`, `sentence-transformers`, `pymupdf`, `pyyaml`, `jupyter`, `nbconvert`, `ruff`, `mypy`. Images Docker : `postgis/postgis:15-3.4`, `ghcr.io/mlflow/mlflow`, `ollama/ollama` et `python:3.12-slim`, toutes avec une version épinglée. Modèles téléchargés : `intfloat/multilingual-e5-small` et le LLM retenu (D-02).

Aucune de ces installations n'implique de dépense. Une API LLM payante ne serait ajoutée qu'avec votre accord explicite.

## 8. Risques principaux et parades

| Risque | Parade |
|---|---|
| Latence du LLM local sur CPU (mesurée : 52 à 135 s) | Contexte court, *streaming*, modèle 3 B possible, mesure dans la fiche LLM ; ENF-02 déclarée honnêtement (D-02) |
| Fuite d'information (climat de saison, 2025, parcelles) | D-01 et D-03 ; tests de fuite bloquants |
| Couverture hors 76–84 % ou modèle sous la référence | Rapporté tel quel ; analyse dans L4 ; aucun réglage sur 2025 |
| Corpus incomplet ou URL invérifiables | Collecte au sprint 1 ; validation de chaque URL ; document piégé hors comptage |
| Recette sur machine vierge (téléchargement de plusieurs Go : LLM, images) | Instructions README ; tâche `init` ; durée estimée indiquée |
| Calendrier serré (3 semaines, une personne) | Chemin critique sans le LSTM ; bonus seulement après les P1 |
