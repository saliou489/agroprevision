# US16 (partiel) — MET-06 : erreur sur la production totale par coopérative

> 27/10/2026. `python scripts/run_met06.py` (Docker), sur les prédictions hors pli q50 de [US15_predictions_hors_pli.csv](US15_predictions_hors_pli.csv), protocoles **S et D seulement**. **2025 n'est pas utilisé** : le script refuse toute ligne de 2025. Détail : [US16_met06_production_cooperative.csv](US16_met06_production_cooperative.csv) ; résumé : [US16_met06_resume.csv](US16_met06_resume.csv).

**Définition retenue** :
- production d'une coopérative pour une campagne = somme des (rendement × surface) de ses parcelles, en tonnes ;
- erreur = production prévue (q50 × surface) − production réelle, en tonnes et en % de la réelle ;
- agrégation par **(coopérative, campagne)**, puisque la décision de vente est prise chaque saison. Pour S, cela donne 177 couples (59 coopératives × 3 campagnes) ; pour D, 59. La production réelle médiane d'un couple est d'environ 15 t.

| Protocole | Modèle | Erreur absolue moyenne (t) | Erreur absolue moyenne (%) | Erreur absolue médiane (%) | Production totale réelle (t) | Prévue (t) | Écart total (%) |
|---|---|---|---|---|---|---|---|
| S | ridge | 1.274 | 8.8 | 7.1 | 2791.4 | 2791.4 | −0.0 |
| S | lightgbm_quantile | 1.300 | 8.2 | 6.7 | 2791.4 | 2691.7 | −3.6 |
| S | gru | 1.260 | 8.2 | 6.6 | 2791.4 | 2702.7 | −3.2 |
| D | ridge | 1.666 | 12.8 | 10.5 | 835.0 | 919.1 | +10.1 |
| D | lightgbm_quantile | 0.943 | 6.9 | 5.5 | 835.0 | 859.6 | +2.9 |
| D | gru | 1.101 | 9.5 | 6.8 | 835.0 | 852.8 | +2.1 |

**Lecture** (descriptive, sans conclusion sur 2025) :
- **Par coopérative**, l'erreur typique est d'environ 7 à 9 % sur S, et de 5,5 à 13 % sur l'année sèche selon le modèle.
- **Au total**, LightGBM et le GRU **sous-estiment** la production de S d'environ 3 à 3,6 %, alors que Ridge tombe juste. Explication probable : q50 est une **médiane**, et pour des rendements dissymétriques la somme des médianes est inférieure à la somme des moyennes. Ridge, ajusté aux moindres carrés, vise la moyenne.
- Sur l'année sèche, Ridge **surestime** de 10 %.
- C'est un **US16 partiel** : le tableau comparatif complet (T, R, ST et références) reste à faire en US16.
