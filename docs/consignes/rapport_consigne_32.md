# Rapport d'exécution — consigne 32 (décisions de Saliou, petites actions, audit des lignes « à réaliser »)

> Exécutée le 06/11/2026 sur la branche locale `AGRO-35-US21-matrice-et-petites-actions`, partie de `AGRO-38-US25-controles-reels` (`6841c1a`).
> - **Aucun appel réel à Gemini. T non relancée, 2025 non relue. Aucun push, aucune PR.**
> - Manifeste identique. Clé jamais lue ni affichée.
> - Aucun fichier protégé modifié : `data/`, `docs/protocoles/`, `docs/modeles/`, `artefacts/`, modules de modélisation (`git diff --stat 6841c1a HEAD` sur ces chemins : aucune ligne).
> - Seules les décisions listées par la consigne sont appliquées. Tes 4 questions de la consigne 31 restent ouvertes.

## À lire d'abord

| | Avant | Après |
|---|---|---|
| P1 conformes (`scripts/compter_p1.py`) | **43 / 144** (29,9 %) | **59 / 144** (41,0 %) |
| P1 partielles | 48 | 32 |
| P1 à réaliser | 48 | 48 |

- **7 lignes** viennent de tes décisions (D-93), **9** des petites actions, chacune avec sa preuve nommée.
- **Les 7 exigences qui attendaient T restent inchangées** dans la matrice : [matrice_T_propositions.md](docs/resultats/matrice_T_propositions.md) ne contient que des propositions.
- **Audit des 48 lignes à réaliser** : preuve complète 4, attend Saliou 2, partielle 21, aucune 8, à vérifier dans Jira 13.

**Commit préalable** : tu demandais de commiter les consignes 30 à 33. Les consignes 30 et 31 étaient déjà commitées avec leurs rapports ; seules 32 et 33 ont été commitées (328c079).

## Méthode pour la matrice

`docs/sources/exigences.py` est la source de la matrice : je l'ai vérifié, il la reproduit à l'identique, sauf ta ligne EVA-03, modifiée seulement dans le CSV. J'ai donc reporté EVA-03 dans le générateur **sans changer sa ligne** (0 ligne de diff), puis écrit les décisions dans le générateur. Ancienne matrice sauvegardée avant modification. Diff : 17 lignes pour l'étape A, 9 pour l'étape B, une ligne par exigence. BOM et fins de ligne LF conservés.

## Étape A — tes décisions (commit a12cde4)

| Exigence | Résultat | Preuve ou raison écrite |
|---|---|---|
| ENF-09 | **conforme** | `tests/test_api.py::test_prevision_triee_positive_versionnee` ; non stockées en base |
| GF-04 | **conforme** | prompts dans `rag/chaine.py` et `rag/agent.py`, identifiables par commit |
| ENF-07 | **conforme** | [recherche_secrets_historique.md](docs/resultats/recherche_secrets_historique.md) |
| ENF-01 | **conforme avec réserves** | `US21_api.md`, p95 de 204 à 273 ms ; marge faible, à remesurer |
| SCR-12 | **conforme avec note** | 254 commits sur 13 jours (observation 1) |
| ENF-08, GF-02 | **conformes avec limite** | `champs_envoyes.md`, `test_pseudonymisation_et_journal_sans_identifiant` ; limite écrite |
| EF-23, MOD-04, STK-04, STK-02, TST-04 | non cochées | raison écrite dans la ligne |
| RAG-06, EF-30, EVA-01 | non cochées | « exacte » n'est pas « fidèle aux sources » ; 65 % contre 85 % |
| MET-06 | partielle | estimateur retenu : la moyenne ; manque R, ST, T |
| RAG-01 | partielle | dates absentes des 4 PDF (ci-dessous) |
| EVA-03 | déjà conforme | vérifié |

- **Secrets** : recherche refaite par script sur tout l'historique, sans afficher de valeur. Aucun secret réel. Les occurrences trouvées sont l'accent grave de mes rapports, les exemples de `.env.example`, un faux de test et les mots de passe fictifs de `tests/graines/comptes_test.json`. Limite : recherche par motifs, pas gitleaks.
- **Décompte par jour** (`git log --all`, relevé au 06/11) : 24/10 : 1 ; 25/10 : 30 ; 26/10 : 8 ; 27/10 : 42 ; 28/10 : 25 ; 29/10 : 13 ; 30/10 : 7 ; 31/10 : 14 ; 01/11 : 16 ; 02/11 : 26 ; **03/11 : 0** ; 04/11 : 27 ; 05/11 : 34 ; 06/11 : 11.
- **RAG-01** : S05, S08, S09, S10 relus dans les PDF. Aucune date de publication dans le texte ; les seules années sont celles des références et des dates de consultation. Les métadonnées des PDF (2008, 2019, 2019, 2021) sont des dates de création du fichier, pas de publication, et je ne les ai pas utilisées. « non disponible dans le document » écrit dans le registre. Le statut ne change pas : ta décision ne dit pas « conforme », et S12 garde des fragments illisibles.
- **D-93** écrite dans `docs/decisions_et_ambiguities.md`.

## Étape B — petites actions

| Action | Preuve | Résultat | Commit |
|---|---|---|---|
| ROL-01 à ROL-05 | `tests/test_api.py::test_chaque_role_sur_chaque_point_d_acces` : 5 rôles × 11 cas sur tous les points d'accès, plus jeton exigé et obtention du jeton ; cas administrateur ajouté à l'agent | **conformes** | ead08c4 |
| ARC-01 | [revue_architecture.md](docs/revue_architecture.md) et `tests/test_architecture.py` | **conforme** | ead08c4 |
| AGT-04 | README, section « Agent : boucle écrite à la main » | **conforme** | ad65a3a |
| DEC-D01 | colonne `etiquette` dans `US16_val05_d7_contre_complet.csv`, par `scripts/etiqueter_retrospectif.py`, sans ré-entraîner ; `run_comparaison.py` écrit la même colonne | **conforme** | 8ae5dcc |
| EF-01 | `tests/test_schemas.py` : colonne manquante et type invalide rejetés sur les 2 fichiers | **conforme** | 1299280 |

- Le tri parlait de « 7 points d'accès » : le compte réel est de 8, testés en 11 cas (dans et hors périmètre).
- **Garde-fou T** : DEC-D01 ne touche que `docs/resultats/` et `scripts/`, hors liste protégée. Aucune action n'a dû être abandonnée.
- Report dans la matrice : commit 8bddf80.

## Étape C — propositions pour T

[matrice_T_propositions.md](docs/resultats/matrice_T_propositions.md) (commit d7eefe3). Proposé : EF-13, MOD-01, VAL-01, MET-05, DEC-D03 conformes ; EF-11 conforme avec réserve (Ridge et LightGBM non évalués sur T) ; INC-01 conforme avec limite (Niébé 0,85 et Sorgho 0,75 hors cible). **Aucune de ces lignes n'est modifiée dans la matrice.** Le document liste aussi ce qui n'est pas mesuré sur T : MET-06, biais, H3, départements.

## Étape D — audit (commit d7eefe3)

[audit_a_realiser_P1.md](docs/resultats/audit_a_realiser_P1.md) et `.csv`, par `scripts/audit_a_realiser_p1.py`, qui vérifie que chaque fichier cité existe. Sortie : `48 lignes ; {'preuve complète': 4, 'attend Saliou': 2, 'partielle': 21, 'aucune': 8, 'à vérifier dans Jira': 13}`.
- **Preuve complète** : L3, STK-08, STK-09, ENV-02. La matrice n'est pas modifiée.
- **Attend Saliou** : EF-32 et EVA-04, liés à ta question 2 de la consigne 31 ; je ne la tranche pas.
- **Jira** : les 12 lignes SCR-xx et L10 portent « à vérifier dans Jira par la session vérification », sans jugement.

## Étape E — textes et calendrier

- **API** (commit aa3d447) : message de 2025, note de `/performance` et description OpenAPI reformulés : « la campagne 2025 n'est pas proposée par l'API ; évaluée une seule fois hors API, voir le rapport ». **Refus 422 gardé**, tests ajustés. `dashboard/` non touché (consigne 33).
- **`docs/limites_et_perspectives.md`** (commit aa3d447) : noms propres, parcelles de 2025 déjà vues (D-03), portée de T, Niébé et Sorgho.
- **`CLAUDE.md` et calendrier** (commit 8ac05df) : gel samedi 07/11 au soir, rédaction dimanche, PowerPoint lundi matin, répétition lundi après-midi, rendu mardi 10/11.

## Commits (chacun après un contrôle Docker vert sur son seul contenu)

| Commit | Message |
|---|---|
| 328c079 | AGRO-35 US21: consignes 32 et 33 |
| a12cde4 | AGRO-35 US21: décisions de Saliou du 06/11 appliquées à la matrice |
| ead08c4 | AGRO-35 US21: rôles sur chaque point d'accès et revue d'architecture |
| ad65a3a | AGRO-38 US25: choix de la boucle de l'agent dans le README |
| 8ae5dcc | AGRO-24 US10: étiquette RÉTROSPECTIF dans le fichier VAL-05 |
| 1299280 | AGRO-16 US03: rejet par le schéma brut d'une colonne manquante ou d'un type invalide |
| 8bddf80 | AGRO-35 US21: petites actions reportées dans la matrice |
| d7eefe3 | AGRO-35 US21: audit des exigences P1 à réaliser |
| aa3d447 | AGRO-35 US21: textes de 2025 et limites documentées |
| 8ac05df | AGRO-35 US21: calendrier avec gel samedi soir |
| (suivant) | AGRO-35 US21: consigne 32 et rapport d'exécution |

Incidents : le contrôle a bloqué le premier commit de l'étape A (lignes trop longues, ruff) ; un test ciblé a attrapé, avant tout commit, mon étiquette dont la virgule cassait les colonnes du CSV. Les deux sont corrigés.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
TOTAL                                            2595     20    99%
799 passed in 458.41s (0:07:38)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **SCR-12 : la décision parle de « commits quotidiens », mais aucun commit n'est daté du 03/11.** 13 jours sur 14 entre le 24/10 et le 06/11. J'ai appliqué ta décision et écrit le fait dans la ligne de la matrice. Option recommandée : garder « conforme avec note » et dire « presque quotidiens » dans le dossier Scrum, plutôt que de laisser le jury le découvrir dans `git log`.
2. **Tant que tu n'as pas validé les propositions de T, la matrice contredit `T_resultats.md`.**
   - EF-11, EF-13, MOD-01, VAL-01, MET-05, INC-01, OS3 et OS4 disent encore « T scellé » ou « non mesuré ».
   - `US16_comparaison.csv` marque aussi la ligne GRU × T « scellé ».
   - Je n'y ai pas touché, conformément à la consigne. Option recommandée : valider les 7 propositions avant le gel de samedi.
3. **L'écriture dans le registre rend l'index non reconstructible à l'identique.**
   - La date du registre entre dans les métadonnées de l'index, et donc dans son empreinte (`scripts/indexer_corpus.py`). Une reconstruction changerait `249a3389…22e`, alors que les textes et les vecteurs resteraient les mêmes.
   - L'index servi n'est pas touché : il garde son empreinte, et les résultats mesurés restent valables.
   - Option recommandée : **ne pas reconstruire l'index avant le rendu**. Sinon, le dire.
4. **Quatre « conforme » tiennent au critère chiffré, pas à toute la phrase de l'exigence** ; je le signale dans les lignes :
   - ARC-01 : l'API lit un paquet de fichiers, pas le registre MLflow, et aucune tâche planifiée n'existe ;
   - ROL-05 : aucun point d'accès d'administration (comptes, corpus, paramètres) n'existe ;
   - ROL-03 : l'intitulé dit « Assistant uniquement », mais D-59 lui ouvre ses propres parcelles ;
   - EF-01 : les domaines restent déduits faute de dictionnaire (DON-06).
5. **Ce qui reste avant le gel de samedi soir** :
   - tes réponses : les 7 propositions de T, les 4 questions de la consigne 31 ;
   - la consigne 33 (interface, dont les textes « reste scellée » du tableau de bord) ;
   - ta connexion avec les vrais comptes, la PR et la fusion dans `main` ;
   - les 4 lignes à preuve complète de l'audit, si tu veux les passer conformes ;
   - petits restes : le message d'erreur de l'agent (`rag/agent.py:47`) dit encore « scellée », car je n'ai pas modifié un texte envoyé au LLM après les mesures ; `tri_partielles_P1.md` date d'avant cette consigne ; la colonne `validation_po` reste « non » partout.

**Questions pour Saliou** :
1. Valides-tu les 7 propositions de T, une par une ou en bloc ?
2. RAG-01 : avec « non disponible dans le document », passe-t-elle « conforme », ou reste-t-elle partielle à cause des fragments de S12 ?
3. Veux-tu passer conformes L3, STK-08, STK-09 et ENV-02, à preuve complète selon l'audit ?
4. La colonne `validation_po` doit-elle passer à « oui » pour les décisions de D-93 ?
