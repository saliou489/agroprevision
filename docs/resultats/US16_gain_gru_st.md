# Gain du GRU sur ST par rapport aux références (consigne 31)

> Généré par `scripts/gain_gru_st.py`, sans ré-entraîner. GRU : `US17_predictions_calibrees.csv` ; références : `US16_predictions_hors_pli.csv`.
> Gain = 1 − RMSE du modèle / RMSE de la référence. Même fonction qu'US16 : 2 000 tirages, graine 42.
> Contrôle : la même procédure retrouve le gain du Ridge sur ST publié (écart maximal 0.005 point).

| Référence | Grappes | Gain (%) | IC 95 % bas | IC 95 % haut | n grappes |
|---|---|---|---|---|---|
| reference_culture | parcelle | 22.58 | 18.75 | 26.88 | 361 |
| reference_culture | departement | 22.58 | 16.72 | 29.36 | 12 |
| reference_departement_culture | parcelle | 22.58 | 18.75 | 26.88 | 361 |
| reference_departement_culture | departement | 22.58 | 16.72 | 29.36 | 12 |

Sous ST, la référence département × culture se replie à 100 % sur la culture : les deux références sont identiques.
