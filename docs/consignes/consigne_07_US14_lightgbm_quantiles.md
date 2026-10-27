# Consigne 07 — push de US13, puis US14 : LightGBM en quantiles

> Écrite par la session « vérification » le 27/10/2026. Lis tout avant d'agir. Sorties réelles dans le rapport, pas de résumé inventé. Fins de ligne : LF (voir `.gitattributes`).

## 0. Règles qui ne changent pas
- Aucun `--force`, aucun `--no-verify`. Un commit seulement si ce contrôle Docker est vert, chaîné avec `&&`, SANS pipe :
  `docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'`
- Le manifeste `docs/protocoles/partitions.csv` reste IDENTIQUE (SHA a01ff80a…2058). Ne le régénère pas.
- 2025 (protocole T) n'est PAS utilisé : ni pour régler, ni pour choisir, ni pour regarder un score.
- Rien d'inventé. Un point ambigu va dans « Questions pour Saliou », avec l'option la plus prudente prise en attendant.

## 1. Étape A — pousser US13 (autorisation explicite de Saliou, le 27/10)
1. `git status -sb` (seul le fichier non suivi `consigne_07_…` est attendu ; ne le commite pas dans US13) puis `git push -u origin US13-reference-naive-ridge`. Montre la sortie réelle.
2. Ne pousse RIEN d'autre. N'ouvre pas de pull request : Saliou le fera.
3. `git fetch origin` puis `git log origin/US13-reference-naive-ridge..HEAD --oneline` doit être vide.

## 2. Étape B — branche US14
`git checkout -b US14-lightgbm-quantiles` (à partir de US13, qui n'est pas encore fusionnée). Relis `models/{evaluation,references,ridge}.py` et `scripts/run_reference_ridge.py` AVANT d'écrire du code : réutilise `evaluer`, `ensembles_de_reglage`, le garde-fou 2025, les métriques et la journalisation MLflow existants.

## 3. Décisions déjà prises (de Saliou, ne pas les rouvrir)
- D-44 validé : alpha / hyperparamètres réglés par validation croisée INTERNE, sur les plis de `ensembles_de_reglage` restreints à l'apprentissage du pli évalué. Pour D, 2023 est exclue du réglage.
- Engrais manquant : médiane PAR CULTURE, apprise sur l'apprentissage du pli seul (repli sur la médiane globale d'apprentissage si la culture est absente). Pas de culture × année : l'année de test n'existe pas dans l'apprentissage. Applique-la à Ridge ET à LightGBM, puis RELANCE Ridge pour comparer à armes égales (mêmes protocoles, mêmes configurations).
- Prédictions et quantiles bornés à 0 en sortie, pour tous les modèles et tous les quantiles, sans donnée de test. Garantis aussi la non-croisement des quantiles (q10 ≤ q50 ≤ q90, par tri).
- `ndvi_max_d7` hors des entrées. `departement`, `region`, `cooperative` jamais des variables. Pas de climat de saison à d7.
- Niébé : ne le signale dans aucun document de cadrage avant d'avoir les résultats de LightGBM ; consigne-les simplement dans les résultats.

## 4. Travail à faire
### 4.1 LightGBM quantiles
- Trois modèles `objective="quantile"` : alpha = 0,1 ; 0,5 ; 0,9 (médiane + intervalle à 80 %). Même jeu `data/features/jeu_d7.csv`, mêmes 3 configurations (`ndvi_seul`, `climat_pratiques`, `tout`), mêmes protocoles S, R, ST, D.
- Peu de données (~1 470 lignes) : arbres peu profonds, forte régularisation. Petite grille (par ex. `num_leaves` {4, 8, 16}, `learning_rate` {0,03, 0,1}, `n_estimators` ≤ 400, `min_child_samples` {10, 20, 40}), réglée sur la perte « pinball » INTERNE. L'arrêt anticipé, s'il est utilisé, se fait aussi à l'intérieur de l'apprentissage. Graine fixe ; même graine = mêmes scores.
- Explique en une phrase le choix de la grille.

### 4.2 Métriques (par protocole et configuration, moyenne ± écart-type des plis, et RMSE par culture)
- Sur la médiane (q50) : RMSE, MAE, R².
- Sur les quantiles : perte pinball (q10, q50, q90), couverture empirique de l'intervalle [q10 ; q90] (cible 80 %), largeur moyenne de l'intervalle.
- Ne « répare » pas la couverture ici : la calibration conforme est US17 (31/10). Rapporte la couverture brute telle quelle, honnêtement.
- Compare S à R : si R est nettement meilleur que S, c'est un signe de fuite spatiale (LightGBM mémorise mieux les zones que Ridge). Écris-le tel quel.

### 4.3 Critère préenregistré pour `decade_max_d7` (une seule décision)
Texte exact de `docs/plan_calendrier_09-11.md` (ligne jeu. 29/10) : retirée des modèles si, sur les plis S, son importance SHAP moyenne est inférieure à 2 % du total ET que sa suppression ne dégrade pas le RMSE sur S de plus de 1 % ; sinon conservée. La décision n'utilise jamais 2025.
- Calcule-la UNE fois, sur les plis S SANS les lignes 2023, avec le modèle q50 de la configuration `tout`. Applique ensuite la décision à tous les protocoles.
- Journalise-la dans `docs/decisions_et_ambiguities.md` (nouvelle décision D-45), avec les deux nombres qui la fondent.
- Si le critère ne peut pas être calculé proprement, ne devine pas : consigne-le dans « Questions pour Saliou ».

### 4.4 MLflow
Même expérience `agroprevision`, un run par (modèle, configuration, protocole). Journalise : paramètres retenus par pli, métriques, liste exacte des variables, SHA du manifeste, hash du commit, et les runs Ridge relancés avec la nouvelle imputation.

### 4.5 Tests
Tests unitaires pour : médiane par culture (culture absente de l'apprentissage ; apprise sur l'apprentissage seul), bornage à 0, non-croisement des quantiles, couverture et pinball sur un cas calculé à la main, réglage dans l'apprentissage jamais dans le test (tous les protocoles), refus de 2025, reproductibilité. La couverture de tests ne baisse pas.

## 5. Fichiers attendus
`src/agroprevision/models/lightgbm_quantile.py` (ou équivalent cohérent), `scripts/run_lightgbm_quantiles.py`, `docs/resultats/US14_lightgbm_quantiles.md` (tableau protocole × modèle × configuration, Ridge relancé inclus, et 5 lignes d'interprétation honnêtes), les CSV de métriques, `docs/consignes/rapport_consigne_07.md`, et la décision D-45.

## 6. Esprit critique : ce que Saliou attend de toi en plus (demande explicite)
Tu connais le dépôt mieux que personne. En plus de l'exécution, fais un point d'esprit critique et mets-le dans une section « Observations et questions » du rapport :
- Relis le plan (`docs/plan_de_developpement.md`, `docs/plan_calendrier_09-11.md`), la matrice de conformité et le cahier des charges. Signale tout ce qui est flou, contradictoire, non testable, ou qui te paraît risqué (technique, méthode, calendrier, exigences non couvertes).
- Pour chaque point : ce que tu as constaté (avec le fichier ou la ligne), pourquoi c'est un problème, et une option recommandée. Classe-les par gravité.
- Cherche activement les fuites de données possibles, y compris dans tes propres résultats US13 et US14.
- Limite : 5 points au plus par rapport, les plus graves d'abord. Ne bloque pas le travail pour un point non bloquant : prends l'option la plus prudente et signale-la.
- Tu proposes, tu ne décides pas : protocoles, manifeste, règle sur 2025 et décisions déjà prises restent hors de ta décision. Pas de refonte ni de nouvelle fonctionnalité non demandée.
- Une question est utile si Saliou peut y répondre en une phrase. Sinon, reformule-la.

## 7. Commits et fin
Messages `US14: ...`, plusieurs petits commits (imputation + Ridge relancé, LightGBM, métriques, critère D-45, tests, résultats, rapport). Aucun push de la branche US14. À la fin : `git status -sb`, `git log --oneline -12`, contrôle Docker complet, puis arrête-toi.
