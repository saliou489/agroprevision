# Prêt pour l'évaluation T unique ? (consigne 26, 05/11/2026)

> Liste de ce qui doit être vrai **avant** l'ordre écrit de Saliou. Écrite à partir du code de `scripts/evaluer_T_unique.py` et de `scripts/verifier_paquets_T.py` (relus, non modifiés). **La commande n'a PAS été lancée.** Aucune donnée de 2025 n'a été lue.

## 1. Ce qui doit être vrai

| Condition | État au 05/11/2026 12:45 UTC | Preuve |
|---|---|---|
| Fiche des paquets « TOUT EST CONFORME », produite le jour même | **TOUT EST CONFORME** | `docs/resultats/fiche_relecture_paquets_T.md` (produite le 05/11/2026 12:45 UTC) |
| Paquets désignés : principal `gru-tout-2022-2024-8334c7d`, secondaire `gru-sans_parcelle-2022-2024-8334c7d` (D-57) | identiques au 29/10 (empreintes, métadonnées commitées) | même fiche, sections « Paquet … » |
| Manifeste `docs/protocoles/partitions.csv` identique (SHA-256 `a01ff80a…2f2058`) | oui | contrôle Docker (`preenregistrer_partitions.py --verifier`) et fiche |
| Déclaration `preenregistrement_variante_sans_parcelle.md` identique (SHA-256 `8addda1d…92b`) | oui | fiche, section dépôt |
| Préenregistrements (calibration, choix du modèle, ablation) identiques | oui | fiche, section dépôt |
| Marqueur `docs/protocoles/T_deja_evalue.txt` **absent** (T jamais évalué) | oui | fiche, section dépôt |
| Arbre Git propre (fichiers suivis) au moment de l'exécution | oui au moment de la fiche | fiche |
| Aucun changement depuis le 29/10 dans les données, protocoles, métadonnées des modèles, code de modélisation ou scripts de T | oui (`git log f44608e..HEAD` sur ces chemins : aucun commit) | section 3 |
| **Ordre écrit de Saliou** dans le message de lancement d'une consigne (consigne 27) | **NON, en attente** | — |

## 2. La commande qui serait lancée (NE PAS LANCER sans l'ordre écrit)

```sh
docker compose --profile dev run --rm --no-deps dev python scripts/evaluer_T_unique.py --evaluation-unique-confirmee-par-saliou \
    --principal artefacts/gru-tout-2022-2024-8334c7d --secondaire artefacts/gru-sans_parcelle-2022-2024-8334c7d
```

## 3. Ce que fait le script, dans l'ordre

1. **Refus** sans le drapeau `--evaluation-unique-confirmee-par-saliou`.
2. **Refus** si `docs/protocoles/T_deja_evalue.txt` existe, quel que soit son état (« commence » ou « termine ») : **aucune seconde exécution**, même après un échec ; une relance exige une décision écrite de Saliou dans `docs/decisions_et_ambiguities.md` AVANT de supprimer le fichier.
3. **Refus** si le manifeste ou la déclaration ont changé (empreintes ci-dessus), ou si l'un des deux paquets n'est pas désigné explicitement.
4. Vérifie chaque paquet (configuration, variables, années 2022 à 2024 seulement).
5. **Écrit le marqueur « commence »** (`T_deja_evalue.txt`, création exclusive) **avant** toute lecture de 2025.
6. Lit seulement alors le manifeste (ensemble T), `data/clean/ndvi_clean.csv` et `data/features/jeu_d7.csv` ; prédit 2025 avec les deux paquets ; ajuste les deux références (culture ; département × culture) sur 2022-2024.
7. Écrit `docs/resultats/T_evaluation_unique.json` et `docs/resultats/T_evaluation_unique_par_culture.csv`, enregistre une exécution MLflow « evaluation-unique-T » dans `mlruns/mlflow.db`.
8. **Écrit le marqueur « termine »**. Aucun choix de modèle n'est fait sur T (principal = GRU « tout », D-55).

## 4. Comparaison avec la fiche du 29/10

Ancienne fiche archivée : `docs/resultats/fiche_relecture_paquets_T_2026-10-29.md` (29/10 12:18 UTC, commit `f44608e`). Nouvelle fiche : `docs/resultats/fiche_relecture_paquets_T.md` (05/11 12:45 UTC, commit `5939b4e`). `diff` ligne à ligne : **seule la ligne de date et de commit diffère**. Identiques : noms des deux paquets, empreintes des octets des paquets, métadonnées commitées, copies locales, modèle et configuration, nombre de variables, années d'entraînement 2022 à 2024 (aucune trace de 2025), empreinte du manifeste notée à l'entraînement, empreintes des quatre préenregistrements, `preenregistrement.md` inchangé, marqueur T absent, arbre propre. Protocoles couverts : la fiche ne porte que sur les paquets de T (principal et secondaire) ; les protocoles S, D, R, ST ne sont pas concernés.

Changements depuis le 29/10 (104 commits) : **aucun** ne touche `data/`, `docs/protocoles/`, `docs/modeles/`, `src/agroprevision/{final,prevision,features,partitions,cleaning,dataset}.py`, `src/agroprevision/models/`, ni les deux scripts de T (`git log f44608e..HEAD -- <ces chemins>` vide). Ils portent sur l'API, l'interface, le RAG et la documentation.

`verifier_paquets_T.py` relu avant d'être lancé : il ne lit que les métadonnées, les octets des paquets (sans les charger), l'état Git, le marqueur et les empreintes ; **il ne lit aucune donnée, donc aucune étiquette de 2025**, et n'écrit que la fiche.

## 5. Ce qui reste avant l'ordre

- La décision et l'ordre écrit de Saliou (consigne 27).
- Relancer la fiche **le jour même** si un commit a eu lieu entre la fiche et l'ordre (elle vérifie l'arbre propre).
- Après T : rien ne se refait ; tout résultat sur 2025 est rapporté tel quel.
