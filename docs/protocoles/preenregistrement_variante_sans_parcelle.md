# Déclaration de la variante « sans parcelle » pour l'évaluation unique sur T — 28/10/2026

> Écrite et commitée **avant tout script qui touche T** (consigne 12, étape B ; décision D-55 de Saliou). Empreinte SHA-256 dans `addendum_empreintes.md`. Ce texte ne sera pas modifié après l'évaluation.
> Ne sont pas modifiés : `preenregistrement.md`, `preenregistrement_calibration.md`, `preenregistrement_choix_modele.md`, `preenregistrement_ablation.md` et `partitions.csv` (SHA `a01ff80a…2058`).

## 1. Origine

L'ablation (US19, `docs/resultats/US19_ablation.md`) montre que retirer le groupe « parcelle » améliore :
- LightGBM sous D (−7,5 %, IC 95 % [−13,1 ; −1,9]) et sous ST (−8,6 %, [−11,7 ; −5,1]) ;
- le GRU sous D (−4,5 %, [−7,5 ; −1,4]).

Sous S, l'effet n'est pas distinguable. D n'est qu'**une seule année sèche** (378 lignes) : **ce n'est pas une preuve**. Le préenregistrement de l'ablation (§7.6) interdit d'en tirer une décision après coup ; cette variante est donc **déclarée**, pas choisie.

## 2. Ce que produira l'évaluation unique sur T (2022-2024 → 2025), dans une seule exécution

| Rôle | Modèle | Variables |
|---|---|---|
| **Principal** | GRU | configuration « tout » (D-52, D-53) |
| **Secondaire** | GRU | « tout » privée du groupe `parcelle`, défini **exactement** comme dans `preenregistrement_ablation.md` §2 (variete, variete_manquant, latitude, longitude, surface_ha, type_sol, pH_sol, matiere_organique_pct, jour_semis) ; code `dataset.variables_sans(config, "d7", "parcelle")` |
| Référence | moyenne par culture | — |
| Référence | moyenne par département × culture (repli compté sur la culture) | — |

- **Hyperparamètres** : le secondaire suit la **même procédure** que le principal. Même grille (`GRILLE_GRU`), mêmes plis internes (plis départementaux de S restreints à l'apprentissage 2022-2024), même graine. Le choix se fait par le réglage interne **sur ses propres variables**, comme dans l'ablation (US19) qui a produit le constat. Ce point est signalé à Saliou dans le rapport de la consigne 12 ; il est appliqué en attendant.
- **Calibration** : la CQR s'applique à chacun des deux GRU selon `preenregistrement_calibration.md`, sans changement. Les plis internes servent au réglage, et 2025 n'y entre jamais.
- **Métriques rapportées pour chacun** : RMSE, MAE, R² et MET-02 (RMSE relatif, MAPE) ; couverture et largeur de l'intervalle calibré ; résultats par culture ; gain relatif sur les deux références.

## 3. Règles

1. **Aucun choix ne se fait sur T.** Le modèle principal reste le GRU « tout », quoi que montre le secondaire.
2. Les deux résultats sont **rapportés tous les deux**, avec la même mise en forme, dans le rapport scientifique (L4). Si le secondaire fait mieux, c'est rapporté comme une **limite** du choix préenregistré, pas comme un résultat à retenir.
3. T est exécuté **une seule fois**. Le script refuse de tourner sans confirmation explicite, et refuse de tourner une seconde fois (`scripts/evaluer_T_unique.py`, consigne 12, étape E ; il n'est pas exécuté dans cette consigne).
4. Aucun autre modèle, aucune autre configuration et aucun autre hyperparamètre n'est évalué sur T.
