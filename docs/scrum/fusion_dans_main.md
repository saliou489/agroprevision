# Plan de fusion dans `main` (consigne 28)

> Préparé le 05/11/2026 sans merge, sans rebase et sans push. **Saliou lance lui-même les commandes ci-dessous.** La définition de « terminé » (`docs/scrum/rituels.md:31-39`, SCR-10) exige « le code est **fusionné dans `main`** (PR ouverte et fusionnée par Saliou) ». Aujourd'hui, seule la PR #1 (AGRO-12, US04) est fusionnée : `main` = `origin/main` = `3e5acce` (« Merge pull request #1 from saliou489/AGRO-12-nettoyage-unites »).

## 1. Vérifications faites (sorties réelles)

| Vérification | Résultat |
|---|---|
| `git rev-list --count main..AGRO-38-US25-retour-v1` | **203** commits à fusionner |
| `git rev-list --count AGRO-38-US25-retour-v1..main` | **0** : `main` n'a rien que la branche n'ait déjà. La fusion se fait en avance rapide possible, sans conflit (`git merge-tree --write-tree main AGRO-38-US25-retour-v1` réussit). |
| Base commune | `3e5acce` (tête de `main`) |
| Commits merge dans la plage | aucun : historique linéaire |
| Branches de travail contenues dans `AGRO-38-US25-retour-v1` (`git rev-list --count AGRO-38-US25-retour-v1..<branche>` = 0) | **toutes** : `AGRO-38-US25-cache`, `AGRO-36-US22-tableau-de-bord`, `AGRO-33-US23-recherche-v2`, `AGRO-38-US25-eval-v2`, `AGRO-37-US24-chaine-rag`, `AGRO-33-US23-rag`, `AGRO-35-US21-api`, `AGRO-35-US21-chaine-prevision`, `AGRO-38-US25-evaluation`, `-rattrapage`, `-repli`, `-temperature`, `-modele`, `-essai-gemini`, `-diagnostic-gemini`, `AGRO-32-US18-shap`, `AGRO-31-US17-calibration`, `AGRO-30-US16-comparaison`, `AGRO-29-US15-gru`, `US14-lightgbm-quantiles`, `US13-reference-naive-ridge` |
| Seule exception : `AGRO-12-nettoyage-unites` | 1 commit absent, `53e84ca` (« US01: rapport d'exécution de la consigne 05 »), poussé après la PR #1. Son contenu est **identique** à celui du commit `6ef9029` de la branche : `git diff 53e84ca AGRO-38-US25-retour-v1 -- docs/consignes/rapport_consigne_05.md` est vide. **Rien n'est perdu** ; la branche AGRO-12 peut rester telle quelle. |
| `AGRO-38-US25-retour-v1` poussée | oui : `origin/AGRO-38-US25-retour-v1` = `d3310bc`, identique à la branche locale. |

**Attention, commits de la consigne 28.** Ils sont sur `AGRO-38-US25-demarrage-et-materiaux`, partie de `AGRO-38-US25-retour-v1` : EVA-03, contrôle de démarrage, ce plan et les matériaux du rapport. Une PR depuis `AGRO-38-US25-retour-v1` **ne les contient pas**. Deux options :
- **Option recommandée** : pousser `AGRO-38-US25-demarrage-et-materiaux` et ouvrir **une seule PR depuis cette branche**. Elle contient les 203 commits plus ceux de la consigne 28, toujours en avance rapide sur `main`.
- Ouvrir la PR depuis `AGRO-38-US25-retour-v1` comme prévu, puis une seconde PR pour la consigne 28.

## 2. Test à lancer avant (sur la branche qui sera fusionnée, arbre propre)

```bash
git switch AGRO-38-US25-demarrage-et-materiaux      # ou AGRO-38-US25-retour-v1
git status -s                                        # doit être vide
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
```

Attendu : tous les tests passent, `All checks passed!`, `Success: no issues found`, et `Manifeste IDENTIQUE … a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`.

## 3. Commandes de Saliou (création de la PR, puis fusion)

Avec `gh` (dépôt `saliou489/agroprevision`) :

```bash
# 1. pousser la branche (option recommandée)
git push -u origin AGRO-38-US25-demarrage-et-materiaux

# 2. créer la PR vers main
gh pr create --repo saliou489/agroprevision --base main --head AGRO-38-US25-demarrage-et-materiaux \
  --title "AGRO-38 US25: livraison des sprints 2 et 3 (prévision, API, RAG, assistant, interface)" \
  --body-file docs/scrum/fusion_dans_main.md

# 3. relire la PR sur GitHub, puis fusionner en GARDANT les commits (pas de squash : les clés Jira restent liées)
gh pr merge --repo saliou489/agroprevision --merge <numéro de la PR>

# 4. mettre main à jour en local et vérifier
git switch main && git pull --ff-only origin main
git rev-list --count main..AGRO-38-US25-demarrage-et-materiaux     # attendu : 0
```

Ne pas utiliser `--squash` ni `--rebase` : les 203 messages `AGRO-<n> US<xx>` sont la trace « ticket lié aux commits » (DoD, point 4). Pour faire la même chose sans `gh`, ouvrir la PR sur GitHub (« Compare & pull request », base `main`) puis cliquer « Create a merge commit ».

## 4. Risques

| Risque | Constat | Gravité |
|---|---|---|
| Conflits | Aucun : `main` n'a pas avancé depuis `3e5acce`. Fusion en avance rapide possible. | nulle |
| Fichiers volumineux | 592 nouveaux fichiers de contenu dans la plage, **51,0 Mo** au total. Plus gros fichier : `docs/rag/corpus/S12.pdf` (17,1 Mo), sous la limite de 100 Mo de GitHub et sous son seuil d'avertissement de 50 Mo. Les autres font moins de 4,4 Mo (PDF du corpus, prédictions hors pli). Dossier `.git` local : 47 Mo. La branche est déjà poussée, donc le transfert est déjà fait. | faible |
| `.env` ou clés dans l'historique (toutes les branches, `git log --all`) | Aucun fichier `.env` ni `comptes_demo.json` jamais ajouté : seul `.env.example` existe. Aucune clé Google (motif `AIza…`) : **0** commit. `AGRO_GEMINI_CLE=` avec une valeur : **0** commit. Clé privée (`BEGIN … PRIVATE`) : **0**. Hachage bcrypt : **0**. `AGRO_JWT_CLE=` avec une valeur : 3 commits, tous inoffensifs (l'exemple « a_remplacer_par_… » de `.env.example`, un faux de test de 5 caractères dans `tests/test_api.py`, un exemple de 3 caractères dans `docs/demo/liste_controle_avant_demo.md`). Aucune valeur n'a été affichée pendant la recherche. | nulle |
| Données de 2025 | `data/raw/parcelles_rendements_agrosahel_brut.csv` (383 lignes de 2025 sur 1 530), `data/clean/parcelles_clean.csv` et `data/features/jeu_d7.csv` (377 sur 1 500) sont **déjà dans `main`** depuis la PR #1. Ce sont les données fournies, et 2025 est scellé par le code (refus 422 de l'API, verrou du protocole T), pas par absence. La fusion n'ajoute aucun score de 2025. Les lignes ont été comptées, aucun rendement de 2025 n'a été lu. | à dire dans le rapport |
| T non lancé | La fusion ne lance rien. `evaluer_T_unique.py` reste à lancer sur ordre écrit, après une nouvelle vérification des paquets sur arbre propre (`docs/resultats/fiche_relecture_paquets_T.md`). | — |

## 5. Commits à fusionner par user story (203, du plus ancien au plus récent)

Les commits antérieurs au 27/10 ne portent que `US<xx>` ; ils sont rattachés à leur clé par `docs/jira_correspondance.md` (US01 → AGRO-14, US13 → AGRO-27, US14 → AGRO-28).

| Clé | Story | Commits |
|---|---|---|
| AGRO-14 | US01 | 4 |
| AGRO-23 | US20 | 2 |
| AGRO-27 | US13 | 8 |
| AGRO-28 | US14 | 9 |
| AGRO-29 | US15 | 7 |
| AGRO-30 | US16 | 8 |
| AGRO-31 | US17 | 6 |
| AGRO-32 | US18 | 5 |
| AGRO-33 | US23 | 14 |
| AGRO-34 | US19 | 6 |
| AGRO-35 | US21 | 46 |
| AGRO-36 | US22 | 7 |
| AGRO-37 | US24 | 16 |
| AGRO-38 | US25 | 56 |
| AGRO-39 | US26 | 1 |
| AGRO-43 | US30 | 8 |
| **Total** | | **203** |

### AGRO-14 — 4 commit(s), du 2026-10-25 au 2026-10-27

- `6ef9029` 2026-10-25 US01: rapport d'exÃ©cution de la consigne 05
- `2a91609` 2026-10-26 US01: ignorer .vscode/
- `ac1807f` 2026-10-27 US01: fins de ligne
- `ec6e368` 2026-10-27 AGRO-14 US01: correspondance entre les stories et les clÃ©s Jira

### AGRO-23 — 2 commit(s), du 2026-10-27 au 2026-10-28

- `07b6e14` 2026-10-27 AGRO-23 US20: squelette du corpus RAG
- `0137d2b` 2026-10-28 AGRO-23 US20: corpus de 7 documents rÃ©els (12 prÃ©vus) et registre

### AGRO-27 — 8 commit(s), du 2026-10-26 au 2026-10-27

- `3458367` 2026-10-26 US13: rÃ©fÃ©rences naÃ¯ves (moyenne globale, moyenne par culture avec repli)
- `4e8fa71` 2026-10-26 US13: pipeline Ridge sans fuite, rÃ©glage interne d'alpha, Ã©valuation S/R/ST/D et tests
- `cc80ac2` 2026-10-26 US13: script d'Ã©valuation et journalisation MLflow (un run par modÃ¨le, configuration, protocole)
- `d45a46d` 2026-10-26 US13: MLflow sur base SQLite dans mlruns/ et dÃ©tection fiable des modifications Git
- `1cb9e20` 2026-10-26 US13: rÃ©sultats des rÃ©fÃ©rences naÃ¯ves et de Ridge sur S, R, ST et D
- `e84e29c` 2026-10-26 US13: dÃ©cision D-44 (rÃ©glage interne d'alpha, imputation, MLflow SQLite)
- `69265a3` 2026-10-26 US13: consigne 06 et rapport d'exÃ©cution
- `e3d371a` 2026-10-27 AGRO-27 US13: rÃ©fÃ©rence dÃ©partement Ã— culture

### AGRO-28 — 9 commit(s), du 2026-10-27 au 2026-10-27

- `bdae867` 2026-10-27 US14: engrais imputÃ© par la mÃ©diane de sa culture (apprentissage seul) et bornage Ã  0 des sorties
- `5f515a6` 2026-10-27 US14: LightGBM quantiles 10/50/90, rÃ©glage interne sur la pinball, mÃ©triques de quantiles
- `bcd67bb` 2026-10-27 US14: tests (mÃ©diane par culture, bornage, non-croisement, pinball, couverture, reproductibilitÃ©)
- `a3d1929` 2026-10-27 US14: critÃ¨re prÃ©enregistrÃ© decade_max_d7 (SHAP et RMSE sur S sans 2023) et ses tests
- `076ea97` 2026-10-27 US14: script d'Ã©valuation (LightGBM, Ridge relancÃ©, rÃ©fÃ©rences) et journalisation MLflow
- `795716b` 2026-10-27 US14: critÃ¨re D-45 calculÃ© et appliquÃ© - decade_max_d7 retirÃ©e des modÃ¨les
- `9363e8e` 2026-10-27 US14: mÃ©triques LightGBM quantiles, Ridge relancÃ© et rÃ©fÃ©rences (S, R, ST, D)
- `4b024f1` 2026-10-27 US14: rÃ©sultats LightGBM quantiles et Ridge relancÃ©, avec interprÃ©tation
- `5aec354` 2026-10-27 US14: consigne 07 et rapport d'exÃ©cution

### AGRO-29 — 7 commit(s), du 2026-10-27 au 2026-10-27

- `10c3ab6` 2026-10-27 AGRO-29 US15: corrections du plan (D-46 GRU non sacrifiable, MET-06 dans US16, avancement rÃ©el, D-47 R11)
- `3ee7386` 2026-10-27 AGRO-29 US15: sÃ©quence NDVI d1-7 causale et GRU compact en quantiles (CPU, graine fixe)
- `6d32cab` 2026-10-27 AGRO-29 US15: script d'Ã©valuation du GRU sur S et D, comparaison Ã  Ridge et LightGBM, MLflow
- `ce351a5` 2026-10-27 AGRO-29 US15: rÃ©sultats du GRU sur S et D, comparÃ©s Ã  Ridge et LightGBM
- `bccea40` 2026-10-27 AGRO-29 US15: tests de la branche GRU d'evaluer et des pinballs internes (couverture 98 %)
- `cfe473f` 2026-10-27 AGRO-29 US15: consigne 08 et rapport d'exÃ©cution
- `dce37bd` 2026-10-27 AGRO-29 US15: CLAUDE.md (rÃ¨gles permanentes)

### AGRO-30 — 8 commit(s), du 2026-10-27 au 2026-10-27

- `003bd28` 2026-10-27 AGRO-30 US16: MET-06, erreur sur la production totale par coopÃ©rative (fonction pure, testÃ©e Ã  la main)
- `3432833` 2026-10-27 AGRO-30 US16: script MET-06 sur les prÃ©dictions hors pli de S et D
- `26a5342` 2026-10-27 AGRO-30 US16: rÃ©sultats MET-06 (production par coopÃ©rative) sur S et D
- `8aff15c` 2026-10-27 AGRO-30 US16: tableau comparatif et MET-02/VAL-05
- `bed66b6` 2026-10-27 AGRO-30 US16: dÃ©cisions LLM et pratiques
- `d0a4279` 2026-10-27 AGRO-30 US16: calendrier corrigÃ©
- `d15eee3` 2026-10-27 AGRO-30 US16: consigne 09 et rapport d'exÃ©cution
- `9eadd90` 2026-10-27 AGRO-30 US16: gains sur les deux rÃ©fÃ©rences et preuve MOD-01

### AGRO-31 — 6 commit(s), du 2026-10-27 au 2026-10-27

- `11e3880` 2026-10-27 AGRO-31 US17: prÃ©enregistrement de la calibration conforme
- `ea698d5` 2026-10-27 AGRO-31 US17: prÃ©enregistrement de la rÃ¨gle de choix du modÃ¨le
- `eb8b158` 2026-10-27 AGRO-31 US17: calibration conforme CQR selon le prÃ©enregistrement, et ses tests
- `244b47c` 2026-10-27 AGRO-31 US17: script de calibration et application mÃ©canique de la rÃ¨gle de choix
- `33b6578` 2026-10-27 AGRO-31 US17: rÃ©sultats de la calibration conforme et du choix du modÃ¨le (T non utilisÃ©)
- `09fadad` 2026-10-27 AGRO-31 US17: consigne 10 et rapport d'exÃ©cution

### AGRO-32 — 5 commit(s), du 2026-10-27 au 2026-10-28

- `a922474` 2026-10-27 AGRO-32 US18: dÃ©cisions D-48 et suivantes, conception RAG
- `11d6741` 2026-10-27 AGRO-32 US18: SHAP exact (LightGBM) et Shapley par permutations (GRU)
- `8e77019` 2026-10-27 AGRO-32 US18: rÃ©sultats SHAP et verdict de faisabilitÃ© sur le GRU
- `cf4659c` 2026-10-28 AGRO-32 US18: matrice (EF-14, INC-02, INC-03, OS2, EF-11) et calendrier
- `b9e8156` 2026-10-28 AGRO-32 US18: consigne 11 et rapport d'exÃ©cution

### AGRO-33 — 14 commit(s), du 2026-10-29 au 2026-11-05

- `afacc45` 2026-10-29 AGRO-33 US23: registre corrigÃ© (S05 maÃ¯s, licences non trouvÃ©es)
- `4f4439f` 2026-10-29 AGRO-33 US23: extraction, dÃ©coupage, index Chroma et recherche
- `52aad36` 2026-10-29 AGRO-33 US23: ingestion rÃ©elle du corpus (81 passages, e5-small local)
- `0df75d9` 2026-10-30 AGRO-33 US23: 4 documents ajoutÃ©s au corpus et colonne culture
- `9c18322` 2026-10-30 AGRO-33 US23: rÃ©indexation (11 documents, 140 passages, culture)
- `532ea0a` 2026-10-31 AGRO-33 US23: registre, licence de S07 et adresse de S01
- `30a8506` 2026-11-01 AGRO-33 US23: cÃ©sures invisibles retirÃ©es Ã  l'extraction
- `adbd433` 2026-11-02 AGRO-33 US23: pages des citations
- `c88e92c` 2026-11-02 AGRO-33 US23: passages abÃ®mÃ©s de S12
- `9bf470d` 2026-11-02 AGRO-33 US23: vÃ©rification des questions de rÃ©fÃ©rence
- `ed23653` 2026-11-05 AGRO-33 US23: recherche v2 (passages de 150 Ã  250 mots)
- `b0025e4` 2026-11-05 AGRO-33 US23: mesures de la recherche v2
- `4982f6e` 2026-11-05 AGRO-33 US23: questions de contrÃ´le validÃ©es par Saliou
- `727598a` 2026-11-05 AGRO-33 US23: D-91 et D-92 validÃ©es ; correction de la mesure de la recherche v2

### AGRO-34 — 6 commit(s), du 2026-10-27 au 2026-10-28

- `c347dc5` 2026-10-27 AGRO-34 US19: prÃ©enregistrement de l'ablation
- `6aeaf3b` 2026-10-27 AGRO-34 US19: code de l'ablation prÃ©enregistrÃ©e
- `d1ff230` 2026-10-28 AGRO-34 US19: ablation, prÃ©dictions Ã©crites avant le rÃ©sumÃ©
- `ad99a6a` 2026-10-28 AGRO-34 US19: ligne de docstring trop longue (ruff E501)
- `164b0ec` 2026-10-28 AGRO-34 US19: rÃ©sultats de l'ablation
- `b77d7d9` 2026-10-28 AGRO-34 US19: test du groupe retirable absent Ã  une date

### AGRO-35 — 46 commit(s), du 2026-10-28 au 2026-11-05

- `58160ac` 2026-10-28 AGRO-35 US21: dÃ©cisions D-52 et suivantes
- `157bfe7` 2026-10-28 AGRO-35 US21: dÃ©claration de la variante sans parcelle
- `3f8e5bd` 2026-10-28 AGRO-35 US21: entraÃ®nement final et paquet d'artefacts
- `177e019` 2026-10-28 AGRO-35 US21: chaÃ®ne de prÃ©vision d'une parcelle Ã  d7
- `8334c7d` 2026-10-28 AGRO-35 US21: scripts de l'essai Ã  blanc et de l'Ã©valuation unique (non exÃ©cutÃ©e)
- `41c0ec8` 2026-10-28 AGRO-35 US21: essai Ã  blanc de la chaÃ®ne (2022-2023 vers 2024)
- `55edfc7` 2026-10-28 AGRO-35 US21: limites pour L4, matrice et calendrier
- `f072094` 2026-10-28 AGRO-35 US21: paquets dÃ©signÃ©s explicitement pour T, choisis par date ailleurs
- `4336935` 2026-10-28 AGRO-35 US21: consigne 12 et rapport d'exÃ©cution
- `43c8afb` 2026-10-28 AGRO-35 US21: marqueur d'Ã©valuation unique en deux temps
- `393c971` 2026-10-28 AGRO-35 US21: authentification JWT, rÃ´les et comptes fictifs
- `80bb579` 2026-10-28 AGRO-35 US21: endpoints de prÃ©vision et de liste par coopÃ©rative
- `100ea3a` 2026-10-28 AGRO-35 US21: tests de l'API (rÃ´les, schÃ©ma, fond, dÃ©marrage)
- `45ba5da` 2026-10-28 AGRO-35 US21: service Docker de l'API, README et mesure des temps
- `e9068ca` 2026-10-28 AGRO-35 US21: matrice et calendrier aprÃ¨s l'API
- `c904cd1` 2026-10-28 AGRO-35 US21: aucune exception ne remonte au serveur
- `96ae950` 2026-10-28 AGRO-35 US21: consigne 13 et rapport d'exÃ©cution
- `eb00e1b` 2026-10-29 AGRO-35 US21: dÃ©cisions D-59 Ã  D-63
- `b816e1f` 2026-10-29 AGRO-35 US21: rÃ´le producteur limitÃ© Ã  ses parcelles
- `f9136fd` 2026-10-29 AGRO-35 US21: explication du GRU en lot, rÃ©sultats identiques
- `7fc5b38` 2026-10-29 AGRO-35 US21: mesures de l'explication en lot (ENF-01)
- `f44608e` 2026-10-29 AGRO-35 US21: fiche de relecture des paquets pour l'Ã©valuation unique
- `4efadaa` 2026-10-29 AGRO-35 US21: fiche de relecture produite (tout conforme)
- `af3e8ad` 2026-10-30 AGRO-35 US21: dÃ©cisions D-64 Ã  D-68
- `c1f8b68` 2026-10-31 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 15
- `b8e2846` 2026-10-31 AGRO-35 US21: dÃ©cisions validÃ©es D-66 Ã  D-71
- `979b5b5` 2026-10-31 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 16
- `ad05cb5` 2026-10-31 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 17
- `2d4bedc` 2026-11-01 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 18
- `af93b97` 2026-11-01 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 19
- `dd15262` 2026-11-01 AGRO-35 US21: dÃ©cisions D-72 Ã  D-75
- `deb1655` 2026-11-02 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 20
- `4139b60` 2026-11-02 AGRO-35 US21: dÃ©cisions D-76 Ã  D-79
- `4c1fe37` 2026-11-02 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 21
- `fe8f29a` 2026-11-02 AGRO-35 US21: dÃ©cisions D-80 Ã  D-82
- `8d53f2d` 2026-11-02 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 22
- `2f6829a` 2026-11-04 AGRO-35 US21: dÃ©cisions D-83 Ã  D-86
- `1fa9275` 2026-11-04 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 23
- `c096b2e` 2026-11-04 AGRO-35 US21: dÃ©cision D-87 (arrÃªt au premier Ã©chec de connexion)
- `a66547d` 2026-11-04 AGRO-35 US21: dÃ©cisions D-88 Ã  D-90 et date de rendu
- `759feb4` 2026-11-04 AGRO-35 US21: points d'accÃ¨s parcelles, NDVI et performance
- `6735738` 2026-11-04 AGRO-35 US21: matrice et calendrier aprÃ¨s la consigne 24
- `5ab5f3f` 2026-11-05 AGRO-35 US21: matrice selon la relecture de eval-v1
- `9593d39` 2026-11-05 AGRO-35 US21: calendrier Ã  J-2
- `6194d3c` 2026-11-05 AGRO-35 US21: calendrier Ã  J-1 du gel
- `f2d8bd9` 2026-11-05 AGRO-35 US21: matrice sur la base de eval-v1 relue

### AGRO-36 — 7 commit(s), du 2026-11-04 au 2026-11-04

- `ec10e11` 2026-11-04 AGRO-36 US22: socle de l'interface et connexion
- `68b63f4` 2026-11-04 AGRO-36 US22: page parcelles
- `51285ad` 2026-11-04 AGRO-36 US22: courbe NDVI
- `99781f5` 2026-11-04 AGRO-36 US22: page performance
- `f10658d` 2026-11-04 AGRO-36 US22: service interface dans docker compose
- `c69749d` 2026-11-04 AGRO-36 US22: revue des libellÃ©s
- `63667a6` 2026-11-04 AGRO-36 US22: consigne 24 et rapport d'exÃ©cution

### AGRO-37 — 16 commit(s), du 2026-10-30 au 2026-11-05

- `abb9eba` 2026-10-30 AGRO-37 US24: filtre par culture
- `3b291d7` 2026-10-30 AGRO-37 US24: chaÃ®ne RAG avec citations et refus
- `7b0bf35` 2026-10-30 AGRO-37 US24: identifiants masquÃ©s dans les passages, liste des champs envoyÃ©s
- `f76debd` 2026-10-31 AGRO-37 US24: refus des numÃ©ros et e-mails avant tout envoi (D-71)
- `ca60237` 2026-10-31 AGRO-37 US24: client Gemini alignÃ© sur la documentation, lecture tolÃ©rante
- `c01368a` 2026-11-01 AGRO-37 US24: dÃ©lai et niveau de rÃ©flexion configurables
- `2095a0d` 2026-11-01 AGRO-37 US24: plus de tempÃ©rature imposÃ©e (D-74), rÃ©flexion low par dÃ©faut
- `000055a` 2026-11-01 AGRO-37 US24: refus des numÃ©ros de 9 chiffres (D-73)
- `26462d8` 2026-11-01 AGRO-37 US24: relance unique et repli sans LLM (D-75)
- `384278c` 2026-11-02 AGRO-37 US24: limiteur de dÃ©bit et dÃ©lai de 25 s (D-77)
- `604f9aa` 2026-11-02 AGRO-37 US24: erreurs de connexion = indisponibilitÃ© (D-78)
- `c7b6190` 2026-11-02 AGRO-37 US24: seuil de refus calculÃ© une seule fois (0,83), application en attente
- `f7a9edb` 2026-11-04 AGRO-37 US24: cache local des rÃ©ponses (D-84)
- `5fea8ab` 2026-11-04 AGRO-37 US24: modÃ¨les de relais (D-85, D-86)
- `45f699f` 2026-11-04 AGRO-37 US24: empreinte de l'index obligatoire avec un cache
- `d4bf753` 2026-11-05 AGRO-37 US24: expiration du cache des rÃ©ponses

### AGRO-38 — 56 commit(s), du 2026-10-30 au 2026-11-05

- `ab8053f` 2026-10-30 AGRO-38 US25: agent Ã  deux outils, boucle Ã©crite Ã  la main
- `32e7e76` 2026-10-31 AGRO-38 US25: consigne 15 et rapport d'exÃ©cution
- `0d91592` 2026-10-31 AGRO-38 US25: chiffres de rendement, gabarit systÃ©matique (D-70)
- `9179a04` 2026-10-31 AGRO-38 US25: consigne 16 et rapport d'exÃ©cution
- `b6b8fe5` 2026-10-31 AGRO-38 US25: questions de fumÃ©e
- `4d3872c` 2026-10-31 AGRO-38 US25: script d'essai de fumÃ©e
- `f5807ff` 2026-10-31 AGRO-38 US25: rÃ©sultats de l'essai de fumÃ©e
- `f0d9134` 2026-10-31 AGRO-38 US25: consigne 17 et rapport d'exÃ©cution
- `19e2232` 2026-11-01 AGRO-38 US25: script de diagnostic Gemini
- `fd48024` 2026-11-01 AGRO-38 US25: rÃ©sultats du diagnostic
- `cf3a3b9` 2026-11-01 AGRO-38 US25: consigne 18 et rapport d'exÃ©cution
- `033c3b2` 2026-11-01 AGRO-38 US25: sÃ©rie 2 du diagnostic Gemini
- `c350d63` 2026-11-01 AGRO-38 US25: rÃ©sultats de la sÃ©rie 2
- `d931eba` 2026-11-01 AGRO-38 US25: consigne 19 et rapport d'exÃ©cution
- `7d35953` 2026-11-01 AGRO-38 US25: rÃ¨gle des chiffres affinÃ©e (D-72)
- `256678d` 2026-11-01 AGRO-38 US25: repli de l'agent pour les questions de parcelle
- `1542ad4` 2026-11-02 AGRO-38 US25: sÃ©rie 3 du diagnostic Gemini
- `de83e0b` 2026-11-02 AGRO-38 US25: rÃ©sultats de la sÃ©rie 3 du diagnostic Gemini
- `ad1b282` 2026-11-02 AGRO-38 US25: rÃ©sultats de l'essai de fumÃ©e, sÃ©rie 3
- `cc29485` 2026-11-02 AGRO-38 US25: consigne 20 et rapport d'exÃ©cution
- `142122e` 2026-11-02 AGRO-38 US25: 20 questions de rÃ©fÃ©rence importÃ©es
- `16cfeb4` 2026-11-02 AGRO-38 US25: script d'Ã©valuation des 20 questions
- `c29c075` 2026-11-02 AGRO-38 US25: sÃ©rie 4 du diagnostic (F4 et F5, texte brut du LLM)
- `ecc5d39` 2026-11-02 AGRO-38 US25: rÃ©sultats de la fumÃ©e F4 et F5
- `ec33021` 2026-11-02 AGRO-38 US25: consigne 21 et rapport d'exÃ©cution
- `2918658` 2026-11-02 AGRO-38 US25: Q11 corrigÃ©e et mode d'emploi Ã  jour
- `51c2c7a` 2026-11-02 AGRO-38 US25: Ã©valuation reprenable, deux durÃ©es
- `b2fdfee` 2026-11-02 AGRO-38 US25: Ã©valuation des 20 questions, sÃ©rie eval-v1
- `d5bbd10` 2026-11-02 AGRO-38 US25: fiche de relecture eval-v1
- `08464f0` 2026-11-02 AGRO-38 US25: mesures de la sÃ©rie eval-v1
- `c3e0fd2` 2026-11-02 AGRO-38 US25: consigne 22 et rapport d'exÃ©cution
- `1d82eae` 2026-11-04 AGRO-38 US25: reprise sans Ã©craser la relecture, mesures rÃ©gÃ©nÃ©rÃ©es
- `af9233a` 2026-11-04 AGRO-38 US25: sÃ©rie d'essai du modÃ¨le de relais (F1 et F2, 3 appels)
- `9d795b0` 2026-11-04 AGRO-38 US25: plan de dÃ©monstration sous quota
- `b1966f4` 2026-11-04 AGRO-38 US25: consigne 23 et rapport d'exÃ©cution
- `16c21e2` 2026-11-04 AGRO-38 US25: plafond par exÃ©cution (--appels-max) pour les reprises
- `100e53f` 2026-11-04 AGRO-38 US25: fiche de relecture eval-v1 (Q01 Ã  Q18) validÃ©e par Saliou
- `070171c` 2026-11-04 AGRO-38 US25: reprise de eval-v1 interrompue par le rÃ©seau, rapport
- `05af64f` 2026-11-04 AGRO-38 US25: D-87 dans l'Ã©valuation des questions de rÃ©fÃ©rence
- `f1b04b7` 2026-11-04 AGRO-38 US25: eval-v1 complÃ¨te (Q19, Q20) et essai du relais (503)
- `0147cca` 2026-11-04 AGRO-38 US25: plan de dÃ©monstration mis Ã  jour
- `b8641aa` 2026-11-05 AGRO-38 US25: relecture de Saliou, Q19 et Q20
- `0988295` 2026-11-05 AGRO-38 US25: bilan de la relecture de eval-v1
- `99fb7a5` 2026-11-05 AGRO-38 US25: exemple d'identifiant et sources de l'agent
- `795595b` 2026-11-05 AGRO-38 US25: option --questions pour une sÃ©rie de contrÃ´le
- `f9b4d99` 2026-11-05 AGRO-38 US25: contrÃ´le de Q15 et Q19 aprÃ¨s correction
- `2c3aa93` 2026-11-05 AGRO-38 US25: consigne 25 et rapport d'exÃ©cution
- `f46087f` 2026-11-05 AGRO-38 US25: sÃ©rie eval-v2
- `5939b4e` 2026-11-05 AGRO-38 US25: fiche de relecture eval-v2
- `4ca3e4a` 2026-11-05 AGRO-38 US25: vÃ©rification des paquets avant T
- `a40e903` 2026-11-05 AGRO-38 US25: liste de contrÃ´le avant la dÃ©monstration
- `808e7ae` 2026-11-05 AGRO-38 US25: consigne 26 et rapport d'exÃ©cution
- `df22d59` 2026-11-05 AGRO-38 US25: relecture de Saliou, eval-v2
- `a0398e5` 2026-11-05 AGRO-38 US25: retour Ã  la recherche v1 par dÃ©faut
- `4168ca9` 2026-11-05 AGRO-38 US25: D-91 rejetÃ©e, v2 documentÃ©e comme essai
- `d3310bc` 2026-11-05 AGRO-38 US25: consigne 27 et rapport d'exÃ©cution

### AGRO-39 — 1 commit(s), du 2026-11-04 au 2026-11-04

- `929b912` 2026-11-04 AGRO-39 US26: page assistant avec Ã©tats d'honnÃªtetÃ©

### AGRO-43 — 8 commit(s), du 2026-10-27 au 2026-10-29

- `aab56dd` 2026-10-27 AGRO-43 US30: matrice de conformitÃ© mise Ã  jour avec les preuves au 27/10 (EF-10 Ã  EF-14, MOD, VAL, MET)
- `5a6529b` 2026-10-27 AGRO-43 US30: matrice de conformitÃ© mise Ã  jour (consigne 09 : MOD-01, MET-02, MET-06, VAL-05, LLM)
- `98e95be` 2026-10-27 AGRO-43 US30: matrice et seuil P1 mis Ã  jour (consigne 10 : INC-01, MET-05, EF-13, MOD-04, COR)
- `0237642` 2026-10-28 AGRO-43 US30: plan des P1 restants
- `90e5d2d` 2026-10-29 AGRO-43 US30: lot A, preuves vÃ©rifiÃ©es
- `567d219` 2026-10-29 AGRO-43 US30: documents Scrum du sprint 1
- `650c579` 2026-10-29 AGRO-43 US30: matrice et calendrier aprÃ¨s la consigne 14
- `8318134` 2026-10-29 AGRO-43 US30: consigne 14 et rapport d'exÃ©cution

