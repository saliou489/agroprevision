# Consigne 06 (C) — US13 : référence naïve + Ridge + MLflow

> Écrite par la session « vérification » le 26/10/2026. Lis tout avant d'agir. Sorties réelles dans le rapport, pas de résumé inventé.

## 0. Règles qui ne changent pas
- Aucun `--force`, aucun `--no-verify`. Aucun push sans demande explicite de Saliou.
- Un commit seulement si ce contrôle Docker est vert, chaîné avec `&&`, SANS pipe :
  `docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'`
- Le manifeste `docs/protocoles/partitions.csv` doit rester IDENTIQUE (SHA a01ff80a…2058). Ne le régénère pas.
- Rien d'inventé : si un point est ambigu, écris-le dans la section « Questions pour Saliou » du rapport et prends l'option la plus prudente.
- Le jeu 2025 (protocole T) n'est PAS utilisé dans cette consigne : ni pour régler, ni pour choisir, ni pour regarder les scores.

## 1. Mise en place
1. `git checkout main && git pull origin main`, puis `git checkout -b US13-reference-naive-ridge`.
2. Récupère sur cette branche le commit du rapport 05 : `git cherry-pick 53e84ca` (il n'existe que sur la branche locale `AGRO-12-nettoyage-unites`). S'il y a un conflit, arrête-toi et signale-le.
3. Ajoute `.vscode/` au `.gitignore` (commit séparé : `US01: ignorer .vscode/`).
4. Relis `src/agroprevision/{dataset.py,partitions.py,features.py}` et `config/variables_par_date.yaml` AVANT d'écrire du code. Utilise les fonctions existantes (`construire_jeu`, `ensembles_de_reglage`, `charger_liste_blanche`), n'en recrée pas.

## 2. Entrées du modèle (décisions déjà prises)
- Jeu : `data/features/jeu_d7.csv` (variables disponibles à la décade 7, sans fuite).
- `ndvi_max_d7` est EXCLU des entrées (quasi-doublon de `ndvi_d7`, décision US11). Il reste dans le CSV, pas dans les modèles.
- `decade_max_d7` : GARDÉE pour US13. Son retrait éventuel est décidé en US14 (jeu. 29/10) avec le critère préenregistré de `docs/plan_calendrier_09-11.md`, UNE seule fois, sur les plis S sans les lignes 2023, puis appliqué à tous les protocoles.
- `departement`, `region`, `cooperative` ne sont JAMAIS des variables du modèle (groupes de validation seulement).
- Variables climatiques saisonnières exclues à d7 (suffixe `_retro`) : ne les utilise pas.
- Lignes sans rendement exploitable : exclues de l'apprentissage et du scoring. Dis combien.
- Imputation et normalisation : DANS chaque pli, apprises sur l'entraînement uniquement (pipeline scikit-learn). Jamais sur le jeu entier.

## 3. Travail à faire
### 3.1 Références naïves (à battre)
- (a) moyenne du rendement d'entraînement ; (b) moyenne par culture (repli sur la moyenne globale si culture absente du pli). Calculées sur l'entraînement du pli seulement.

### 3.2 Ridge
- Modèle : `Ridge` scikit-learn dans un `Pipeline` (imputation + encodage des catégories + standardisation + Ridge).
- Réglage de `alpha` : grille simple (par ex. 0,01 à 100, échelle log), choisie sur les ensembles renvoyés par `ensembles_de_reglage`, jamais sur la fin de test du protocole évalué. Explique en une phrase le choix de la grille.
- Trois configurations d'ablation déjà dans `config/variables_par_date.yaml` : `ndvi_seul`, `climat_pratiques`, `tout`. Évalue les 3.

### 3.3 Évaluation
- Protocoles à évaluer : S, R, ST et D (pas T). Pour D, `ensembles_de_reglage` retire les lignes 2023 du réglage.
- Métriques : RMSE, MAE, R² (par pli puis moyenne ± écart-type), et RMSE par culture.
- Compare S vs R : si R est nettement meilleur que S, c'est le signe d'une fuite spatiale ; écris-le honnêtement dans le rapport.
- Si Ridge ne bat pas la référence naïve par culture, dis-le tel quel. Ne « répare » pas pour obtenir un meilleur chiffre.

### 3.4 MLflow
- Une expérience `agroprevision`, un run par (modèle, configuration, protocole). Journalise : paramètres, alpha retenu, métriques par pli, liste exacte des variables, SHA du manifeste, hash du commit git.
- Les runs vont dans `mlruns/` (déjà ignoré par git). Ne commite aucun run.

### 3.5 Tests
- Tests unitaires pour : références naïves (pli sans culture connue), absence de fuite (le scaler/imputeur ne voit que l'entraînement), reproductibilité (même graine = mêmes scores), refus d'utiliser 2025.
- La couverture ne doit pas baisser.

## 4. Fichiers attendus
- `src/agroprevision/models/` (ou module équivalent cohérent avec l'existant) + script `scripts/run_reference_ridge.py`.
- `docs/resultats/US13_reference_ridge.md` : tableau clair (protocole × modèle × configuration), avec 5 lignes d'interprétation honnête. Pas de graphique obligatoire.
- `docs/consignes/rapport_consigne_06.md` : ce qui a été fait, sorties réelles des commandes, questions pour Saliou.
- Mise à jour de `docs/decisions_et_ambiguities.md` si tu prends une décision.

## 5. Commits
Messages : `US13: ...`. Plusieurs petits commits (références, Ridge, MLflow, tests, résultats, rapport). Pas de push. À la fin : `git status -sb`, `git log --oneline -10`, contrôle Docker complet, puis arrête-toi.
