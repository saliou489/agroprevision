# Sprint 1 (26/10 → 30/10/2026) — revue et rétrospective : BROUILLON

> Brouillon écrit le 29/10/2026 (consigne 14) à partir des **faits du dépôt** : historique Git, rapports de consigne, matrice de conformité. **À compléter et à valider par Saliou.** Les statuts Jira réels ne sont pas lisibles depuis le dépôt : comparer avec le tableau Jira avant la revue.
> Dates adaptées au calendrier réel (D-63). Les dates du CdC (16/11 → 04/12) ne s'appliquent pas ; la confirmation écrite de l'enseignant pour SCR-01 est en attente.

## 1. Engagement du sprint 1 (backlog importé)

Source : `backlog_jira_agroprevision.csv` (colonne « Sprint » = « AGRO Sprint 1 »). **25 points engagés.**

| Story | Clé | Points | État dans le dépôt au 29/10 | Preuve |
|---|---|---|---|---|
| US01 Jira, Git, environnement | AGRO-14 | 2 | livrée : image Docker Python 3.12, Compose, Git, Jira importé (clés relevées le 27/10) | `docker/`, `docker-compose.yml`, `docs/jira_correspondance.md` |
| US02 note de cadrage L1 | AGRO-15 | 3 | **reportée** : aucun document L1 | — |
| US03 profiler les fichiers bruts | AGRO-16 | 2 | livrée | `docs/audit_donnees.md`, schémas Pandera |
| US04 unités et hors domaine | AGRO-17 | 3 | livrée, **fusionnée dans `main`** (PR #1, branche AGRO-12) | `src/agroprevision/cleaning.py`, `data/clean/rapport_qualite.md` |
| US05 libellés et formats | AGRO-18 | 2 | livrée | règles R02 à R05 du rapport de qualité |
| US06 imputations | AGRO-19 | 2 | livrée | rapport de qualité |
| US07 NDVI masqués par les nuages | AGRO-20 | 3 | **partielle** : séries comblées et lissées ; comparaison de deux méthodes absente (EF-04) | `cleaning.py` N01 à N03 |
| US08 contrôles et rapport de qualité L2 | AGRO-21 | 3 | **partielle** : CSV propres et rapport HTML ; manque la partie « comparaison des méthodes NDVI » (L2) | `data/clean/rapport_qualite.html` |
| US09 PostgreSQL | AGRO-22 | 2 | **non commencée** : base démarrée, ni schéma ni chargement (STK-03) | — |
| US20 corpus RAG et questions L5 | AGRO-23 | 3 | **en cours** : 7 documents sur ≈ 30, aucune question | `docs/rag/` |

**Bilan en points (faits du dépôt, sans jugement Jira)** :
- livrés : US01, US03, US04, US05, US06, soit **11 points** ;
- partiels : US07 et US08, soit 6 points ;
- non faits ou en cours : US02, US09, US20, soit 8 points.

**Définition de « terminé »** : seul le travail de la PR #1 (AGRO-12, US04) est fusionné dans `main`. Les autres branches sont poussées, mais leurs PR ne sont pas ouvertes. **Au sens strict de la DoD (SCR-10, « code fusionné dans main »), aucune autre story n'est « Terminé ».**

## 2. Travail livré hors engagement (stories des sprints 2 et 3, prises en avance)

| Story | Clé | Points | Date | État | Branche |
|---|---|---|---|---|---|
| US10, US11, US12 (variables d7, jeux, protocoles préenregistrés) | AGRO-24, 25, 26 | 3 + 2 + 3 | 25/10 | livrées | AGRO-12 et suivantes |
| US13 référence naïve et Ridge | AGRO-27 | 2 | 26/10 | livrée | US13-reference-naive-ridge |
| US14 LightGBM quantiles | AGRO-28 | 3 | 27/10 | livrée | US14-lightgbm-quantiles |
| US15 GRU compact | AGRO-29 | 5 | 27/10 | livrée | AGRO-29-US15-gru |
| US16 comparaison | AGRO-30 | 2 | 27/10 | livrée | AGRO-30-US16-comparaison |
| US17 calibration conforme | AGRO-31 | 3 | 27/10 | livrée (couverture 2025 en attente de T) | AGRO-31-US17-calibration |
| US18 SHAP | AGRO-32 | 2 | 27-28/10 | code livré (rapport 11) ; « en cours » dans Jira d'après la consigne 14 ; EF-14 partiel | AGRO-32-US18-shap |
| US19 ablation | AGRO-34 | 2 | 27-28/10 | livrée | AGRO-32-US18-shap |
| US21 API FastAPI | AGRO-35 | 3 | 28-29/10 | en revue (ENF-01 partiel) | AGRO-35-US21-api |

**Écart entre l'estimé et le réel** : 25 points engagés. Environ 11 points du sprint 1 sont livrés, contre **≈ 30 points** pris dans les sprints 2 et 3. Le travail a suivi le **flux des modèles** (chemin critique de la note scientifique) plutôt que l'engagement du sprint 1. L1 (US02), PostgreSQL (US09) et le corpus (US20) ont pris du retard.

## 3. Activité réelle (historique Git, toutes branches)

| Jour | Commits | Stories touchées (préfixe des messages) |
|---|---|---|
| 25/10 (avant le sprint) | 30 | US01, US02, US05, US06, US10, US11, US12, US14 |
| 26/10 | 8 | US01, US13 |
| 27/10 | 42 | US01, US13 à US20, US30 |
| 28/10 | 25 | US18, US19, US20, US21, US30 |
| 29/10 | voir `git log` | US21, US30, US23 |

## 4. Revue (démonstration proposée, 15 min)

1. Nettoyage et rapport de qualité (US03 à US08).
2. Protocoles préenregistrés et manifeste inchangé (US12).
3. Comparaison des modèles sur S, D, ST et R (US16) ; GRU retenu par la règle (D-48, D-53).
4. API : connexion, prévision d'une parcelle avec intervalle et 3 facteurs, refus hors périmètre (US21).

**À compléter par Saliou** : retours de l'enseignant (le *Product Owner*) ; stories acceptées ou refusées.

## 5. Rétrospective (format court, 5 lignes) — **À COMPLÉTER PAR SALIOU**

Faits observés, à commenter par Saliou (aucune opinion n'est écrite à sa place) :
- Le travail s'est organisé en consignes écrites (13 rapports du 25/10 au 28/10) avec un contrôle automatique avant chaque commit. Un commit a été fait une fois malgré un contrôle rouge (d1ff230, corrigé par ad99a6a) ; la règle de chaînage a été durcie ensuite.
- Les stories du sprint 1 hors modèles (L1, PostgreSQL, corpus) ont été repoussées.
- Aucune PR n'a été ouverte depuis la PR #1 : la DoD « fusionné dans main » n'est donc pas tenue.

| Ce qui a bien marché | Ce qui a moins bien marché | Ce qu'on change au sprint 2 |
|---|---|---|
| *(à compléter par Saliou)* | *(à compléter par Saliou)* | *(à compléter par Saliou)* |

## 6. À faire dans Jira (gestes de Saliou)

- Mettre à jour les statuts (voir la liste du rapport 14), clôturer le sprint 1 le 30/10, capturer le *burndown* et le rapport de sprint (SCR-08).
- Déplacer US02, US09 et US20 vers le sprint 2 ; y rattacher les stories déjà livrées en avance.
- Ouvrir le sprint 2 avec son objectif.
