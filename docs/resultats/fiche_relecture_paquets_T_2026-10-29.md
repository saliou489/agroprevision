# Fiche de relecture des paquets pour l'évaluation unique (D-57)

> Produite le 2026-10-29 12:18 UTC par `python scripts/verifier_paquets_T.py`, commit `f44608e`. **Lecture seule** : aucune donnée lue, aucun modèle chargé, `evaluer_T_unique.py` non lancé.

**Verdict : TOUT EST CONFORME.** À relire par Saliou juste avant de donner l'ordre de l'évaluation unique.

## Paquet gru-tout-2022-2024-8334c7d

| Vérification | Résultat | Détail |
|---|---|---|
| métadonnées commitées et inchangées | oui | docs/modeles/gru-tout-2022-2024-8334c7d.json |
| copie locale des métadonnées identique | oui | présente |
| empreinte du paquet (octets, sans chargement) | oui | be4c82077790a285… attendu be4c82077790a285… |
| modèle et configuration déclarés | oui | gru « tout », version gru-tout-2022-2024-8334c7d |
| variables = déclaration de la configuration | oui | 42 variables |
| années d'entraînement 2022 à 2024 | oui | [2022, 2023, 2024], jusqu_a_annee = None |
| 2025 absente | oui | aucune trace de 2025 dans les années ni les paramètres |
| manifeste de l'entraînement = préenregistré | oui | empreinte notée à l'entraînement |

## Paquet gru-sans_parcelle-2022-2024-8334c7d

| Vérification | Résultat | Détail |
|---|---|---|
| métadonnées commitées et inchangées | oui | docs/modeles/gru-sans_parcelle-2022-2024-8334c7d.json |
| copie locale des métadonnées identique | oui | présente |
| empreinte du paquet (octets, sans chargement) | oui | 73311898507d0274… attendu 73311898507d0274… |
| modèle et configuration déclarés | oui | gru « sans_parcelle », version gru-sans_parcelle-2022-2024-8334c7d |
| variables = déclaration de la configuration | oui | 33 variables |
| années d'entraînement 2022 à 2024 | oui | [2022, 2023, 2024], jusqu_a_annee = None |
| 2025 absente | oui | aucune trace de 2025 dans les années ni les paramètres |
| manifeste de l'entraînement = préenregistré | oui | empreinte notée à l'entraînement |

## Dépôt, marqueur et préenregistrements

| Vérification | Résultat | Détail |
|---|---|---|
| arbre Git propre (fichiers suivis) | oui | aucune modification |
| T jamais évalué (marqueur absent) | oui | docs/protocoles/T_deja_evalue.txt |
| empreinte de partitions.csv | oui | a01ff80a5ef15edf… |
| empreinte de preenregistrement_calibration.md | oui | 0d837e12bbfef13f… |
| empreinte de preenregistrement_choix_modele.md | oui | fdefa30920695ff6… |
| empreinte de preenregistrement_ablation.md | oui | b3a2ed8e914c8663… |
| empreinte de preenregistrement_variante_sans_parcelle.md | oui | 8addda1d577b139a… |
| preenregistrement.md identique à sa version commitée | oui | aucune empreinte consignée ; dernier commit qui le touche : c627504 2026-10-25 |
