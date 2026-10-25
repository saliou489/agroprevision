# Consigne 02 — Variables NDVI, jeux de modélisation, tests de fuite, calendrier révisé

Rédigée le 25/10/2026 par la session de relecture. Tu es la session qui CODE. La relecture VÉRIFIERA avec ses propres commandes. Ne fais rien d'autre que ce qui est demandé.

## 0. Règles impératives
1. Travaille uniquement dans ce dépôt. `..\AgroPrévision\agroprevision\src\agroprevision\{features,dataset}.py` : LECTURE SEULE (base d'inspiration, avec un défaut connu : leur NDVI ne contient pas la règle N01b ; n'utilise que le NDVI nettoyé DE CE DÉPÔT).
2. **Aucun `git push`** sans demande explicite de Saliou dans la conversation, même si `docs/PUBLICATION_AUTORISEE` existe. Commits locaux, un par tâche, format `US<xx>: ...`. N'amende ni ne réécris aucun commit.
3. **Un commit n'est fait que si `python -m pytest -q` renvoie 0, enchaîné avec `&&`, SANS `| tail` ni `| head`** (le tube masque le code de retour : c'est ce qui a produit un commit rouge la dernière fois). Même règle pour ruff.
4. Ne modifie pas `docs/protocoles/partitions.csv` ni `preenregistrement.md` ; `python scripts/preenregistrer_partitions.py --verifier` doit rester IDENTIQUE après chaque tâche.
5. Ne lis ni n'affiche `.env`. Aucun nouveau document long (audit figé).
6. Doute ou ambiguïté : ne devine pas, écris-le dans « Questions pour Saliou » du rapport.
7. Seed fixe 42 si du hasard intervient. Code et commentaires en français, qui expliquent le POURQUOI. Docstrings claires : Saliou doit pouvoir défendre ce code à l'oral.

## B0. Petites corrections issues de la vérification de la consigne 01
a. `docs/protocoles/addendum_empreintes.md` dit que le test compare « octet par octet ». C'est faux depuis `4bdb684` (comparaison du contenu ligne à ligne + vérification séparée de l'empreinte). Corrige la phrase.
b. Le rapport de la consigne 01 (étape A11) recommande un `.venv` Python 3.14 avec `pip install -r requirements.txt` : mauvaise recette (ce fichier ne contient que 6 paquets ; `requirements.lock` est figé pour 3.12). Corrige `docs/technique.md` pour dire : l'environnement de référence est Docker (Python 3.12, `requirements.lock`) ; un `.venv` hôte est facultatif. Ajoute en première ligne de `requirements.txt` un commentaire « OBSOLÈTE : voir requirements.in et requirements.lock » sans le supprimer.
c. Rendre la règle de réglage D impossible à oublier : dans `partitions.py`, ajoute `ensembles_de_reglage(manifeste, protocole, pli, protocole_evalue)` qui renvoie `ensembles_sans_annee(..., 2023)` quand `protocole_evalue == "D"` et `ensembles(...)` sinon. Tout code de réglage ou de calibration devra passer par cette fonction. Tests : aucune ligne de 2023 quand `protocole_evalue == "D"` ; ensembles inchangés pour T ; `--verifier` IDENTIQUE.

## B1. `src/agroprevision/features.py` (décision D-01)
Entrée : `data/clean/ndvi_clean.csv` de CE dépôt (colonne `ndvi` avec trous, N01b incluse). Pour chaque (parcelle_id, annee), calcule sur la série **tronquée à d7 AVANT interpolation et lissage** (utilise `ajouter_series_reconstruites(..., jusqu_a_decade=7)`) :
- `ndvi_max_d7` et `decade_max_d7` (maximum observé et sa décade) ;
- `ndvi_aire_d7` (aire sous la courbe lissée, trapèzes, unité = décade) ;
- `ndvi_pente_d1_d7` (pente d'une droite ajustée sur d1..d7) et `ndvi_pente_d5_d7` ;
- `ndvi_d7` (valeur lissée en décade 7) ;
- `nb_decades_nuageuses_d1_7` (couverture ≥ 55 %) et `couverture_nuageuse_moy_d1_7`.
Version « complète » (12 décades) dans une fonction séparée, avec le suffixe `_rétro`/`_retro` sur chaque colonne : elle est RÉTROSPECTIVE (informations futures), jamais présentée comme une prévision.
Rappel observé (relecture) : le pic tombe à d7 dans ~96 % des séries tronquées, donc `ndvi_max_d7` ≈ `ndvi_d7` et `decade_max_d7` est quasi constante. Garde ces colonnes (D-01 les demande) et RAPPORTE la corrélation entre `ndvi_max_d7` et `ndvi_d7` et la variance de `decade_max_d7` ; ne supprime rien sans l'accord de Saliou.

## B2. `config/variables_par_date.yaml`
Liste blanche versionnée, par date de prévision (`d7` et `retro_complet`), avec ces groupes :
- `contexte` : culture ; `ndvi` : les colonnes de B1 ; `parcelle` : variete (+ `variete_manquant`), latitude, longitude, surface_ha, type_sol, pH_sol, matiere_organique_pct, jour_semis (jour de l'année de `date_semis`) ;
- `pratiques` : engrais_kg_ha (+ `engrais_kg_ha_manquant`), semence_certifiee, irrigation, appui_technique — marquées « connues à d7 SOUS RÉSERVE (D-43) » ;
- `climat_saison` : pluie_cumul_mm, nb_jours_pluie, pause_pluvio_max_j, temp_max_moy_c — autorisées UNIQUEMENT dans `retro_complet`, interdites dans `d7` ;
- jamais des variables : departement, region, cooperative, id_obs, parcelle_id, annee, rendement_*.
Configurations d'ablation (CdC 7.4) : `ndvi_seul` (contexte + ndvi), `climat_pratiques` (contexte + pratiques ; + climat_saison seulement en rétro), `tout`.

## B3. `src/agroprevision/dataset.py` et `scripts/run_dataset.py`
Construit `data/features/jeu_d7.csv` et `data/features/jeu_retrospectif.csv` (une ligne par parcelle x campagne, 1500 lignes, clés + cible + variables autorisées). Aucune imputation ici (elle se fera dans chaque pli, sur l'apprentissage seul). `run_dataset.py` imprime : effectifs, exploitables par année (attendu 362/378/361/367), parts de manquants.

## B4. Tests (`tests/test_features.py`, `tests/test_fuite.py`, `tests/test_dataset.py`), au minimum
1. `test_aucune_variable_de_saison_a_d7` : aucune colonne `climat_saison` ni suffixe `_retro` dans le jeu d7 ;
2. `test_invariance_au_futur` : changer les décades 8-12 ET les 4 variables de saison ne change pas le jeu d7 ;
3. `test_cumuls_d7_causaux` : un NDVI manquant en d6 n'est jamais comblé avec d8 (série tronquée avant comblement) ;
4. `test_departement_region_cooperative_jamais_variables` pour toutes les configurations ;
5. `test_retrospectif_est_etiquete` : toute colonne rétrospective porte le suffixe, et le fichier s'appelle `jeu_retrospectif.csv` ;
6. une ligne par (parcelle, annee) sans perte ; jointure `validate="one_to_one"` ;
7. tests de valeurs sur de petites séries construites à la main (pic, aire, pente d1-d7, pente d5-d7).

## B5. Rapport de corrélations
`data/features/correlations_d7.csv` et `correlations_retro.csv` : Spearman de chaque variable NDVI avec le rendement, PAR culture, plus la ligne « toutes cultures centrées par culture ». Une phrase par fichier dans le rapport : qu'est-ce qui change entre d7 et rétro.

## B6. Calendrier révisé : mets à jour `docs/plan_calendrier_09-11.md`
Remplace le tableau par celui-ci (proposition, À VALIDER PAR SALIOU), et garde l'en-tête d'hypothèses. Décisions déjà prises par Saliou le 25/10 : LLM LOCAL avec Ollama (D-02) ; pas de Colab (le GRU compact s'entraîne sur CPU) ; une seule session de code jusqu'au 30/10, une 2e session pour le flux B ensuite ; travail de Saliou : 3 à 4 h/jour, 5 à 6 h les 07 et 08/11.
| Date | Flux A (modèles, session 1) | Flux B (application et IA, session 2 à partir du 30/10) | Saliou (manuel) |
|---|---|---|---|
| dim. 25/10 | consigne 01 faite | — | créer PUBLICATION_AUTORISEE |
| lun. 26/10 | B0, B1, B2 | — | valider la consigne 02 ; importer le backlog dans Jira (20 min) |
| mar. 27/10 | B3, B4, B5 | — | — |
| mer. 28/10 | US13 référence naïve + Ridge, MLflow | — | — |
| jeu. 29/10 | US14 LightGBM quantiles, réglage via `ensembles_de_reglage` | — | — |
| ven. 30/10 | US16 tableau T, D, S, R, ST (sans GRU pour l'instant) | US20 corpus RAG + 20 questions de référence ; banc Ollama (`scripts/bench_llm.py`, D-02) | — |
| sam. 31/10 | US17 calibration conforme | banc Ollama (mesures à froid et à chaud, fiche LLM) | — |
| dim. 01/11 | US18 SHAP ; US19 ablation | US23 index vectoriel | note de cadrage L1 (2 pages), relue avec Claude |
| lun. 02/11 | US15 GRU sur CPU ; mise à jour du tableau US16 | US24 RAG avec citations et refus | — |
| mar. 03/11 | US09 PostgreSQL ; US21 API FastAPI + JWT | US25 agent à 2 outils (appelle l'API) | — |
| mer. 04/11 | US22 tableau de bord Streamlit | US26 interface assistant ; US28 garde-fous | — |
| jeu. 05/11 | intégration, correction des défauts | US27 évaluation du LLM (20 questions) | — |
| ven. 06/11 | **gel du code** : `docker compose up`, couverture ≥ 50 %, matrice de conformité | idem | — |
| sam. 07/11 | rapport scientifique L4 | fiche LLM L6 | 5-6 h |
| dim. 08/11 | fin du rapport, PowerPoint L9, répétition | — | 5-6 h |
| lun. 09/11 | rendu et présentation | | |
Si une ligne du flux A glisse, le GRU (US15) et l'ablation (US19) sont les premières à sacrifier ; les P1 passent avant les P2/P3.

## C. Rapport : `docs/consignes/rapport_consigne_02.md`
Pour chaque tâche (B0 à B6) : fait / non fait, fichiers, SORTIES RÉELLES (nombre de tests, `--verifier`, `git log origin/main..HEAD --oneline`, exécution de `run_dataset.py`). Lance aussi les tests dans Docker (`docker compose --profile dev run --rm --no-deps dev python -m pytest -q`) et donne le résultat, ou dis que Docker n'était pas disponible. Termine par « Questions pour Saliou ».
