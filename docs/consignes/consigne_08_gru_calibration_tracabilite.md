# Consigne 08 — corrections de plan, préenregistrement de la calibration, correspondance Jira, puis GRU (US15)

> Écrite par la session « vérification » le 27/10/2026, après les 5 réponses de Saliou au rapport 07. Lis tout avant d'agir. Sorties réelles dans le rapport, pas de résumé inventé. Fins de ligne LF.

## 0. Règles qui ne changent pas
- Aucun `--force`, aucun `--no-verify`. Un commit seulement si ce contrôle Docker est vert, chaîné avec `&&`, SANS pipe :
  `docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'`
- Le manifeste `docs/protocoles/partitions.csv` reste IDENTIQUE (SHA a01ff80a…2058).
- 2025 (protocole T) n'est PAS utilisé : ni pour régler, ni pour choisir, ni pour regarder un score.
- Rien d'inventé. Un point ambigu va dans « Questions pour Saliou », avec l'option la plus prudente prise en attendant.

## 1. Étape A — push de US14 (autorisation explicite de Saliou, le 27/10)
`git status -sb` (propre), puis `git push -u origin US14-lightgbm-quantiles`. Montre la sortie réelle, puis `git fetch origin` et `git log origin/US14-lightgbm-quantiles..HEAD --oneline` (vide). Aucune pull request, aucun autre push.

## 2. Étape B — branche et préfixe de commit
- `git checkout -b AGRO-29-US15-gru` à partir de US14.
- À partir de maintenant, chaque commit commence par la clé Jira et l'US : `AGRO-29 US15: ...` (SCR-07 : « commit lié au ticket »). L'historique existant (préfixe `US<xx>`) n'est PAS réécrit.
- Crée `docs/jira_correspondance.md` avec la table ci-dessous (clé Jira de chaque story, relevée dans le tableau de Saliou) et une phrase expliquant que les commits antérieurs au 27/10 portent seulement `US<xx>`. Les sous-tâches ont des clés AGRO-54 et suivantes ; ne les liste pas.

| US | Clé | US | Clé | US | Clé | US | Clé |
|---|---|---|---|---|---|---|---|
| US01 | AGRO-14 | US12 | AGRO-26 | US21 | AGRO-35 | US30 | AGRO-43 |
| US02 | AGRO-15 | US13 | AGRO-27 | US22 | AGRO-36 | US31 | AGRO-44 |
| US03 | AGRO-16 | US14 | AGRO-28 | US23 | AGRO-33 | US40 | AGRO-45 |
| US04 | AGRO-17 | US15 | AGRO-29 | US24 | AGRO-37 | US41 | AGRO-46 |
| US05 | AGRO-18 | US16 | AGRO-30 | US25 | AGRO-38 | US42 | AGRO-47 |
| US06 | AGRO-19 | US17 | AGRO-31 | US26 | AGRO-39 | US43 | AGRO-48 |
| US07 | AGRO-20 | US18 | AGRO-32 | US27 | AGRO-40 | US44 | AGRO-49 |
| US08 | AGRO-21 | US19 | AGRO-34 | US28 | AGRO-41 | US45 | AGRO-50 |
| US09 | AGRO-22 | US20 | AGRO-23 | US29 | AGRO-42 | US46 | AGRO-51 |
| US10 | AGRO-24 | US11 | AGRO-25 | US47 | AGRO-52 | US48 | AGRO-53 |

## 3. Étape C — corrections de plan (décisions de Saliou du 27/10)
Commit séparé `AGRO-29 US15: corrections du plan` (ou `AGRO-30` si tu préfères, mais une seule clé par commit).
1. **GRU non sacrifiable** (D-46) : dans `docs/plan_calendrier_09-11.md`, remplace la phrase de la ligne 28 (« le GRU (US15) et l'ablation (US19) sont les premières à sacrifier ») par : le GRU minimal (MOD-04 et EF-11, P1) et l'ablation (INC-03, P1) ne sont PAS sacrifiables ; on sacrifie en premier les P2/P3 (carte US40, wolof US41, RAGAS US46, dérive US47), puis les bonus. Ajoute D-46 à `docs/decisions_et_ambiguities.md`.
2. **MET-06 dans US16** : ajoute la métrique « erreur sur la production totale par coopérative » (somme de `q50 × surface_ha` par coopérative sur les prédictions hors pli, comparée au total réel, en tonnes et en %) à la ligne US16 du calendrier. Aucun 2025.
3. **Calendrier réel** : propose, dans le même fichier, un tableau mis à jour avec l'avancement réel (US13 faite le 26/10, US14 faite le 27/10) et le reste du plan, marqué « À VALIDER PAR SALIOU ». Ne touche pas au flux B autrement que pour y signaler : (a) le démarrage du corpus RAG (US20) est avancé dès que possible ; (b) le choix du LLM (D-02) est en question : Saliou envisage Gemini par API, à valider avec l'enseignant ; consigne-le comme point ouvert, sans modifier D-02.
4. **R11** (D-47) : documente dans les limites (fichier de décisions et `docs/technique.md` si pertinent) que R11 complète des attributs constants de sol à partir d'une autre campagne de la même parcelle, 2025 comprise, pour 55 lignes de 2022-2024 (mesure de la session). Décision : acceptée et documentée, car ce sont des constantes de parcelle sans lien avec le rendement ; à revoir seulement s'il reste du temps. Ne change PAS le nettoyage.
5. **D-45 et Ridge** : consigne dans les résultats US14, si ce n'est pas déjà fait, que le retrait de `decade_max_d7` coûte environ 5 % de RMSE à Ridge (S « ndvi_seul » : 0,272 → 0,285) et que la règle préenregistrée est conservée pour tous les modèles.

## 4. Étape D — préenregistrement de la calibration conforme (AVANT tout code d'US17)
Crée `docs/protocoles/preenregistrement_calibration.md` et ajoute son SHA-256 à `docs/protocoles/addendum_empreintes.md` (sans modifier `preenregistrement.md`). Contenu à fixer, sans le rouvrir ensuite :
- Méthode : CQR (régression quantile conforme). Pour chaque observation de calibration, score = max(q10 − y, y − q90). Pour le niveau 80 %, la correction Q est le quantile d'ordre ⌈(n+1)·0,8⌉/n des scores ; intervalle final = [q10 − Q ; q90 + Q], puis bornage à 0.
- Données de calibration : UNIQUEMENT des prédictions hors pli issues des plis internes d'apprentissage du pli évalué (`plis_de_reglage` restreints à l'apprentissage), jamais le test évalué, jamais 2025 ; pour D, 2023 exclue. Précise comment les q10/q90 de calibration sont obtenus (modèle réajusté pli par pli à l'intérieur de l'apprentissage).
- Rapport : couverture réalisée et largeur moyenne par protocole (S, R, ST, D) et par culture, avec la couverture brute d'US14 en regard. La cible 80 % ne se règle pas sur le test ; on rapporte l'écart tel quel.
- Si un point ne peut pas être décidé proprement, consigne-le dans « Questions pour Saliou » au lieu de trancher.
Commit séparé `AGRO-31 US17: préenregistrement de la calibration conforme`. N'écris aucun code de calibration dans cette consigne.

## 5. Étape E — US15 : GRU minimal (P1, MOD-04)
- Modèle : GRU compact, **2 couches au plus**, sur la série NDVI des décades 1 à 7 + les variables statiques de la configuration « tout » (sans `ndvi_max_d7`, sans `decade_max_d7` : D-45), PyTorch **CPU**, graine fixe, `torch.use_deterministic_algorithms` si possible.
- Sorties : q10, q50, q90 avec la perte pinball (même interface que LightGBM), puis bornage à 0 et non-croisement (`borner_et_ordonner`).
- **Pas de fuite par la série** : la série d'entrée est celle tronquée à d7 AVANT interpolation et lissage (comme dans `features.py`). Réutilise le code existant ; s'il n'y a pas de fonction qui renvoie la séquence, crée-la en réutilisant la même troncature et teste (`test_fuite`) que la valeur de chaque décade ne change pas quand on retire les décades 8 à 12 des données.
- Même médiane d'engrais par culture, mêmes pipelines d'imputation et de standardisation apprises sur l'apprentissage du pli. Les entrées statiques catégorielles sont encodées comme pour Ridge.
- **Protocoles : S et D seulement** (décision de Saliou, pour tenir sur un PC portable sans GPU). Une petite grille (par ex. taille cachée {8, 16}, 1 ou 2 couches, `learning_rate` {0,003 ; 0,01}), réglée sur la pinball INTERNE ; arrêt anticipé uniquement à l'intérieur de l'apprentissage. Limite : si une exécution complète dépasse environ 40 minutes, arrête-toi, réduis la grille et dis-le dans le rapport au lieu de forcer.
- Métriques et journalisation MLflow identiques à US14 (RMSE, MAE, R² sur q50 ; pinball ; couverture brute ; largeur), tag `story = US15`. Compare à LightGBM et Ridge sur les mêmes lignes de test.
- Tests : forme des tenseurs, reproductibilité (même graine, mêmes scores), refus de 2025, apprentissage seul pour les statistiques, non-fuite par la troncature, bornage et non-croisement. La couverture de tests ne baisse pas ; si `torch` n'est pas déjà dans l'image Docker, ajoute-le proprement (fichier `requirements`) et note la taille.
- Résultats : `docs/resultats/US15_gru.md` avec 5 lignes d'interprétation honnêtes. Ne conclus pas que le GRU « vaut » plus qu'il ne montre : s'il ne bat pas LightGBM, écris-le.

## 6. Étape F — MET-06 (préparation de US16)
Implémente `erreur_production_cooperative` (fonction pure, testée sur un cas calculé à la main) et applique-la aux prédictions hors pli de S et D pour Ridge, LightGBM et GRU. Ajoute le résultat à `docs/resultats/` (US16 partielle). N'en conclus rien sur 2025.

## 7. Étape G — mise à jour de la matrice de conformité
Mets à jour `docs/matrice_conformite.csv` avec les preuves réellement produites (fichier, test ou décision) : EF-10 à EF-14, MOD-01 à MOD-04, VAL-*, MET-01 à MET-06 lorsque la preuve existe. N'écris « réalisé » que si une preuve vérifiable existe dans le dépôt ; sinon « partiel » ou « à réaliser ». Garde la structure du fichier (aucune colonne ajoutée sans le dire). Commit séparé.

## 8. Esprit critique (demande explicite de Saliou, comme en consigne 07)
Ajoute dans le rapport une section « Observations et questions » : 5 points au plus, les plus graves d'abord, chacun avec le constat (fichier ou ligne), pourquoi c'est un problème, et une option recommandée. Cherche en particulier : des fuites possibles dans le GRU, des exigences P1 sans preuve, des contradictions entre le calendrier, la matrice et le cahier des charges, et les risques de calendrier pour le rendu du 09/11. Tu proposes, tu ne décides pas ; ne touche ni au manifeste ni à la règle sur 2025 ; pas de nouvelle fonctionnalité non demandée.

## 9. Commits et fin
Plusieurs petits commits, préfixe `AGRO-<n> US<xx>: ...`. Aucun push de la branche `AGRO-29-US15-gru`. À la fin : `git status -sb`, `git log --oneline -15`, contrôle Docker complet, rapport dans `docs/consignes/rapport_consigne_08.md`, puis arrête-toi.
