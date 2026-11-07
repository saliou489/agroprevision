# Propositions de verdict pour les 7 exigences qui attendaient T (consigne 32) — validées le 07/11

> **Validées le 07/11 par Saliou** (consignes 34 et 35) et reportées dans `docs/matrice_conformite.csv` ; EF-11 reste partielle. Le texte ci-dessous est celui de la proposition (consigne 32), non réécrit.
> Valeurs recopiées de `docs/resultats/T_resultats.md`. T évaluée une seule fois le 06/11/2026 ; 2025 n'a pas été relue pour ce document.

| Exigence | Critère exact (matrice) | Valeur mesurée sur T | Seuil | Verdict PROPOSÉ | Ce qui manque |
|---|---|---|---|---|---|
| EF-11 | 4 modèles entraînés et évalués sur les mêmes partitions ; runs dans MLflow | GRU « tout » : RMSE 0,2063 ; GRU « sans parcelle » : 0,2043 ; références : 0,3233 et 0,3471. Exécution MLflow `evaluation-unique-T` | 4 modèles sur les mêmes partitions | conforme avec réserve | Ridge et LightGBM non évalués sur T (non déclarés) : les 4 familles sont comparées sur S, D, ST, pas sur T |
| EF-13 | Chaque prévision expose médiane, borne basse, borne haute ; couverture mesurée sur 2025 (cible 76-84 %, voir MET-05) | couverture 0,8065 | 76 à 84 % | conforme | rien pour ce critère |
| MOD-01 | Référence calculée pour chaque protocole ; règle de repli documentée quand la cellule est vide | référence département × culture : RMSE 0,3471 ; culture : 0,3233 | référence calculée sur T | conforme | taux de repli sur T non rapporté par le script |
| VAL-01 | Manifeste préenregistré : 0 ligne 2025 dans apprentissage, réglage ou calibration ; test 2025 exécuté une seule fois | une seule exécution (marqueur « termine »), 367 observations, paquets entraînés sur 2022-2024 | une seule exécution | conforme | rien pour ce critère |
| MET-05 | Valeur présente dans le tableau comparatif et dans MLflow (cible 76 à 84 %) | 80,65 % (brute 76,29 %) | 76 à 84 % | conforme | `US16_comparaison.csv` marque encore la ligne GRU × T « scellé » ; la valeur est dans `T_resultats.md` et dans l'exécution MLflow |
| INC-01 | Couverture 2025 et par culture rapportées ; pinball loss rapportée | total 0,8065 ; Arachide 0,7986 ; Maïs 0,8077 ; Mil 0,8242 ; **Niébé 0,85** ; **Sorgho 0,75** ; pinball q10 0,0321, q50 0,0743, q90 0,0358 | couvertures rapportées ; cible 76 à 84 % | conforme avec limite | Niébé et Sorgho hors cible, 40 lignes chacun (une parcelle pèse 2,5 points) ; ST reste sous-couvert (0,734) |
| DEC-D03 | Manifeste présent ; tests de partition verts ; empreinte identique au moment de l'évaluation finale | empreinte `a01ff80a…2058` identique avant et après T | identique | conforme | rien pour ce critère |

## Non mesuré sur T

- **MET-06** (production totale par coopérative) : le script de T ne la calcule pas et T ne sera pas relue.
- **Biais** : non calculé par le script.
- **H3** (GRU contre gradient boosting) : LightGBM n'est pas évalué sur T.
- **Découpage par département** : non produit par le script.
