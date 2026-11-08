# Contrôle D-90 : page « Performance » contre MLflow

> Généré par `scripts/controle_performance_mlflow.py` (lecture seule de `mlruns/mlflow.db`). Lignes « toutes cultures » des protocoles S, D, R et ST ; T n'est jamais servi.

- Valeurs comparées : 42.
- Identiques : 0 ; égales après arrondi à 4 décimales : 26 ; vrais écarts : 0 ; sans équivalent dans MLflow : 16.

| Modèle | Protocole | Valeur affichée | Page | Exécution MLflow | Métrique | MLflow | Verdict |
|---|---|---|---|---|---|---|---|
| reference_culture | R | `rmse` | 0.3644 | `reference_culture-tout-R-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_culture | R | `rmse_moy_plis` | 0.3638 | `reference_culture-aucune-R` | `rmse_moy` | 0.363807 | arrondi |
| reference_culture | D | `rmse` | 0.3824 | `reference_culture-tout-D-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_culture | D | `rmse_moy_plis` | 0.3824 | `reference_culture-aucune-D` | `rmse_moy` | 0.382390 | arrondi |
| reference_culture | S | `rmse` | 0.3669 | `reference_culture-tout-S-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_culture | S | `rmse_moy_plis` | 0.3659 | `reference_culture-aucune-S` | `rmse_moy` | 0.365924 | arrondi |
| reference_culture | ST | `rmse` | 0.4539 | `reference_culture-tout-ST-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_culture | ST | `rmse_moy_plis` | 0.4527 | `reference_culture-aucune-ST` | `rmse_moy` | 0.452685 | arrondi |
| reference_departement_culture | R | `rmse` | 0.3638 | `reference_departement_culture-tout-R-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_departement_culture | R | `rmse_moy_plis` | 0.3625 | `reference_departement_culture-aucune-R` | `rmse_moy` | — | absent de MLflow |
| reference_departement_culture | D | `rmse` | 0.4068 | `reference_departement_culture-tout-D-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_departement_culture | D | `rmse_moy_plis` | 0.4068 | `reference_departement_culture-aucune-D` | `rmse_moy` | — | absent de MLflow |
| reference_departement_culture | S | `rmse` | 0.3669 | `reference_departement_culture-tout-S-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_departement_culture | S | `rmse_moy_plis` | 0.3659 | `reference_departement_culture-aucune-S` | `rmse_moy` | — | absent de MLflow |
| reference_departement_culture | ST | `rmse` | 0.4539 | `reference_departement_culture-tout-ST-cqr` | `rmse_regroupe` | — | absent de MLflow |
| reference_departement_culture | ST | `rmse_moy_plis` | 0.4527 | `reference_departement_culture-aucune-ST` | `rmse_moy` | — | absent de MLflow |
| ridge | R | `rmse` | 0.2596 | `ridge-tout-R-cqr` | `rmse_regroupe` | — | absent de MLflow |
| ridge | R | `rmse_moy_plis` | 0.2584 | `ridge-tout-R` | `rmse_moy` | 0.258432 | arrondi |
| ridge | D | `rmse` | 0.2663 | `ridge-tout-D-cqr` | `rmse_regroupe` | — | absent de MLflow |
| ridge | D | `rmse_moy_plis` | 0.2663 | `ridge-tout-D` | `rmse_moy` | 0.266319 | arrondi |
| ridge | S | `rmse` | 0.2601 | `ridge-tout-S-cqr` | `rmse_regroupe` | — | absent de MLflow |
| ridge | S | `rmse_moy_plis` | 0.2586 | `ridge-tout-S` | `rmse_moy` | 0.258584 | arrondi |
| ridge | ST | `rmse` | 0.3355 | `ridge-tout-ST-cqr` | `rmse_regroupe` | — | absent de MLflow |
| ridge | ST | `rmse_moy_plis` | 0.3327 | `ridge-tout-ST` | `rmse_moy` | 0.332666 | arrondi |
| lightgbm_quantile | R | `rmse` | 0.2510 | `lightgbm_quantile-tout-R-cqr` | `rmse_regroupe` | 0.251023 | arrondi |
| lightgbm_quantile | R | `rmse_moy_plis` | 0.2501 | `lightgbm_quantile-tout-R` | `rmse_moy` | 0.250113 | arrondi |
| lightgbm_quantile | R | `couverture_80` | 0.7021 | `lightgbm_quantile-tout-R-cqr` | `couverture_brute` | 0.702089 | arrondi |
| lightgbm_quantile | D | `rmse` | 0.1942 | `lightgbm_quantile-tout-D-cqr` | `rmse_regroupe` | 0.194186 | arrondi |
| lightgbm_quantile | D | `rmse_moy_plis` | 0.1942 | `lightgbm_quantile-tout-D` | `rmse_moy` | 0.194186 | arrondi |
| lightgbm_quantile | D | `couverture_80` | 0.7698 | `lightgbm_quantile-tout-D-cqr` | `couverture_brute` | 0.769841 | arrondi |
| lightgbm_quantile | S | `rmse` | 0.2568 | `lightgbm_quantile-tout-S-cqr` | `rmse_regroupe` | 0.256849 | arrondi |
| lightgbm_quantile | S | `rmse_moy_plis` | 0.2544 | `lightgbm_quantile-tout-S` | `rmse_moy` | 0.254426 | arrondi |
| lightgbm_quantile | S | `couverture_80` | 0.7221 | `lightgbm_quantile-tout-S-cqr` | `couverture_brute` | 0.722071 | arrondi |
| lightgbm_quantile | ST | `rmse` | 0.3701 | `lightgbm_quantile-tout-ST-cqr` | `rmse_regroupe` | 0.370056 | arrondi |
| lightgbm_quantile | ST | `rmse_moy_plis` | 0.3679 | `lightgbm_quantile-tout-ST` | `rmse_moy` | 0.367930 | arrondi |
| lightgbm_quantile | ST | `couverture_80` | 0.5789 | `lightgbm_quantile-tout-ST-cqr` | `couverture_brute` | 0.578947 | arrondi |
| gru | D | `rmse` | 0.2199 | `gru-tout-D-cqr` | `rmse_regroupe` | 0.219879 | arrondi |
| gru | D | `rmse_moy_plis` | 0.2199 | `gru-tout-D` | `rmse_moy` | 0.219879 | arrondi |
| gru | D | `couverture_80` | 0.7328 | `gru-tout-D-cqr` | `couverture_brute` | 0.732804 | arrondi |
| gru | S | `rmse` | 0.2554 | `gru-tout-S-cqr` | `rmse_regroupe` | 0.255367 | arrondi |
| gru | S | `rmse_moy_plis` | 0.2533 | `gru-tout-S` | `rmse_moy` | 0.253338 | arrondi |
| gru | S | `couverture_80` | 0.7411 | `gru-tout-S-cqr` | `couverture_brute` | 0.741144 | arrondi |
