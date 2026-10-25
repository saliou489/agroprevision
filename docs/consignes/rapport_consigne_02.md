# Rapport — consigne 02 (partie B : B0 à B6)

> Session qui code, 25/10/2026. Tout ce qui suit a été exécuté réellement.
> **Aucun `git push`.** `docs/PUBLICATION_AUTORISEE` existe désormais (non suivi par Git, créé hors de cette session) ; conformément à la règle 0.2, il n'a déclenché aucune publication. `origin/main` = `58a0d23` (inchangé).
> `partitions.csv` et `preenregistrement.md` n'ont pas été modifiés ; `--verifier` a répondu IDENTIQUE avant chacun des 7 commits.

## Méthode de contrôle

Le `.venv` de l'hôte n'a pas `pyyaml`, nécessaire pour B2. **Chaque commit a donc été conditionné à la commande suivante dans Docker** (Python 3.12, l'environnement de référence D-18), enchaînée avec `&&` et sans aucun tube :

```bash
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier' && git add … && git commit …
```

(Pour B2 et B6 : pytest et `--verifier` seulement, plus une lecture du YAML pour B2.) Aucun commit n'a été fait sur un échec. Deux erreurs de saisie de ma part ont été rattrapées **avant** commit : une chaîne `"\n"` cassée dans `run_dataset.py`, et un test `one_to_one` mal construit, réécrit (voir B4).

## Tâches

| Tâche | État | Fichiers | Commit |
|---|---|---|---|
| B0 a, b, c | fait | `docs/protocoles/addendum_empreintes.md`, `docs/technique.md`, `requirements.txt` (une 1re ligne de commentaire ajoutée, non supprimé), `src/agroprevision/partitions.py`, `tests/test_partitions.py` | `5232139` |
| B1 Variables NDVI | fait | `src/agroprevision/features.py` (nouveau), `tests/test_features.py` (nouveau) | `9151ba0` |
| B2 Liste blanche | fait | `config/variables_par_date.yaml` (nouveau) | `542e42a` |
| B3 Jeux de modélisation | fait | `src/agroprevision/dataset.py`, `scripts/run_dataset.py` (nouveaux), `data/features/jeu_d7.csv`, `data/features/jeu_retrospectif.csv`, `.gitattributes` (`data/features/* -text`) | `1c7fee2` |
| B4 Tests | fait | `tests/test_fuite.py`, `tests/test_dataset.py` (nouveaux) ; `dataset.py` (`day_of_year`) | `6f55b62` |
| B5 Corrélations | fait | `scripts/run_dataset.py`, `data/features/correlations_d7.csv`, `data/features/correlations_retro.csv`, `tests/test_features.py` | `322e25a` |
| B6 Calendrier révisé | fait | `docs/plan_calendrier_09-11.md` | `ce06a84` |

### B0
- **a** : la phrase « octet par octet » est remplacée. Le test compare le contenu ligne à ligne, le manifeste étant en CRLF, et vérifie séparément l'empreinte `a01ff80a…2058` depuis `4bdb684`.
- **b** : `docs/technique.md` a une nouvelle section « Environnement Python ». Elle dit que l'environnement de référence est Docker (Python 3.12.10, `requirements.lock`), qu'un `.venv` hôte est facultatif, et que `requirements.txt` est obsolète. La 1re ligne de `requirements.txt` est maintenant `# OBSOLÈTE : voir requirements.in et requirements.lock (…)`.
- **c** : `ensembles_de_reglage(manifeste, protocole, pli, protocole_evalue)`. Avec `protocole_evalue == "D"`, elle renvoie `ensembles_sans_annee(…, 2023)` ; sinon, `ensembles(…)`. La docstring précise qu'elle est le point d'entrée unique pour le réglage et la calibration. Test paramétré sur S et R : 0 ligne de 2023 pour D, ensembles identiques pour T.
- Sortie du contrôle : `72 passed` ; `All checks passed!` ; `Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`.

### B1
- `variables_ndvi_d7(ndvi)` recalcule l'interpolation et le lissage sur la série **tronquée à d7 avant comblement** (`ajouter_series_reconstruites(…, jusqu_a_decade=7)`), à partir de la colonne `ndvi` de `data/clean/ndvi_clean.csv` (N01b incluse). Elle ignore les colonnes reconstruites sur 12 décades du fichier.
- Les 8 colonnes : `ndvi_max_d7`, `decade_max_d7` (maximum **observé**, trous exclus, décade la plus précoce en cas d'égalité) ; `ndvi_aire_d7` (trapèzes sur la courbe lissée, unité = décade) ; `ndvi_pente_d1_d7` et `ndvi_pente_d5_d7` (moindres carrés sur la courbe lissée) ; `ndvi_d7` (lissée en d7) ; `nb_decades_nuageuses_d1_7` (≥ 55 %) ; `couverture_nuageuse_moy_d1_7`.
- `variables_ndvi_retro(ndvi)` est une fonction séparée, avec le suffixe `_retro` sur les 9 colonnes. Elle donne max, décade, aire et nuages sur 12 décades, plus `ndvi_pente_croissance_retro` (de d1 jusqu'au pic lissé, au sens d'EF-10). Ses `ndvi_pente_d1_d7_retro`, `ndvi_pente_d5_d7_retro` et `ndvi_d7_retro` sont calculées sur la série lissée sur 12 décades. Cela mesure l'effet de la fuite.
- Sur les vraies données (Docker) : `(1500, 10) (1500, 11)` ; 0 valeur manquante dans les deux tables.
- **Rappel demandé** : distribution de `decade_max_d7` = `{1: 1, 2: 5, 3: 2, 4: 12, 5: 54, 6: 261, 7: 1165}` ; **variance = 0,431** ; **Spearman(`ndvi_max_d7`, `ndvi_d7`) = 0,994** (Pearson 0,996). Le maximum observé tombe en d7 dans 1 165 séries sur 1 500 (77,7 %), et non ~96 %. 330 séries n'ont pas de valeur observée en d7, et leur maximum observé est alors antérieur. Le chiffre de ~96 % porte probablement sur la courbe lissée (question 1). Rien n'a été supprimé.
- Sortie du contrôle : `78 passed` ; ruff `All checks passed!` ; mypy `Success: no issues found in 6 source files` ; `--verifier` IDENTIQUE.

### B2
- `config/variables_par_date.yaml` contient :
  - `interdites` : departement, region, cooperative, id_obs, parcelle_id, annee ; préfixe interdit `rendement_` ;
  - dates `d7` (groupes contexte, ndvi, parcelle, pratiques) et `retro_complet` (les mêmes, plus `climat_saison`) ;
  - `pratiques` annotées « connues à d7 SOUS RÉSERVE (D-43) » ;
  - ablation : `ndvi_seul`, `climat_pratiques`, `tout`. Un groupe absent à une date y est ignoré, donc le climat ne revient qu'en rétrospectif.
- Lecture du fichier dans Docker : `{'d7': 23, 'retro_complet': 28} ['ndvi_seul', 'climat_pratiques', 'tout']`. Ensuite : `78 passed`, `--verifier` IDENTIQUE.

### B3
- `charger_liste_blanche()` refuse un fichier qui mettrait une variable interdite dans un groupe, ou du climat de saison à d7.
- `construire_jeu(parcelles, ndvi, date, config)` produit les clés (`id_obs`, `parcelle_id`, `annee`), la cible (`rendement_t_ha`, `rendement_exploitable`, `rendement_suspect`) et les variables de la configuration `tout`. La jointure se fait avec `validate="one_to_one"` et le nombre de lignes est contrôlé. **Aucune imputation.**
- Sortie réelle de `python scripts/run_dataset.py` (Docker, version finale avec B5) :

```
[d7] jeu_d7.csv : 1500 lignes, 23 variables
  exploitables par année : {2022: 362, 2023: 378, 2024: 361, 2025: 367}
  parts de manquants : {'variete': 0.03, 'engrais_kg_ha': 0.0333}
  corrélations : correlations_d7.csv (48 lignes)
[retro_complet] jeu_retrospectif.csv : 1500 lignes, 28 variables
  exploitables par année : {2022: 362, 2023: 378, 2024: 361, 2025: 367}
  parts de manquants : {'variete': 0.03, 'engrais_kg_ha': 0.0333, 'pluie_cumul_mm': 0.0067}
  corrélations : correlations_retro.csv (54 lignes)
```

Les effectifs exploitables sont ceux attendus (362/378/361/367).

### B4
- **`tests/test_fuite.py`** :
  1. `test_aucune_variable_de_saison_a_d7` ;
  2. `test_invariance_au_futur` : décades 8-12 du NDVI et des nuages tirées au hasard (graine 42) et les 4 variables de saison permutées ; `assert_frame_equal` sur le jeu d7 ;
  4. `test_departement_region_cooperative_jamais_variables` : 2 dates × 3 configurations, plus le préfixe `rendement_` ;
  5. `test_retrospectif_est_etiquete` : suffixe `_retro`, nom `jeu_retrospectif.csv` et présence du fichier.
  
  S'y ajoutent `test_climat_seulement_en_retrospectif`, `test_liste_blanche_invalide_refusee` (deux cas) et `test_fichier_d7_identique_a_la_construction`.
- **`tests/test_dataset.py`** (point 6) : une ligne par campagne sans perte (2 dates) ; `validate="one_to_one"` refuse une campagne en double (`MergeError`) ; aucune imputation (engrais, variété, rendement) ; exploitables 362/378/361/367 ; `jour_semis`.
  - J'avais d'abord écrit un test qui dupliquait une série NDVI. Il était inopérant, car la fonction de résumé regroupe les doublons. Je l'ai remplacé avant commit par une campagne en double dans les parcelles, qui est le vrai risque.
- **`tests/test_features.py`** : points 3 (`test_cumuls_d7_causaux` : un trou en d6 est comblé par la moyenne de d5 et d7, soit 0,6, et un futur très différent donne les mêmes variables) et 7 (valeurs sur des séries construites à la main : droite 0,1 → 0,7, aire 2,4, pentes 0,1, maximum le plus précoce, trous ignorés, pente sur 1 point = NaN).
- **Le test d'invariance détecte bien une fuite** : appliquée au jeu rétrospectif, la même perturbation modifie `['ndvi_max_retro', 'decade_max_retro', 'ndvi_aire_retro', 'ndvi_pente_croissance_retro', 'ndvi_pente_d1_d7_retro', 'ndvi_pente_d5_d7_retro', 'ndvi_d7_retro', 'pluie_cumul_mm']`, alors que le jeu d7 reste identique.
- Avertissement pandas `Series.dt.dayofyear is deprecated` corrigé (`day_of_year`).
- Sortie du contrôle : `97 passed in 107.50s` ; ruff `All checks passed!` ; mypy `Success: no issues found in 7 source files` ; `--verifier` IDENTIQUE.

### B5
- `correlations_avec_rendement(jeu, variables)` calcule le Spearman de chaque variable NDVI avec le rendement, **par culture**, plus la ligne « toutes (centrées par culture) » : la variable et le rendement sont centrés sur la moyenne de leur culture. Seules les lignes exploitables sont utilisées. Test unitaire ajouté. Sortie du contrôle : `98 passed` ; ruff, mypy et `--verifier` OK.
- **`correlations_d7.csv`** : à d7, les indicateurs de niveau et de croissance sont déjà fortement liés au rendement. En toutes cultures centrées, `ndvi_pente_d1_d7` vaut 0,685, `ndvi_aire_d7` 0,683, `ndvi_d7` 0,663 et `ndvi_max_d7` 0,641 ; `ndvi_pente_d5_d7` est plus faible (0,444) ; la décade du maximum et la couverture nuageuse sont proches de 0 (−0,021 à −0,010).
- **`correlations_retro.csv`** : avec la saison complète, les corrélations montent d'environ 0,04 à 0,07. `ndvi_aire_retro` vaut 0,749, `ndvi_d7_retro` 0,722, `ndvi_pente_d1_d7_retro` 0,720 et `ndvi_max_retro` 0,709. Les mêmes indicateurs « d1-d7 » gagnent donc à être lissés avec le futur. C'est l'avantage illégitime que le protocole opérationnel exclut.
- Ce sont des corrélations descriptives, sans modèle. Elles ne prouvent pas H1, qui se testera par l'ablation (US19).

### B6
- Le tableau est remplacé par celui de la consigne (18 lignes, du dim. 25/10 au lun. 09/11), avec la règle « GRU et ablation sacrifiés en premier ».
- L'en-tête d'hypothèses est conservé. J'y ai ajouté les décisions du 25/10 (LLM local Ollama, pas de Colab, deux sessions, 3 à 4 h par jour et 5 à 6 h les 07 et 08/11). J'ai aussi aligné l'hypothèse « 3 à 5 h par jour » sur « 3 à 4 h par jour, 5 à 6 h les 07 et 08/11 » pour ne pas laisser deux chiffres contradictoires.
- Sortie du contrôle : `98 passed` ; `--verifier` IDENTIQUE.

## Sorties finales

**Tests dans Docker**, commande exacte de la consigne :

```
docker compose --profile dev run --rm --no-deps dev python -m pytest -q
........................................................................ [ 73%]
..........................                                               [100%]
98 passed in 88.75s (0:01:28)
CODE=0
```

**Couverture** (Docker, Python 3.12.10) :

```
src/agroprevision/cleaning.py           186     11    94%
src/agroprevision/dataset.py             32      1    97%
src/agroprevision/features.py            55      1    98%
src/agroprevision/partitions.py          71      0   100%
src/agroprevision/quality_report.py      36      0   100%
src/agroprevision/schemas.py              9      0   100%
TOTAL                                   389     13    97%
```

**`.venv` hôte (Python 3.14.3)** : `2 errors in 11.85s` à la collection. `test_fuite.py` et `test_dataset.py` importent `yaml`, absent de ce `.venv`. Rien n'a été installé sur l'hôte. Les 98 tests sont verts dans l'environnement de référence.

**`git log origin/main..HEAD --oneline`** :

```
ce06a84 US02: calendrier révisé (flux A et B, LLM local, GRU sur CPU) à valider par Saliou
322e25a US10: corrélations de Spearman NDVI-rendement par culture, d7 et rétrospectif
6f55b62 US11: tests de fuite (invariance au futur, liste blanche), tests du jeu de modélisation
1c7fee2 US11: jeux de modélisation d7 et rétrospectif depuis la liste blanche, sans imputation
542e42a US11: liste blanche des variables par date de prévision (d7, rétrospectif) et ablation
9151ba0 US10: variables NDVI d7 (série tronquée avant comblement) et version rétrospective _retro
5232139 US12: B0 - addendum précisé, environnement de référence documenté, ensembles_de_reglage
fedc458 US01: consigne 01 et rapport d'exécution des tâches A1 à A12
39a7bcd US12: ordre des imports du test des partitions (ruff I001)
bb1adeb US01: script d'installation du hook pre-push et limites du garde-fou documentées
d4d50f8 US06: R05b lève une erreur claire si une année aberrante n'a pas de date de semis
c9f745d US05: R03b ne remplace plus la région par NaN quand le département manque
1e53962 US12: ensembles S et R sans l'année sèche 2023 pour le réglage du protocole D
4bdb684 US12: test du manifeste corrigé (comparaison du contenu, manifeste écrit en CRLF)
bebd253 US12: addendum d'empreintes et test du manifeste reconstruit
afdf85d US02: jours de la semaine corrigés dans le calendrier (25/10/2026 = dimanche)
2b3ad25 US02: calendrier réel jusqu'au 09/11/2026 et renvoi depuis le plan
c627504 Audit initial, décisions D-01/02/03/18/25 et nettoyage complété (sprint 1, local)
```

Ce rapport et la consigne 02 font l'objet d'un dernier commit local à la suite.

## Questions pour Saliou

1. **`ndvi_max_d7`** : j'ai pris le maximum **observé** (« maximum observé » dans la consigne). Il vaut d7 dans 77,7 % des séries et sa corrélation avec `ndvi_d7` est de 0,994 : il est presque redondant. Faut-il le calculer plutôt sur la courbe lissée (≈ 96 % en d7 d'après la relecture), ou retirer `ndvi_max_d7` et `decade_max_d7` des modèles ? Je n'ai rien supprimé.
2. **Composition du jeu rétrospectif** : j'ai ajouté `ndvi_pente_croissance_retro` (de d1 au pic, définition d'EF-10), et calculé les indicateurs « d1-d7 » rétro sur la courbe lissée sur 12 décades. Cela te convient-il ?
3. **D-43** : les pratiques (engrais, irrigation, appui technique, semence) sont dans le jeu d7 **sous réserve**. Confirmation du PO toujours attendue.
4. **`.venv` hôte** : faut-il y installer `pyyaml` pour lancer les tests hors Docker ? Docker reste l'environnement de référence ; rien n'a été installé.
5. **`docs/PUBLICATION_AUTORISEE`** : le fichier existe mais n'est pas versionné. Faut-il le commiter ? Et souhaites-tu un `git push` ? Aucun push ne sera fait sans ta demande explicite dans la conversation.
6. **Rapport de la consigne 01** : sa recette A11 (`.venv` 3.14 + `requirements.txt`) est corrigée dans `docs/technique.md`, mais pas dans le rapport lui-même, conservé tel quel. Faut-il y ajouter une note ?
7. **Calendrier** : valides-tu le tableau révisé, et l'import du backlog dans Jira prévu le 26/10 ?
