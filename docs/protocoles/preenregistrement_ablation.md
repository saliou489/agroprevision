# Préenregistrement de l'étude d'ablation (US19, INC-03) — 27/10/2026

> Écrit et commité **avant tout calcul d'ablation** (consigne 11, étape D). Empreinte SHA-256 dans `addendum_empreintes.md`. Ce texte ne sera pas modifié après le calcul. Un écart éventuel sera écrit dans le rapport, sans réécriture de ce fichier.
> Ne sont pas modifiés : `preenregistrement.md`, `preenregistrement_calibration.md`, `preenregistrement_choix_modele.md` et `partitions.csv` (SHA `a01ff80a…2058`).

## 1. Exigence

- **CdC §7.4** : « Une étude d'ablation sur trois configurations suffit : NDVI seul, climat et pratiques seuls, tout ensemble. » Le backlog US19 demande les mêmes trois configurations, avec « le gain de chaque groupe chiffré ».
- La **consigne 11** demande, en plus, de retirer un groupe à la fois, dont obligatoirement « sans pratiques » (analyse de sensibilité de D-43).
- Les deux sont faits. Les trois configurations du CdC sont l'exigence ; les retraits d'un groupe sont un complément.

## 2. Groupes de variables (noms réels de `config/variables_par_date.yaml`, date d7)

| Groupe | Variables |
|---|---|
| `contexte` | culture (**toujours présente** : un maïs et un niébé n'ont pas la même échelle de rendement) |
| `ndvi` | ndvi_aire_d7, ndvi_pente_d1_d7, ndvi_pente_d5_d7, ndvi_d7, nb_decades_nuageuses_d1_7, couverture_nuageuse_moy_d1_7 ; pour le GRU, en plus, la séquence NDVI d1 à d7 (3 canaux par décade) |
| `parcelle` | variete, variete_manquant, latitude, longitude, surface_ha, type_sol, pH_sol, matiere_organique_pct, jour_semis |
| `pratiques` | engrais_kg_ha, engrais_kg_ha_manquant, semence_certifiee, irrigation, appui_technique |

- **Climat** : **aucune variable de climat n'existe à d7** (le climat de saison est interdit à d7, D-01). La configuration « climat et pratiques seuls » du CdC vaut donc, à d7, « culture + pratiques ». Cette configuration est déjà définie dans la liste blanche (`climat_pratiques`). L'écart avec l'intitulé du CdC sera écrit dans les résultats.
- Les colonnes documentaires `ndvi_max_d7` et `decade_max_d7` n'entrent dans aucune configuration (D-45).
- Les variables interdites (département, région, coopérative, identifiants, année) n'entrent dans aucune configuration.

## 3. Configurations

| Nom | Groupes | Origine |
|---|---|---|
| `tout` | contexte + ndvi + parcelle + pratiques | CdC (référence) |
| `ndvi_seul` | contexte + ndvi | CdC |
| `climat_pratiques` | contexte + pratiques (aucun climat à d7) | CdC |
| `sans_ndvi` | contexte + parcelle + pratiques | consigne 11 |
| `sans_parcelle` | contexte + ndvi + pratiques | consigne 11 |
| `sans_pratiques` | contexte + ndvi + parcelle | consigne 11, D-43 (obligatoire) |

**Retirer un groupe, c'est seulement retirer ses colonnes** : même code, même grille d'hyperparamètres réglée sur les plis internes (D-44), même graine, même calibration. Un test le vérifie.

## 4. Modèles

- **LightGBM quantile** : les 6 configurations.
- **GRU** : `tout`, `ndvi_seul`, `sans_parcelle`, `sans_pratiques`. Pour `sans_ndvi` et `climat_pratiques`, le GRU **n'est pas applicable** : sans séquence NDVI, il n'y a plus rien à traiter par la couche récurrente. Ces cases sont notées « non applicable » ; elles ne sont pas remplacées par un autre modèle.
- **`tout`** : les prédictions d'US17 sont reprises telles quelles (`docs/resultats/US17_predictions_calibrees.csv`). Elles viennent du même code et de la même graine ; US17 a vérifié qu'elles reproduisaient US14 à US16.

## 5. Protocoles

- **S** (6 plis par département) et **D** (2022 + 2024 → 2023) : obligatoires.
- **ST** : seulement si la durée **mesurée** de S et D (toutes configurations) reste sous 35 minutes. Sinon, ST n'est pas fait, et c'est écrit.
- **T (2025) n'est jamais utilisé** : le code le refuse.

## 6. Métriques

- **RMSE hors pli regroupé** (t/ha), sur toutes les lignes de test du protocole.
- **Couverture calibrée** de [q10 ; q90] et **largeur moyenne** calibrée. La CQR est appliquée exactement selon `preenregistrement_calibration.md`.
- RMSE par culture : à titre d'information.

## 7. Règle de lecture (fixée avant le calcul)

1. **Différence relative au modèle complet** : Δ = RMSE_config / RMSE_tout − 1, en %. Elle est calculée sur les mêmes lignes de test, par modèle et par protocole. Un Δ positif signifie que la configuration fait moins bien que `tout`, donc que les groupes retirés apportent de l'information.
2. **Incertitude** : intervalle à 95 % de Δ par bootstrap apparié par grappes de **parcelles** (2 000 tirages, graine 42 ; `gain_relatif_bootstrap` d'US16). Le modèle n'est pas ré-entraîné : seule la variabilité due aux lignes de test est mesurée.
3. **Lecture** :
   - « apport net du (des) groupe(s) retiré(s) » si Δ > 0 et que l'intervalle exclut 0 ;
   - « effet non distinguable » si l'intervalle contient 0 ;
   - « le retrait améliore » si Δ < 0 et que l'intervalle exclut 0.
   Une ablation qui ne change presque rien est rapportée telle quelle.
4. **Gain d'un groupe (exigence US19)** : pour chaque groupe, c'est le Δ de sa configuration « sans ». Pour les configurations du CdC, c'est le Δ de `ndvi_seul` (apport de parcelle + pratiques) et celui de `climat_pratiques` (apport de ndvi + parcelle).
5. **Couverture et largeur** : rapportées de façon descriptive, sans règle de décision.
6. **Aucune décision de modélisation n'est tirée de l'ablation** : on ne retire pas de variables du modèle retenu après coup. Elle est descriptive (L4) et sert d'analyse de sensibilité pour D-43.

## 8. Journalisation et durée

MLflow : un run par (modèle, configuration, protocole), avec le tag `story = US19`. Résultats dans `docs/resultats/US19_ablation.md` et `US19_ablation.csv`. Si la durée totale dépasse environ 60 minutes, le périmètre est réduit dans cet ordre : ST d'abord, puis les configurations du GRU hors `sans_pratiques`. La réduction est écrite.
