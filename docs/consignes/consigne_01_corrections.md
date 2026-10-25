# Consigne 01 — Corrections issues de la relecture (à appliquer par Claude Code)

Rédigée le 25/10/2026 par la session de relecture (Sonnet 5.5), après lecture du dépôt, exécution des 63 tests et du `--verifier` des partitions.
Tu es la session qui CODE. La session de relecture VÉRIFIERA ensuite chaque point avec des commandes. Écris seulement ce que tu as réellement exécuté.

## 0. Règles impératives
1. Travaille uniquement dans ce dépôt (`Semestre 5\agroprevision`). Ne touche pas à `Projet-2` ni à `AgroPrévision\` (copies de travail de l'autre session), sauf pour LIRE (tâche B).
2. **AUCUN `git push`, aucune publication distante** (décision D-25 : la visibilité du dépôt n'est pas encore vérifiée par Saliou). Ne crée PAS `docs/PUBLICATION_AUTORISEE` : seul Saliou peut le faire.
3. Un commit LOCAL par tâche, message `US<xx>: <ce qui change>` (pas de « AGRO-xx » ; les vraies clés Jira viendront plus tard, D-26). N'amende ni ne réécris AUCUN commit existant.
4. Ne supprime rien au hasard, ne lis ni n'affiche jamais le contenu de `.env` (une seule ligne de commentaire est à corriger, tâche A9).
5. Ne modifie pas `docs/protocoles/partitions.csv` ni `docs/protocoles/preenregistrement.md` : `python scripts/preenregistrer_partitions.py --verifier` doit continuer à répondre IDENTIQUE.
6. Doute ou ambiguïté : ne devine pas. Écris la question dans la section « Questions pour Saliou » du rapport et continue ce qui n'en dépend pas.
7. Pas de nouveau document long : l'audit est figé. Seuls les addenda demandés ci-dessous sont autorisés.
8. Les 63 tests existants doivent rester verts après CHAQUE tâche (`python -m pytest -q`).

## A. Corrections

### A1. Recaler le plan sur les vraies dates de Saliou  (priorité 1)
Problème : `docs/plan_de_developpement.md` utilise les dates du CdC (sprint 1 : 16-20 nov., sprint 3 : 30 nov.-3 déc.). Les dates réelles de Saliou : développement fini le **06/11/2026**, rapport et PowerPoint les 07 et 08/11, **rendu et présentation le 09/11/2026**. Disponibilité : 3 à 5 h par jour. Périmètre : tous les P1 d'abord ; P2/P3 seulement si tout fonctionne.
À faire : créer `docs/plan_calendrier_09-11.md` (court, 1 page) avec un tableau jour par jour du 25/10 au 09/11. Proposition de départ (à ajuster, la validation revient à Saliou) :
- 25-27/10 : corrections de cette consigne + variables NDVI d1-7 et jeux de modélisation (US10, US11) ;
- 28-30/10 : référence naïve, Ridge, LightGBM quantiles, MLflow (US13, US14) ;
- 31/10-02/11 : calibration conforme, SHAP, ablation, GRU sur Colab (US15 à US19) — le GRU ne doit pas bloquer la suite ;
- 03-05/11 : API, tableau de bord, RAG et agent (US21 à US26) ;
- 06/11 : gel du code, une commande Docker Compose, couverture de tests ≥ 50 %.
Dans `docs/plan_de_developpement.md`, ajoute en tête UNE note « Dates réelles : voir plan_calendrier_09-11.md » sans réécrire le reste. Vérification : le fichier existe et contient les dates 06/11 et 09/11.

### A2. Mettre à jour la preuve d'empreinte  (preenregistrement)
Problème : `preenregistrement.md` indique SHA-256 `3a32…` pour `data/clean/parcelles_clean.csv` ; le fichier actuel vaut `3e61…` (il a été régénéré à l'étape E, après le préenregistrement). Le manifeste, lui, est resté valide.
À faire : créer `docs/protocoles/addendum_empreintes.md` (ne pas modifier l'original) : date, SHA-256 actuel de `parcelles_clean.csv`, raison du changement (nettoyage complété à l'étape E), et preuve que le manifeste n'en dépend pas : il n'utilise que `id_obs`, `parcelle_id`, `departement`, `annee`, `rendement_exploitable`. Ajoute un test dans `tests/test_partitions.py` qui vérifie que le manifeste reconstruit depuis `parcelles_clean.csv` actuel est identique à `partitions.csv`.

### A3. Isoler l'année sèche 2023 du réglage des hyperparamètres
Problème : les lignes de 2023 font partie des plis spatiaux S (réglage, calibration), donc le test D (apprentissage 2022+2024 -> test 2023) n'est pas un vrai hold-out.
À faire SANS modifier le manifeste : dans `src/agroprevision/partitions.py`, ajoute `ensembles_sans_annee(manifeste, parcelles, protocole, pli, annee_exclue)` (ou équivalent) qui renvoie les ensembles S et R du protocole en retirant les lignes de l'année exclue. Règle à documenter dans la docstring : pour tout modèle évalué sur D, les hyperparamètres sont choisis avec `annee_exclue=2023`. Tests : (a) aucune ligne de 2023 dans les ensembles filtrés ; (b) les ensembles non filtrés restent inchangés (le manifeste ne bouge pas) ; (c) `--verifier` répond toujours IDENTIQUE.

### A4. Corriger le bogue de la règle R03b (région)
Problème : si `departement` est manquant, `region_attendue` vaut NaN et la comparaison `!=` est vraie : la région serait écrasée par NaN.
À faire dans `cleaning.py` : le masque doit exiger `region_attendue.notna()`. Test unitaire : une ligne avec département manquant garde sa région (aucun effacement).

### A5. Rendre la règle R05b (date de semis) robuste
Problème : si `annee` reste aberrante (ex. 1925, 2032) parce que `date_semis` est manquante, la jointure avec le NDVI échoue sans bruit.
À faire : avant la jointure R05b, si une `annee` hors 2022-2025 subsiste, lever une `ValueError` claire (« année aberrante sans date de semis : reconstruction impossible ») plutôt que d'ignorer la ligne. Test : cas qui déclenche l'erreur ; cas normal inchangé (20 dates reconstruites sur les données réelles).

### A6. Garde-fou GitHub : fiabiliser et documenter ses limites
À faire : (a) ajouter `scripts/installer_hooks.py` qui copie `scripts/hooks/pre-push` dans `.git/hooks/` et le rend exécutable (le hook n'est pas versionné dans `.git/hooks`) ; (b) ajouter au README (ou `docs/technique.md` s'il n'y a pas de README) une section « Publication » qui dit : `git push --no-verify` contourne ce hook ; la vraie protection est le dépôt PRIVÉ côté GitHub ; (c) test existant `test_garde_publication.py` : ne pas l'affaiblir.

### A7. `.env` : corriger le commentaire trompeur
`.env` commence par « Aucun secret réel ici (ENF-07) » alors qu'il contient un vrai mot de passe de développement. Remplace UNIQUEMENT la ligne 1 par : `# Fichier LOCAL, jamais versionné (.gitignore). Contient un mot de passe de développement réel : ne pas partager.` Ne lis ni n'affiche les autres lignes. `.env.example` ne change pas.

### A8. `requirements.txt` obsolète
Vérifie par recherche (Dockerfile, compose, scripts, docs, tests) que rien ne référence `requirements.txt`. Si rien : `git rm requirements.txt` (les vrais fichiers sont `requirements.in` et `requirements.lock`). Si quelque chose le référence : ne supprime pas, liste les références dans le rapport.

### A9. Environnement Python
(a) Lance les tests DANS Docker (Python 3.12, décision D-18) : `docker compose --profile dev run --rm dev python -m pytest -q`. Donne le nombre de tests passés et la version de Python. Si Docker n'est pas disponible, dis-le : ne prétends pas l'avoir fait. (b) Dans le rapport, note la version de Python du `.venv` local (3.14 d'après `__pycache__`).

### A10. Données déjà publiées (information, AUCUNE action destructrice)
Constate et rapporte : `git ls-tree -r --name-only origin/main` montre que `data/raw/*.csv` et `data/clean/*.csv` sont déjà dans le commit distant `58a0d23`. N'y touche pas : ne réécris pas l'historique, ne force aucun push. Rédige simplement dans le rapport la question pour Saliou : « dépôt privé confirmé ? données de diffusion restreinte déjà publiées dans 58a0d23 ».

### A11. OneDrive : `.venv` et `.env`
Ne supprime ni ne déplace `.venv`. Écris dans le rapport la recommandation de déplacer l'environnement virtuel hors du dossier synchronisé (par ex. `C:\dev\agroprevision-venv`) et les étapes manuelles pour Saliou. Aucune action sur OneDrive de ta part.

### A12. Commits
Applique la règle 0.3 (format `US<xx>: …`, un commit local par tâche). Liste `git log origin/main..HEAD --oneline` dans le rapport.

## B. Après validation de A (ne commence pas B avant que la session de relecture ait validé A)
Reprendre, à titre de base, les modules `features.py` et `dataset.py` écrits dans `..\AgroPrévision\agroprevision\src\agroprevision\` (lecture seule) et les adapter à la décision D-01 :
- variables NDVI sur la série TRONQUÉE à d7 avant comblement : pic, décade du pic, aire sous la courbe, pente d1->d7 et pente d5->d7, valeur en d7 ; indicateurs de couverture nuageuse d1-7 ;
- aucune variable de saison complète dans le jeu d1-7 ; liste blanche versionnée `config/variables_par_date.yaml` ;
- `tests/test_fuite.py` : (1) aucune variable de saison à d7 ; (2) perturber les décades 8-12 et les 4 variables de saison ne change pas le jeu d1-7 ; `departement`, `region`, `cooperative` ne sont jamais des variables ;
- utiliser le NDVI nettoyé de CE dépôt (règle N01b incluse) : celui de l'autre dossier contient 10 valeurs de −0,5 non traitées.

## C. Rapport à produire : `docs/consignes/rapport_consigne_01.md`
Pour chaque tâche A1 à A12 : fait / non fait, fichiers modifiés, sortie réelle des commandes (tests, `--verifier`, `git log`). Termine par « Questions pour Saliou » (visibilité du dépôt, données déjà publiées, éventuels doutes).

## D. Questions déjà connues pour Saliou (ne pas trancher)
- Visibilité GitHub (privé ? enseignant avec accès ?) avant tout push.
- LLM : sa préférence notée est Gemini (API gratuite) avec Ollama en repli local, alors que D-02 décide un LLM local et que ENF-04/ENF-08 interdisent d'envoyer des données de producteurs vers un LLM hébergé. À arbitrer par lui.
