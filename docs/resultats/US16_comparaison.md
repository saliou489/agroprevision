# US16 — Tableau comparatif (prévision à la décade 7 ; T évaluée une seule fois le 06/11/2026)

> Produit le 27/10/2026 par `python scripts/run_comparaison.py` (Docker, branche `AGRO-30-US16-comparaison`, manifeste `a01ff80a…2058` IDENTIQUE). Fichiers : `US16_comparaison.csv` (modèle × protocole × culture × métriques), `US16_predictions_hors_pli.csv`, `US16_gain_reference.csv`, `US16_agregats_production.csv`, `US16_val05_d7_contre_complet.csv`.
> **Protocole T (2025) : T évaluée une seule fois le 06/11/2026**, hors de ce script, par `scripts/evaluer_T_unique.py` (résultats : `T_resultats.md`). Le script US16 ne l'exécute pas. Mise à jour du 07/11/2026 (consigne 35) : colonne T ci-dessous recopiée de `T_resultats.md` ; Ridge et LightGBM non évalués sur T.
> **GRU : S et D seulement** (décision de Saliou) ; ses lignes R et ST sont marquées « non évalué ».

## Provenance des prédictions

- Ridge, LightGBM et GRU « tout » sur S et D : **réutilisés** d'US15 (`US15_predictions_hors_pli.csv`).
- Ridge et LightGBM « tout » sur R et ST : **recalculés** (graine fixe). Leurs RMSE moyens par pli retrouvent exactement ceux d'US14 : Ridge R 0,2584 ; LightGBM R 0,2501 ; Ridge ST 0,3327 ; LightGBM ST 0,3679.
- Les deux références sont recalculées (quelques secondes).

## Tableau global (RMSE en t/ha)

`rmse` est calculé sur toutes les prédictions hors pli regroupées. `rmse_moy_plis` est la moyenne des RMSE par pli, comme dans US13 à US15 ; les deux diffèrent un peu.

| Modèle | R | D | S | ST | T |
|---|---|---|---|---|---|
| Réf. culture | 0,364 | 0,382 | 0,367 | 0,454 | 0,323 |
| Réf. département × culture (CdC) | 0,364 | 0,407 | 0,367 ¹ | 0,454 ¹ | 0,347 |
| Ridge | 0,260 | 0,266 | 0,260 | **0,336** | non évalué |
| LightGBM q50 | **0,251** | **0,194** | 0,257 | 0,370 | non évalué |
| GRU q50 | non évalué | 0,220 | **0,255** | 0,351 ² | **0,206** ³ |

² **Ajout du 05/11/2026 (consigne 29)** : le GRU sur ST a été évalué après ce tableau (D-49, calibration US17). Sa ligne, restée « non évalué » dans `US16_comparaison.csv`, a été complétée par `scripts/completer_comparaison_gru_st.py` à partir des 361 prédictions brutes de `US17_predictions_calibrees.csv`, avec la même fonction `metriques` (contrôle : les prédictions US17 du GRU sur S retrouvent les lignes US16 à 0,00005 près). RMSE 0,3514 (égal à `US17_choix_modele.json`), couverture brute 68 %. Le GRU sur R reste non évalué (D-49). Le gain sur la référence (`US16_gain_reference.csv`) n'a pas été recalculé pour le GRU sur ST.

³ **T (2025), évaluée une seule fois le 06/11/2026** (`T_resultats.md`) : 367 observations, paquets entraînés sur 2022-2024, GRU « tout » (D-52). Couverture calibrée 0,8065 (brute 0,7629). Gain sur la référence département × culture : 40,6 % [35,5 ; 45,5]. Ridge et LightGBM ne sont pas évalués sur T (non déclarés avant T).

¹ Sous S et ST, le département testé n'est jamais dans l'apprentissage : la référence département × culture se replie à 100 % sur la moyenne de la culture. Son score y est donc **identique** à celui de la référence par culture et **n'apporte aucune information**.

Les autres métriques sont dans le CSV : MAE, R², MET-02, pinball q10, q50 et q90, couverture brute et largeur de [q10 ; q90]. Couverture brute à 80 % : LightGBM 70 % (R), 77 % (D), 72 % (S), 58 % (ST) ; GRU 73 % (D), 74 % (S). Ces intervalles sont non calibrés : la calibration relève d'US17.

## MET-02 — erreur relative par culture (RMSE relatif = RMSE / rendement moyen, en %)

Le MAPE est aussi dans le CSV. Il est calculé sur les rendements observés > 0 : la ligne au rendement nul (D-22) en est exclue et comptée (`mape_n_exclues`).

| Protocole | Culture | Réf. culture | Réf. dép. × culture | Ridge | LightGBM | GRU |
|---|---|---|---|---|---|---|
| S | Arachide | 28,7 | 28,7 | 19,2 | 19,7 | 17,6 |
| S | Maïs | 32,5 | 32,5 | 23,7 | 23,8 | 24,7 |
| S | Mil | 29,5 | 29,5 | 20,8 | 18,4 | 18,0 |
| S | Niébé | 25,2 | 25,2 | 22,5 | 17,9 | 20,0 |
| S | Sorgho | 28,2 | 28,2 | 18,9 | 19,0 | 19,0 |
| D | Arachide | 32,8 | 33,6 | 20,2 | 17,2 | 17,0 |
| D | Maïs | 41,4 | 43,8 | 30,3 | 19,2 | 23,6 |
| D | Mil | 40,5 | 42,1 | 26,2 | 21,4 | 23,6 |
| D | Niébé | 29,0 | 36,0 | 30,0 | 21,2 | 32,0 |
| D | Sorgho | 31,4 | 38,7 | 22,3 | 18,8 | 17,9 |

Les lignes R et ST sont dans `US16_comparaison.csv`. En RMSE absolu, le Maïs reste de loin la culture la moins bien prévue (0,34 à 0,79 t/ha selon le modèle et le protocole). En RMSE relatif, l'écart entre cultures est beaucoup plus faible.

## Gain sur les deux références (comparaison explicite, OS3 et TST-03)

Gain = 1 − RMSE_modèle / RMSE_référence, calculé sur les prédictions hors pli regroupées, **pour les deux références** :
- la référence par culture seule ;
- la référence département × culture du CdC.

L'intervalle à 95 % vient d'un rééchantillonnage **apparié par grappes** (2 000 tirages, graine 42) : une fois par parcelle, une fois par département (12). On ne rééchantillonne que les lignes de test, sans ré-entraînement, donc **sans fuite**. Limites : cet intervalle n'inclut pas la variabilité due au ré-entraînement ; avec 12 départements seulement, l'intervalle par département est lui-même approximatif. Les deux références figurent dans `US16_gain_reference.csv` (colonne `reference`), avec les deux types de grappes.

Intervalles par parcelle, au format « gain sur la culture seule / gain sur département × culture » :

| Protocole | Ridge | LightGBM | GRU |
|---|---|---|---|
| R | 28,8 % [25,1 ; 32,6] / 28,6 % [24,6 ; 32,6] | 31,1 % [26,6 ; 36,0] / 31,0 % [26,2 ; 36,2] | — |
| D | **30,4 % [25,0 ; 35,6]** / 34,5 % [28,9 ; 39,4] | **49,2 % [44,3 ; 53,9]** / 52,3 % [47,4 ; 56,7] | **42,5 % [37,9 ; 46,9]** / 46,0 % [40,9 ; 50,1] |
| S | 29,1 % [25,6 ; 32,9] (identiques ¹) | 30,0 % [25,1 ; 35,3] (identiques ¹) | 30,4 % [25,9 ; 34,8] (identiques ¹) |
| ST | 26,1 % [21,1 ; 30,6] (identiques ¹) | 18,5 % [13,4 ; 23,4] (identiques ¹) | — |

¹ Sous S et ST, la référence département × culture se replie à 100 % sur la culture : les deux gains sont égaux.

**Sous D, le gain calculé sur la référence département × culture est flatté.** Cette référence y est moins bonne que la culture seule (RMSE 0,407 contre 0,382), si bien que battre la première est plus facile. Sous D, la référence **la plus dure** est la culture seule : ce sont les chiffres en gras qu'il faut retenir. Sous R, les deux références sont presque égales.

La cible OS3, gain ≥ 25 % (lecture D-05), porte sur **2025**. Ces chiffres ne la prouvent pas : ils indiquent seulement que, hors ST pour LightGBM, les estimations ponctuelles la dépassent, même sur la référence la plus dure.

## MET-06 — agrégats de production : médiane sommée ou estimateur de moyenne (S et D)

On compare l'erreur sur la production totale de toutes les coopératives × campagnes (en %), puis l'erreur absolue moyenne par (coopérative, campagne).

| Protocole | Modèle | Estimateur | Erreur totale | Erreur abs. moyenne par coop. |
|---|---|---|---|---|
| S | Ridge | moyenne (perte quadratique) | −0,0 % | 8,8 % |
| S | LightGBM | médiane sommée (q50) | −3,6 % | 8,2 % |
| S | LightGBM | (q10+q50+q90)/3 | −2,4 % | 8,0 % |
| S | GRU | médiane sommée (q50) | −3,2 % | 8,2 % |
| S | GRU | (q10+q50+q90)/3 | −0,8 % | 8,1 % |
| D | Ridge | moyenne | +10,1 % | 12,8 % |
| D | LightGBM | médiane sommée (q50) | +2,9 % | 6,9 % |
| D | LightGBM | (q10+q50+q90)/3 | +6,9 % | 9,3 % |
| D | GRU | médiane sommée (q50) | +2,1 % | 9,5 % |
| D | GRU | (q10+q50+q90)/3 | +4,2 % | 9,2 % |

**Pourquoi on n'additionne pas des médianes** : l'espérance d'une somme est la somme des espérances, mais la médiane d'une somme n'est pas la somme des médianes. Quand la distribution du rendement est asymétrique, l'écart entre médiane et moyenne se répète sur des centaines de parcelles au lieu de se compenser, ce qui biaise le total.

**Constat sur S seulement** (aucun choix sur T) : un estimateur de moyenne réduit le biais du total, Ridge davantage que la moyenne des trois quantiles. Celle-ci n'est qu'une approximation à trois points, sans garantie. L'erreur par coopérative change peu (8,0 à 8,8 %). Sur D, l'année sèche, l'ordre s'inverse : le biais vient surtout de l'année, pas de l'estimateur. **La décision revient à Saliou avant US21.**

## VAL-05 — décades 1 à 7 contre série complète (RÉTROSPECTIF : informations futures)

Ridge et LightGBM « tout » sont aussi évalués sur `jeu_retrospectif.csv` : NDVI des 12 décades et climat de saison (liste `retro_complet`). Ce n'est **pas** une prévision ; on mesure ce que coûte le fait de prévoir à d7.

| Protocole | Ridge d7 → complet | LightGBM d7 → complet |
|---|---|---|
| R | 0,260 → 0,226 (−13 %) | 0,251 → 0,238 (−5 %) |
| D | 0,266 → 0,229 (−14 %) | 0,194 → 0,161 (−17 %) |
| S | 0,260 → 0,229 (−12 %) | 0,257 → 0,237 (−8 %) |
| ST | 0,336 → 0,283 (−16 %) | 0,370 → 0,349 (−6 %) |

Ces runs sont journalisés dans MLflow (tag `story = US16`, `exigence = VAL-05`). Limite : le GRU n'est pas évalué sur la série complète, ce qui demanderait une séquence de 12 décades.

## Interprétation (5 lignes)

1. Tous les modèles battent nettement les deux références, de 18 à 52 % en RMSE (de 18 à 49 % sur la référence la plus dure). Les intervalles par grappes restent tous au-dessus de 13 %.
2. Sur S et R, Ridge, LightGBM et GRU sont à égalité dans la marge d'incertitude (0,255 à 0,260 t/ha) : aucun « meilleur modèle » ne se dégage hors de l'année sèche.
3. Sur l'année sèche (D), LightGBM est le meilleur (0,194). Sur ST, c'est Ridge (0,336), où LightGBM recule à 0,370 : le modèle non linéaire généralise moins bien à une zone et une année inconnues.
4. La référence département × culture n'est informative que sur R et D. Sur D, elle est même moins bonne que la moyenne par culture (0,407 contre 0,382).
5. Prévoir à d7 coûte 5 à 17 % de RMSE par rapport à la série complète ; additionner les q50 biaise la production totale d'environ −3 % sur S.
