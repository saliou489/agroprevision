# Rapport d'exécution — consigne 12 (variante déclarée, entraînement final, chaîne de prévision, essai à blanc sans 2025, limites)

> Exécutée le 28/10/2026 sur la branche locale `AGRO-35-US21-chaine-prevision`, créée depuis `AGRO-32-US18-shap`. La clé AGRO-35 = US21 a été vérifiée dans `docs/jira_correspondance.md`. **Aucun push, aucune pull request.**
> - **2025 n'a été ni lue ni regardée** : le script de l'évaluation unique est écrit mais **jamais exécuté**, et `docs/protocoles/T_deja_evalue.txt` n'existe pas.
> - Le manifeste était IDENTIQUE à chaque contrôle.
> - Chaque commit a été enchaîné directement sur le code de sortie du contrôle Docker (`... --verifier' > log && git add ... && git commit`).

## Incident de démarrage

Le premier contrôle a échoué parce que **Docker Desktop était arrêté** :

```
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine
```

Le commit n'a donc **pas** eu lieu, ce qui est le comportement attendu de l'enchaînement. Docker Desktop a été relancé (`AppData\Local\Programs\DockerDesktop\Docker Desktop.exe`), puis le contrôle a été repris.

## Étape A — décisions (commit `58160ac`)

- **D-52** : « tout » pour T.
- **D-53** : GRU confirmé définitivement ; accord de rang de 0,59 avec LightGBM ; l'explication exacte de LightGBM reste la preuve d'INC-02.
- **D-54** : regroupements de présentation, « culture et variété » et « NDVI de fin de période » ; contribution = somme.
- **D-55** : variante « sans parcelle » déclarée.
- Une ligne est ajoutée dans `CLAUDE.md`.

## Étape B — déclaration avant tout script touchant T (commit `157bfe7`)

`docs/protocoles/preenregistrement_variante_sans_parcelle.md`, SHA `8addda1d577b139a21f4a776b434708eeee009765d3999fcd93313669b73092b`, consigné dans `addendum_empreintes.md`. Les autres préenregistrements et le manifeste ne sont pas modifiés.
- Principal : GRU « tout ».
- Secondaire : GRU « sans parcelle », avec le groupe défini exactement comme dans l'ablation.
- Deux références : culture seule ; département × culture.
- CQR inchangée ; **aucun choix sur T**.

## Étape C — entraînement final (commit `3f8e5bd`)

- **`src/agroprevision/final.py`** :
  - apprentissage du protocole T (2022-2024), ou années < N ; **N ≥ 2025 est refusé** ;
  - lignes de 2025 écartées dès la lecture ;
  - réglage interne sur les plis départementaux de S restreints à l'apprentissage ; Q par CQR (`calibrer`) ; ajustement sur tout l'apprentissage.
- **Paquet** : modèle avec ses prétraitements, variables ordonnées, hyperparamètres, Q, et fond de 100 lignes d'apprentissage pour l'explication. Il est écrit dans `artefacts/`, ajouté à `.gitignore`.
- **Métadonnées** (JSON, sans donnée nominative) : commit, empreintes SHA-256 de `jeu_d7.csv`, `ndvi_clean.csv` et du manifeste, date, graine, médianes d'engrais par culture, empreinte du paquet. **Un paquet altéré est refusé au rechargement.**
- **Script** : `scripts/entrainer_final.py` (MLflow, tag `story = US21`).
- **Tests** (`tests/test_final.py`) : refus de 2025 ; plis internes contenus dans l'apprentissage ; variables ordonnées sans interdite ; rechargement donnant les mêmes prédictions (GRU et LightGBM) ; paquet altéré refusé ; choix du paquet par date.

**Paquets entraînés** au commit `8334c7d`, sur un arbre propre (`docs/modeles/*.json`) :

```
gru-tout-jusqua2024-8334c7d : 740 lignes ([2022, 2023]), hyperparamètres {'taille_cachee': 8, 'couches': 2, 'taux': 0.01}, Q = 0.0277 sur 740 lignes, 97 s
gru-tout-2022-2024-8334c7d : 1101 lignes ([2022, 2023, 2024]), hyperparamètres {'taille_cachee': 16, 'couches': 1, 'taux': 0.01}, Q = 0.0201 sur 1101 lignes, 92 s
gru-sans_parcelle-2022-2024-8334c7d : 1101 lignes ([2022, 2023, 2024]), hyperparamètres {'taille_cachee': 8, 'couches': 1, 'taux': 0.01}, Q = 0.0178 sur 1101 lignes, 104 s
lightgbm_quantile-tout-2022-2024-8334c7d : 1101 lignes ([2022, 2023, 2024]), hyperparamètres {'num_leaves': 8, 'min_child_samples': 40, 'learning_rate': 0.03, 'n_estimators': 400}, Q = 0.0488 sur 1101 lignes, 41 s
```

**Premier entraînement** : une série avait d'abord été entraînée au commit `3f8e5bd`, dont deux paquets marqués `+modifie` : un fichier suivi (`explain.py`, hors entraînement) était en cours de modification. Pour une traçabilité nette, tout a été réentraîné depuis l'arbre propre `8334c7d`, et les 4 copies `3f8e5bd` de `docs/modeles/` ont été supprimées (elles étaient non commitées et reproductibles). Les paquets `3f8e5bd` restent dans `artefacts/`, ignoré par Git.
- Comparaison des deux séries : **écart de prédiction 0,0 sur 1 123 lignes, pour les 4 paquets**.

## Étape D — chaîne de prévision (commits `177e019`, `8334c7d`, `f072094`)

- **`src/agroprevision/prevision.py`** :
  - **schéma strict** (pydantic, champs inconnus refusés, domaines du schéma propre) ;
  - **refus explicite** d'une série inexploitable : décade absente entre d1 et d7, ou moins de 2 NDVI observés, ce qui est le minimum vu dans l'apprentissage ;
  - **troncature à d7 avant** interpolation ; variables calculées comme dans `jeu_d7`, y compris l'arrondi à 6 décimales des résumés NDVI : un test a révélé un écart de 3·10⁻⁷ sans cet arrondi ;
  - q10, q50, q90 calibrés, bornés et non croisés, avec la version du modèle ;
  - **3 facteurs par joueurs regroupés (D-54)**, nom lisible en français, sens, et la note « l'explication porte sur q50 brut, pas sur l'intervalle calibré » ;
  - agrégat par coopérative avec deux estimateurs et la mention MET-06 ;
  - fonction `mesurer` (médiane et 90e centile) ;
  - démonstration : `python -m agroprevision.prevision`.
- **`explain.py`** : types harmonisés entre la parcelle et le fond. Une variété absente (NaN) faisait échouer la permutation ; c'est corrigé et testé.
- **Tests** (`tests/test_prevision.py`, 19) :
  - mêmes variables que `jeu_d7` (15 lignes de 2024) ;
  - retirer les décades 8 à 12, ou les remplacer par 0,99, ne change rien ;
  - 9 cas hors schéma refusés ; série inexploitable refusée ;
  - sortie triée et ≥ 0, Q appliqué (+0,5 sur Q donne +0,5 sur q90) ;
  - regroupements = somme, et additivité ;
  - explication LightGBM ; agrégat fait à la main ; refus comptés.

## Étape E — essai à blanc 2022-2023 → 2024 (commit `41c0ec8`) et script de T (non exécuté)

`python scripts/essai_a_blanc.py artefacts/gru-tout-jusqua2024-8334c7d` (sortie réelle, extrait) :

```
gru-tout-jusqua2024-8334c7d : 367 parcelles de 2024 acceptées, 0 refusées
"quantiles_ordonnes_et_positifs": true,
"ecart_additivite_max": 9.536743172944284e-09,
"variables_interdites": [],
"ecart_max_q50_chaine_vs_jeu_d7": 0.0,      (367 lignes)
"ecart_max_rechargement": 0.0
"temps_prevision_seule": {"n_appels": 100, "mediane_s": 0.0514, "p90_s": 0.0648}
"temps_prevision_et_explication": {"n_appels": 100, "mediane_s": 0.1167, "p90_s": 0.1501}
```

- **Agrégat** : 59 coopératives, deux estimateurs (`US21_essai_a_blanc_cooperatives.csv`).
- **Chiffres indicatifs**, étiquetés « **essai à blanc, 2022-2023 → 2024, pas une évaluation** » : RMSE 0,332 et couverture calibrée 0,723 sur 361 lignes. **Aucune conclusion n'en est tirée.** Synthèse : `docs/resultats/US21_essai_a_blanc.md`.
- **`scripts/evaluer_T_unique.py`** est écrit et **jamais lancé**. Avant toute lecture de données, il refuse :
  - sans le drapeau `--evaluation-unique-confirmee-par-saliou` ;
  - si `T_deja_evalue.txt` existe ;
  - si le manifeste ou la déclaration ont changé ;
  - si les deux paquets ne sont pas désignés **explicitement** (correction `f072094`, voir l'observation 2).

  Il vérifie ensuite chaque paquet : GRU, configuration déclarée, entraînement sur 2022-2024, variables, empreintes des données. Il produit le principal, le secondaire et les deux références, et n'écrit le marqueur qu'à la fin.
- **Tests** (`tests/test_evaluer_T.py`, 4, avec la lecture de données interdite par monkeypatch) : refus sans drapeau ; refus si le marqueur existe ; refus sans paquets explicites ; marqueur absent du dépôt.

## Étape F — limites (commit `55edfc7`)

`docs/limites_et_perspectives.md` : une ligne par limite, avec son fichier source.
- D-48 (5 limites) et l'accord de rang de 0,59 ;
- une seule année sèche ; référence département × culture non informative sous S et ST ; R11 (55 lignes) ; D-43 ;
- variables de parcelle ; absence de climat à d7 ;
- sous-couverture sous ST et du Maïs hors zone ; Mondrian non testé ;
- explication estimée par permutations ; regroupements ; explication sur q50 brut.

## Étape G — matrice, calendrier, Jira (commit `55edfc7`)

- **REP-01 conforme** : deux entraînements identiques, l'ablation relancée identique, les tests.
- **Partiellement conformes** : EF-15 (P2), ENF-09 et ENF-10.
- **Commentaires mis à jour** : EF-13 et EF-14 (chaîne faite, API REST à faire). ENF-02 garde son **statut inchangé** : seul le temps de la chaîne locale est mesuré, pas celui de Gemini.
- **25 P1 conformes / 144 (17,4 %)**, 24 partielles ; il en manque 76 pour le seuil d'environ 101. La ligne est ajoutée au suivi P1, et l'essai à blanc est marqué comme fait dans le calendrier.
- **Statuts Jira à changer (par toi)** : US21 (AGRO-35) en « En cours », puisque la chaîne est faite mais que l'API FastAPI et JWT ne l'est pas. Pas d'autre changement.

## Fin : sorties finales

`git status -sb` : `## AGRO-35-US21-chaine-prevision`. La branche est locale, sans suivi distant. Seule la consigne 12 n'est pas suivie ; elle est commitée avec ce rapport.

`git log --oneline -15` (avant le commit du rapport) :

```
f072094 AGRO-35 US21: paquets désignés explicitement pour T, choisis par date ailleurs
55edfc7 AGRO-35 US21: limites pour L4, matrice et calendrier
41c0ec8 AGRO-35 US21: essai à blanc de la chaîne (2022-2023 vers 2024)
8334c7d AGRO-35 US21: scripts de l'essai à blanc et de l'évaluation unique (non exécutée)
177e019 AGRO-35 US21: chaîne de prévision d'une parcelle à d7
3f8e5bd AGRO-35 US21: entraînement final et paquet d'artefacts
157bfe7 AGRO-35 US21: déclaration de la variante sans parcelle
58160ac AGRO-35 US21: décisions D-52 et suivantes
b9e8156 AGRO-32 US18: consigne 11 et rapport d'exécution
b77d7d9 AGRO-34 US19: test du groupe retirable absent à une date
cf4659c AGRO-32 US18: matrice (EF-14, INC-02, INC-03, OS2, EF-11) et calendrier
164b0ec AGRO-34 US19: résultats de l'ablation
ad99a6a AGRO-34 US19: ligne de docstring trop longue (ruff E501)
d1ff230 AGRO-34 US19: ablation, prédictions écrites avant le résumé
6aeaf3b AGRO-34 US19: code de l'ablation préenregistrée
```

Contrôle complet avec couverture (`--cov=src`, chaîné avec `&&`), code 0 :

```
src/agroprevision/dataset.py                       50      1    98%   88
src/agroprevision/explain.py                       71      0   100%
src/agroprevision/final.py                        119      1    99%   143
src/agroprevision/prevision.py                    129      0   100%
TOTAL                                            1210     14    99%
205 passed in 268.06s (0:04:28)
All checks passed!
Success: no issues found in 21 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Le marqueur d'unicité n'est écrit qu'à la fin de l'évaluation sur T** (`scripts/evaluer_T_unique.py`, dernière instruction de `main`), comme la consigne le demande.
   - **Pourquoi c'est un problème** : si l'exécution échoue **après** la lecture de 2025 (erreur de calcul, Docker coupé), le marqueur n'existe pas. On pourrait alors relancer après avoir vu une partie des sorties, ce qui ferait **deux regards sur T**. Le marqueur est aussi un simple fichier, qu'on peut supprimer.
   - **Option recommandée** : écrire un marqueur « commencé » **avant** la lecture de 2025, puis le compléter en « terminé » à la fin, et refuser dans les deux cas. En cas d'échec, c'est toi qui décides d'une relance, par écrit. Commiter aussi le marqueur dès la fin. Ce n'est pas appliqué, puisque la consigne dit « à la fin » : il faut ta décision.
2. **Le choix automatique du « dernier » paquet triait par nom, donc par hash de commit** (corrigé, `f072094`).
   - **Pourquoi c'est un problème** : pour l'évaluation unique, le paquet évalué aurait pu ne pas être celui qu'on croit. Aujourd'hui, le tri tombait sur le bon, et les deux séries donnent de toute façon des prédictions identiques.
   - **Ce qui a été fait** : `evaluer_T_unique.py` exige maintenant `--principal` et `--secondaire`. Les autres scripts choisissent par la date des métadonnées. Le tout est testé.
   - **Option recommandée** : au moment de T, désigner `artefacts/gru-tout-2022-2024-8334c7d` et `artefacts/gru-sans_parcelle-2022-2024-8334c7d`, après une relecture de leurs métadonnées commitées.
3. **La déclaration de la variante est ambiguë** (`preenregistrement_variante_sans_parcelle.md` §2). La consigne dit « mêmes hyperparamètres choisis par réglage interne ». J'ai appliqué la **même procédure** de réglage sur les variables de la variante, comme dans l'ablation qui a produit le constat. Le réglage a donné 8 neurones cachés pour la variante, contre 16 pour « tout ».
   - **Pourquoi c'est un problème** : si tu voulais **les mêmes valeurs** que « tout », la variante entraînée n'est pas celle que tu voulais. C'est à trancher **avant** T, puisque la déclaration est figée par son SHA.
   - **Option recommandée** : garder la même procédure, qui est cohérente avec l'ablation, et le confirmer par écrit dans le rapport suivant.
4. **Fuite entre l'entraînement final et T** : aucune n'a été trouvée.
   - 2025 est écartée à la lecture ; le fond de l'explication, la calibration et le réglage viennent de l'apprentissage seul (testé) ; les empreintes des données sont vérifiées avant T.
   - Seule réserve connue : **R11 (D-47)**. Les attributs de sol de 55 lignes de 2022-2024 de l'apprentissage final viennent de campagnes de 2025. Cette réserve est documentée dans `docs/limites_et_perspectives.md`.
   - Autre point : le fond (100 lignes réelles d'apprentissage, avec coordonnées) est stocké dans le paquet, dans `artefacts/`, hors Git. Il ne doit **jamais** être renvoyé par l'API ni envoyé à Gemini (ENF-08).
5. **Le calendrier de l'API et du RAG est à risque** (`docs/plan_calendrier_09-11.md`). On est à 25 P1 conformes sur 144, avec 76 à trouver d'ici le gel du 06/11.
   - EF-20 (deux endpoints REST) et ENF-06 (JWT, rôles) ne sont **pas commencés**. La chaîne est prête à être branchée : 0,05 s par prévision, 0,12 s avec l'explication.
   - Le corpus RAG est toujours vide (COR-01 à COR-03). ENF-02, le temps de l'assistant, n'est pas mesuré.
   - **Option recommandée** : la prochaine consigne est l'API FastAPI, avec JWT et rôles, sur la chaîne existante (31/10). Le corpus RAG doit être fourni en priorité absolue pour le flux B.

## Questions pour Saliou

1. Pour le marqueur de T : le garder écrit à la fin, ou l'écrire aussi au début (« commencé ») ?
2. Variante « sans parcelle » : confirmes-tu « même procédure de réglage » (et non les mêmes valeurs que « tout ») ?
3. Valides-tu les deux paquets à désigner pour T (`…-8334c7d`) ?
4. Quand fournis-tu le corpus RAG ?
