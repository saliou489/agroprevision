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

{{SYNTHESE}}

Décisions de l'étudiant du 24/10/2026 (D-01, D-02, D-03, D-18, D-25) intégrées : voir la famille « Décisions du 24/10/2026 » et `decisions_et_ambiguities.md` §0.

Points d'attention immédiats, détaillés dans `decisions_et_ambiguities.md` :

- **ENF-02 et ENF-04 sont P1 mais n'ont pas de story dédiée.** Elles seront rattachées à US27 (fiche LLM) et US29 (déploiement).
- Les critères de **US17** (couverture entre 76 et 84 % sur 2025) et de **§12.2** (« le modèle final doit battre la référence ») ainsi que l'objectif du sprint 2 dépendent de **résultats**. Ils seront mesurés et déclarés tels quels, jamais forcés (D-06).
- Le scénario du §4.1 (PAR0042, COOP-KAO-02, arachide, 25 août) est **illustratif**. Dans les données, PAR0042 appartient à COOP-KAF-04 et n'a été cultivée en arachide qu'en 2022 (D-38).

## 4. Inventaire détaillé

Légende des statuts : *à réaliser*, *en cours*, *conforme* (preuve vérifiée), *partiellement conforme*, *non conforme*, *bloqué* (décision ou ressource manquante). La validation par le Product Owner est suivie dans la colonne `validation_po` de la matrice ; elle vaut « non » partout à ce stade.

