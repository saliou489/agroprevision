# Rapport — consigne 06 (US13 : référence naïve + Ridge + MLflow)

> Session qui code, 26/10/2026. Sorties réelles. **Aucun push.**
> Chaque commit a été fait seulement après le contrôle Docker complet, enchaîné avec `&&` et sans tube. Pas de `--force`, pas de `--no-verify`, aucun commit amendé.
> Le manifeste est resté IDENTIQUE (`a01ff80a…2058`) à chaque contrôle. **2025 (protocole T) n'a jamais été utilisé.**

## 1. Mise en place

- `git checkout main && git pull origin main` → `Already up to date.` Puis `git checkout -b US13-reference-naive-ridge` → `Switched to a new branch 'US13-reference-naive-ridge'`.
- Cherry-pick du rapport 05 : je l'ai fait **sans commit automatique** (`git cherry-pick -n 53e84ca`), pour respecter la règle « commit seulement si Docker est vert ». Résultat : code 0, **aucun conflit**.
  - Le premier contrôle a échoué parce que Docker n'était pas démarré ; rien n'a été commité. Je l'ai démarré.
  - Après contrôle vert (`104 passed`, ruff et mypy OK, `--verifier` IDENTIQUE) : `git commit -C 53e84ca` → `6ef9029 US01: rapport d'exécution de la consigne 05`.
- `.vscode/` ajouté au `.gitignore` (`git check-ignore -v .vscode/` → `.gitignore:17:.vscode/`). Contrôle vert, puis `2a91609 US01: ignorer .vscode/`.
- J'ai relu `dataset.py`, `partitions.py`, `features.py` et `config/variables_par_date.yaml`. Les fonctions existantes sont réutilisées : `variables`, `charger_liste_blanche`, `ensembles`, `ensembles_de_reglage`, `empreinte`. Rien n'a été recréé.

## 2. Entrées du modèle

- Jeu : `data/features/jeu_d7.csv`.
- Variables : `variables(config, "d7", configuration)`. `ndvi_max_d7` n'y figure jamais (test `test_ndvi_max_d7_jamais_entree_du_modele`), `decade_max_d7` est gardée, et il n'y a ni climat de saison, ni `departement`, `region` ou `cooperative`.
- **32 lignes sans rendement exploitable**, exclues de l'apprentissage, du réglage et du score : 8 en 2022, 8 en 2023, 6 en 2024, 10 en 2025. Le manifeste les exclut déjà.
- Taille des tests : S et R = 1 101 ; ST = 361 ; D = 378.
- L'imputation et la standardisation se font dans un `Pipeline` scikit-learn, appris dans chaque pli sur l'apprentissage seul (test `test_imputeur_et_scaler_n_apprennent_que_l_apprentissage`).

## 3. Travail réalisé

| Élément | Fichier |
|---|---|
| Références naïves (globale ; par culture avec repli sur la moyenne globale) | `src/agroprevision/models/references.py` |
| Ridge : imputation (médiane / « inconnu ») + one-hot + standardisation + Ridge | `src/agroprevision/models/ridge.py` |
| Évaluation S, R, ST, D ; réglage interne d'alpha ; refus de T et de 2025 ; RMSE, MAE, R², RMSE par culture | `src/agroprevision/models/evaluation.py` |
| Script avec MLflow | `scripts/run_reference_ridge.py` |
| Tests | `tests/test_modeles.py` (13 tests) |
| Résultats | `docs/resultats/US13_reference_ridge.md`, `US13_metriques.csv`, `US13_rmse_par_culture.csv` |
| Décision | `docs/decisions_et_ambiguities.md` : D-44 |

**Grille d'alpha** : 0,01 à 100 en 9 pas logarithmiques. Avec des variables standardisées, l'alpha utile est proche de 1, et quatre ordres de grandeur couvrent tous les niveaux de régularisation raisonnables.

**Réglage (D-44)** : les plis internes viennent de `ensembles_de_reglage`. Ce sont les plis R pour le protocole R et les plis S pour les autres, sans 2023 pour D, **restreints à l'apprentissage du pli évalué**. Le test évalué ne sert donc jamais au réglage, ce que vérifie `test_reglage_dans_l_apprentissage_jamais_dans_le_test` sur les 4 protocoles.

### Deux incidents rencontrés pendant l'exécution, tous deux corrigés par un commit dédié avant les résultats
1. **MLflow 3.17** a refusé le stockage par fichiers : `MlflowException: The filesystem tracking backend (e.g., './mlruns') is in maintenance mode…`. Le suivi passe donc par une base SQLite `mlruns/mlflow.db`, avec les artefacts dans `mlruns/artefacts`, le tout ignoré par Git. Commit `d45a46d`.
2. Le premier lancement affichait `commit …+modifie` alors que l'arbre était propre côté hôte. La cause : dans Docker, Git ne connaît pas `core.autocrlf=true` et voit les fins de ligne CRLF comme des modifications. Le script passe désormais `-c core.autocrlf=true`, et le run final enregistre `d45a46dd0009af921ae3960a28867576f2c0d027`, sans « +modifie ».

### Sortie réelle de `python scripts/run_reference_ridge.py` (Docker, code 0)

```
jeu d7 : 1500 lignes ; sans rendement exploitable (exclues partout) : 32
commit d45a46dd0009af921ae3960a28867576f2c0d027 ; manifeste SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
 S reference_globale  aucune           RMSE 0.550 ± 0.060  MAE 0.384  R² -0.008  alphas {}
 S reference_culture  aucune           RMSE 0.366 ± 0.022  MAE 0.258  R² 0.534  alphas {}
 S ridge              ndvi_seul        RMSE 0.272 ± 0.026  MAE 0.186  R² 0.748  alphas {"1": 0.1, "2": 0.1, "3": 0.1, "4": 0.316…, "5": 0.1, "6": 0.316…}
 S ridge              climat_pratiques RMSE 0.336 ± 0.020  MAE 0.238  R² 0.612  alphas {tous 1.0}
 S ridge              tout             RMSE 0.248 ± 0.027  MAE 0.177  R² 0.791  alphas {tous 0.316…}
 R reference_globale  aucune           RMSE 0.552 ± 0.033  MAE 0.384  R² -0.004
 R reference_culture  aucune           RMSE 0.364 ± 0.021  MAE 0.258  R² 0.560
 R ridge              ndvi_seul        RMSE 0.269 ± 0.026  MAE 0.185  R² 0.758  alphas {0.0316…, 0.01}
 R ridge              climat_pratiques RMSE 0.336 ± 0.014  MAE 0.237  R² 0.626  alphas {1.0, 0.316…}
 R ridge              tout             RMSE 0.248 ± 0.025  MAE 0.178  R² 0.796  alphas {0.0316… à 0.316…}
ST reference_globale  aucune           RMSE 0.666 ± 0.144  MAE 0.429  R² -0.123
ST reference_culture  aucune           RMSE 0.453 ± 0.052  MAE 0.317  R² 0.436
ST ridge              ndvi_seul        RMSE 0.342 ± 0.056  MAE 0.229  R² 0.692
ST ridge              climat_pratiques RMSE 0.425 ± 0.048  MAE 0.306  R² 0.504
ST ridge              tout             RMSE 0.318 ± 0.058  MAE 0.214  R² 0.736
 D reference_globale  aucune           RMSE 0.495 ± 0.000  MAE 0.415  R² -0.320
 D reference_culture  aucune           RMSE 0.382 ± 0.000  MAE 0.292  R² 0.212
 D ridge              ndvi_seul        RMSE 0.235 ± 0.000  MAE 0.177  R² 0.703  alphas {"None": 0.1}
 D ridge              climat_pratiques RMSE 0.363 ± 0.000  MAE 0.268  R² 0.292  alphas {"None": 0.316…}
 D ridge              tout             RMSE 0.257 ± 0.000  MAE 0.195  R² 0.644  alphas {"None": 0.1}
écrit : /app/docs/resultats/US13_metriques.csv et US13_rmse_par_culture.csv
```

Les listes d'alphas trop longues ont été abrégées par « … » ; le détail exact est dans `US13_metriques.csv`. Le tableau complet, les RMSE par culture et les 5 lignes d'interprétation sont dans `docs/resultats/US13_reference_ridge.md`. En bref :
- Ridge bat la référence par culture partout (S : 0,248 contre 0,366) ;
- **S et R sont pratiquement identiques**, donc aucun signe de fuite spatiale pour ce modèle linéaire ;
- ST est le plus difficile (0,318 ± 0,058) ;
- sur 2023, « ndvi_seul » fait mieux que « tout » ;
- **pour le Niébé, Ridge ne bat pas toujours la référence par culture** (S climat_pratiques, D ndvi_seul et D tout) ;
- 3 prédictions négatives sur D (ndvi_seul), non corrigées.

### MLflow (vérifié par requête sur la base)
- `runs MLflow : 20`, soit 2 références × 4 protocoles + Ridge × 3 configurations × 4 protocoles.
- Tous les runs portent le tag `commit_git = d45a46dd…` et le tag `sha_manifeste = a01ff80a…`.
- Métriques par pli : `ridge-tout-S` a 6 pas de `rmse_pli`, `ridge-tout-D` en a 1. Plus `rmse_moy`, `rmse_et`, `mae_moy` et `r2_moy`.
- Paramètres : modèle, configuration, protocole, nombre de variables, grille d'alpha. **La liste exacte des variables et l'alpha retenu par pli** sont dans l'artefact `variables_et_alphas.json` de chaque run, ainsi que dans la colonne `alphas` du CSV.
- `git check-ignore -v mlruns/mlflow.db` → `.gitignore:11:mlruns/`. Aucun run n'est commité.

## 4. Tests et couverture
- Contrôle complet avant chaque commit : `117 passed` (104 avant + 13), `All checks passed!`, `Success: no issues found in 11 source files`, `Manifeste IDENTIQUE…`.
- Couverture (Docker) : **TOTAL 97 %**, comme avant. Détail : `models/evaluation.py` 97 %, `models/references.py` 100 %, `models/ridge.py` 100 %.

## 5. Commits (`git log --oneline -10`, avant le commit de ce rapport)

```
e84e29c US13: décision D-44 (réglage interne d'alpha, imputation, MLflow SQLite)
1cb9e20 US13: résultats des références naïves et de Ridge sur S, R, ST et D
d45a46d US13: MLflow sur base SQLite dans mlruns/ et détection fiable des modifications Git
cc80ac2 US13: script d'évaluation et journalisation MLflow (un run par modèle, configuration, protocole)
4e8fa71 US13: pipeline Ridge sans fuite, réglage interne d'alpha, évaluation S/R/ST/D et tests
3458367 US13: références naïves (moyenne globale, moyenne par culture avec repli)
2a91609 US01: ignorer .vscode/
6ef9029 US01: rapport d'exécution de la consigne 05
3e5acce Merge pull request #1 from saliou489/AGRO-12-nettoyage-unites
1900bf4 US14: critère préenregistré pour decade_max_d7
```

Ce rapport et la consigne 06 font l'objet d'un dernier commit local. L'état final (`git status -sb`, `git log --oneline -10`, contrôle Docker) est donné dans la réponse de la session.

## Questions pour Saliou

1. **D-44** : valides-tu le réglage interne ? Pour chaque pli évalué, alpha est choisi sur les plis de `ensembles_de_reglage` restreints à l'apprentissage de ce pli. Pour ST, il se règle seulement sur 2022-2023, ce qui est le plus prudent.
2. **Imputation de l'engrais** : la médiane globale de l'apprentissage est utilisée, et non la médiane culture × année prévue par D-24. Faut-il passer à la médiane par culture dès US14 ?
3. **Prédictions négatives** : il y en a 3 sur D (Ridge `ndvi_seul`). Faut-il prévoir une borne à 0 pour le modèle final (TST-02), ou garder Ridge tel quel comme modèle de comparaison ?
4. **Niébé** : Ridge ne bat pas la référence pour cette culture dans 3 cas. Faut-il le signaler dès la note de cadrage, ou attendre LightGBM (US14) ?
5. **alpha en paramètre MLflow** : l'alpha retenu par pli est en artefact JSON et dans le CSV, pas en paramètre individuel. Le veux-tu aussi en paramètre (par exemple `alpha_pli_1`…) ?
