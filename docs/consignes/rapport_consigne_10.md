# Rapport d'exécution — consigne 10 (règle de choix préenregistrée, calibration conforme US17, corrections US16, squelette RAG)

> Session de code du 27/10/2026. Toutes les sorties citées sont réelles. **Aucun push, aucune pull request.** Le protocole T (2025) n'a été ni exécuté, ni regardé. Depuis cette consigne, j'emploie les intitulés de la matrice : MET-02 désigne l'erreur relative ou le MAPE entre cultures, VAL-05 la comparaison d1-7 contre série complète.

## Branche et commits

`AGRO-31-US17-calibration` a été créée à partir de `AGRO-30-US16-comparaison`. Chaque commit a été précédé du contrôle Docker vert, chaîné avec `&&`, **sans pipe**.

| Étape | Commit | Message |
|---|---|---|
| A | `9eadd90` | AGRO-30 US16: gains sur les deux références et preuve MOD-01 |
| B | `ea698d5` | AGRO-31 US17: préenregistrement de la règle de choix du modèle |
| C | `eb8b158` | AGRO-31 US17: calibration conforme CQR selon le préenregistrement, et ses tests |
| C | `244b47c` | AGRO-31 US17: script de calibration et application mécanique de la règle de choix |
| C | `33b6578` | AGRO-31 US17: résultats de la calibration conforme et du choix du modèle (T non utilisé) |
| D | `07b6e14` | AGRO-23 US20: squelette du corpus RAG |
| E | `98e95be` | AGRO-43 US30: matrice et seuil P1 mis à jour (consigne 10 : INC-01, MET-05, EF-13, MOD-04, COR) |
| Fin | (ce commit) | AGRO-31 US17: consigne 10 et rapport d'exécution |

Les deux commits `244b47c` et `33b6578` ont suivi **un seul** contrôle vert, passé sur l'arbre qui contenait déjà les deux lots de fichiers ; le second ne touche que des résultats dans `docs/`.

## A. Corrections de l'US16

- **Gains** : `US16_gain_reference.csv` contenait déjà les deux références (colonne `reference`) ; le fichier n'a pas été recalculé. Dans `US16_comparaison.md`, la section montre désormais les deux gains par modèle et protocole :

| Protocole | Ridge (culture seule / dép. × culture) | LightGBM | GRU |
|---|---|---|---|
| D | **30,4 %** / 34,5 % | **49,2 %** / 52,3 % | **42,5 %** / 46,0 % |
| R | 28,8 % / 28,6 % | 31,1 % / 31,0 % | — |

Sous S et ST, les deux gains sont identiques, puisque le repli est total. Le texte précise que, sous D, le gain calculé sur la référence département × culture est **flatté** (0,407 contre 0,382) : la référence la plus dure est la culture seule.

- **MOD-01** : la preuve attendue devient `references.py` (et non `baseline.py`), corrigée dans le générateur ; c'est la seule ligne de la matrice modifiée par ce commit.

## B. Règle de choix préenregistrée

`docs/protocoles/preenregistrement_choix_modele.md` est commité **avant** tout code et tout résultat de calibration, et avant l'exécution du GRU sur ST. Son SHA-256 (`fdefa30920695ff6b0f0c0af31f3a6b5e6f3f504fee35efbe553e5b65faefa77`) est consigné dans `addendum_empreintes.md`. Ni `preenregistrement.md` ni le manifeste ne sont modifiés.

Contenu :
- les candidats ;
- l'éligibilité : couverture calibrée sur S ≥ 0,75 ;
- le rang moyen du RMSE regroupé sur S, D et ST ;
- l'égalité de rang moyen, tranchée en faveur du modèle le plus simple ;
- le cas « aucun éligible » ;
- T : une seule évaluation, pour le modèle retenu et la référence par culture ;
- la mention « PROPOSITION de la session de vérification, validée par Saliou, figée dès le commit ».

Ridge n'a pas d'intervalle préenregistré : il n'est **pas candidat pour l'assistant** et reste la référence de comparaison. La règle dit aussi, par transparence, que les RMSE de Ridge et de LightGBM sur S, D et ST étaient **déjà connus** quand je l'ai rédigée (voir l'observation 2).

## C. US17 — calibration conforme (CQR)

- **Code** : `src/agroprevision/models/calibration.py`, avec `scores_cqr`, `correction_cqr`, `intervalle_calibre` et `calibrer`. `evaluer(..., calibration=True)` refuse les modèles sans quantiles. Il refuse aussi qu'une ligne du test évalué ou de 2025 entre dans l'ensemble de calibration. Le préenregistrement est appliqué sans changement ; aucun point n'a été impossible à appliquer tel quel.
- **Tests** (`tests/test_calibration.py`, 6 tests ; la branche GRU est couverte dans `tests/test_gru.py`) :
  - Q calculé à la main (n = 5, 9 et 3, ce dernier donnant +∞) ;
  - couverture **exactement** 0,8 sur un jeu synthétique ;
  - bornage à 0 et point milieu en cas de croisement ;
  - recouvrement des validations internes refusé ;
  - T refusé, Ridge refusé ;
  - **non-fuite** : sous D, Q et n_calibration restent identiques quand on brouille les rendements de 2023.
- **Règle de choix** : `src/agroprevision/models/choix.py` et `tests/test_choix.py` (5 tests, dont le refus de T).
- **Exécution** de `python scripts/run_calibration.py`, code 0. Sortie réelle :

```
 R lightgbm_quantile  RMSE 0.2510  couv. brute 0.702 -> calibrée 0.807  Q [0.049, 0.053, 0.044, 0.053, 0.033, 0.052]  n_cal [917, 917, 917, 918, 918, 918]  (144 s)
 S lightgbm_quantile  RMSE 0.2568  couv. brute 0.722 -> calibrée 0.812  Q [0.038, 0.032, 0.044, 0.05, 0.055, 0.038]  n_cal [922, 910, 907, 919, 924, 923]  (121 s)
ST lightgbm_quantile  RMSE 0.3701  couv. brute 0.579 -> calibrée 0.676  Q [0.062, 0.041, 0.043, 0.042, 0.042, 0.036]  n_cal [618, 615, 611, 618, 618, 620]  (94 s)
 D lightgbm_quantile  RMSE 0.1942  couv. brute 0.770 -> calibrée 0.862  Q [0.04]  n_cal [723]  (24 s)
 S gru                RMSE 0.2554  couv. brute 0.741 -> calibrée 0.804  Q [0.035, 0.026, 0.033, 0.027, 0.019, 0.032]  n_cal [922, 910, 907, 919, 924, 923]  (270 s)
 D gru                RMSE 0.2199  couv. brute 0.733 -> calibrée 0.780  Q [0.029]  n_cal [723]  (59 s)
ST gru                RMSE 0.3514  couv. brute 0.681 -> calibrée 0.734  Q [0.031, 0.033, 0.033, 0.028, 0.04, 0.042]  n_cal [618, 615, 611, 618, 618, 620]  (242 s)
```

- **Reproductibilité** : les RMSE et les couvertures brutes retrouvent US14, US15 et US16.
- **GRU sur ST** : exécuté en 242 s, sous la limite de 40 minutes, avec la grille complète. Je l'ai lancé sur ST parce que la règle l'exige pour qu'il soit candidat ; jusqu'ici, ta décision le limitait à S et D. Je l'ai aussi calibré sur ST, ce qui n'était pas demandé : ce n'est qu'une information supplémentaire.
- **Résultats complets** dans `docs/resultats/US17_calibration.md` : par protocole et par culture, avant et après calibration, avec l'écart à 0,80. Couverture calibrée : S 0,813 (LightGBM) et 0,804 (GRU) ; D 0,862 et 0,780 ; ST 0,675 et 0,734 ; R 0,806.
- **Application mécanique de la règle** (`US17_choix_modele.json`) :
  - éligibles : LightGBM (0,812) et GRU (0,804) ;
  - rangs moyens : LightGBM 1,67, GRU **1,33** ;
  - **modèle retenu : le GRU** ; la décision finale revient à Saliou.
- **MLflow** : 7 runs, tag `story = US17`, avec Q et n_calibration par pli en artefact.

## D. Squelette du corpus RAG (US20)

Fichiers créés dans `docs/rag/` :
- `README.md` : objectif, critères d'admission d'un document, colonnes, ENF-08 ;
- `registre_sources.csv` : en-tête seulement ;
- `questions_reference.csv` : en-tête seulement.

Aucun document ni question n'a été inventé et aucune recherche web n'a été faite. **Écart à la consigne** : j'ai ajouté une colonne `date_publication` au registre, parce que COR-02 (P1) exige « titre, éditeur, **date**, URL », et la date d'accès ne suffit pas. Voir la question 4.

Questions de conception que je poserais (au plus 5) :
1. Quel modèle d'embedding : multilingue et local (le plan cite `multilingual-e5-small`), ou celui de l'API Gemini ? Si les documents passent par l'API, ENF-08 doit être vérifiée.
2. Quel découpage : taille des passages et recouvrement ; découpage par section des fiches techniques ou par taille fixe ?
3. Quel format de citation : titre, page et URL ? Combien de passages au plus par réponse ?
4. Quelle règle de refus : seuil de similarité, refus explicite du LLM, ou les deux ? Et quelle formulation de refus en français ?
5. Faut-il un mode hors ligne (petit modèle local, ENF-04) pour la démonstration du 09/11, si l'API ou le réseau tombe ?

## E. Matrice et calendrier

Sortie réelle du générateur :

```
182 {'partiellement conforme': 21, 'conforme': 24, 'à réaliser': 132, 'bloqué': 2, 'non conforme': 1, 'en cours': 2} P1: 144 {'partiellement conforme': 21, 'conforme': 22, 'à réaliser': 96, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}
```

- INC-01 passe de « à réaliser » à « partiellement conforme » : la CQR est faite, mais la couverture sur 2025 n'est pas mesurée.
- MET-05, EF-13 et MOD-04 : commentaires mis à jour avec les preuves ; leur statut reste « partiellement conforme ».
- OS4 et COR-01 à COR-03 : commentaires mis à jour.
- **22 P1 conformes / 144 (15,3 %)**, 21 partiellement conformes ; le seuil est d'environ 101.
- La ligne du suivi P1 est ajoutée au calendrier.

## Fin : sorties finales

Contrôle complet avec couverture, code 0 :

```
src/agroprevision/models/calibration.py            35      0   100%
src/agroprevision/models/choix.py                  22      0   100%
src/agroprevision/models/evaluation.py            129      1    99%
TOTAL                                             878     13    99%
163 passed in 187.74s (0:03:07)
All checks passed!
Success: no issues found in 18 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

La ligne non couverte d'`evaluation.py` est le garde-fou « calibration sur le test ou sur 2025 ». Il est inatteignable par construction, puisque les plis de réglage sont restreints à l'apprentissage.

`git status -sb` (avant le commit du rapport) :

```
## AGRO-31-US17-calibration
?? docs/consignes/consigne_10_US17_calibration_et_regle_de_choix.md
```

`git log --oneline -15` (avant le commit du rapport) :

```
98e95be AGRO-43 US30: matrice et seuil P1 mis à jour (consigne 10 : INC-01, MET-05, EF-13, MOD-04, COR)
07b6e14 AGRO-23 US20: squelette du corpus RAG
33b6578 AGRO-31 US17: résultats de la calibration conforme et du choix du modèle (T non utilisé)
244b47c AGRO-31 US17: script de calibration et application mécanique de la règle de choix
eb8b158 AGRO-31 US17: calibration conforme CQR selon le préenregistrement, et ses tests
ea698d5 AGRO-31 US17: préenregistrement de la règle de choix du modèle
9eadd90 AGRO-30 US16: gains sur les deux références et preuve MOD-01
d15eee3 AGRO-30 US16: consigne 09 et rapport d'exécution
5a6529b AGRO-43 US30: matrice de conformité mise à jour (consigne 09 : MOD-01, MET-02, MET-06, VAL-05, LLM)
d0a4279 AGRO-30 US16: calendrier corrigé
bed66b6 AGRO-30 US16: décisions LLM et pratiques
8aff15c AGRO-30 US16: tableau comparatif et MET-02/VAL-05
e3d371a AGRO-27 US13: référence département × culture
dce37bd AGRO-29 US15: CLAUDE.md (règles permanentes)
cfe473f AGRO-29 US15: consigne 08 et rapport d'exécution
```

## Observations et questions

1. **Grave : risque de calendrier et seuil P1.**
   - **Constat** : on est à 22 P1 conformes sur 144, alors qu'il en faut environ 101. Le flux B se résume à un squelette vide (`docs/rag/`), et le corpus (30 documents réels, 20 questions) ne peut être constitué que par toi : je ne dois rien citer de mémoire.
   - **Pourquoi c'est un problème** : sans corpus, US23 à US27 sont bloquées, et le gel du code est le 06/11.
   - **Option recommandée** : réunir 30 documents dès le 28/10, puis me les donner (URL + fichier) pour que je remplisse le registre et l'index. Dans le flux A, ne garder que US18, US19 et l'essai à blanc.
2. **Important : une règle qui favorise les modèles probabilistes par construction, et qui n'est pas aveugle.**
   - **Constat** (`preenregistrement_choix_modele.md` §1 et §2) :
     - Ridge, le meilleur sur ST (0,3355), est exclu faute d'intervalle préenregistré ;
     - les RMSE de Ridge et de LightGBM étaient connus avant la rédaction de la règle ;
     - le GRU l'emporte avec un rang moyen de 1,33, grâce à un écart de 0,0014 t/ha sur S, bien plus petit que l'incertitude.
   - **Pourquoi c'est un problème** : un jury peut juger le choix fragile.
   - **Option recommandée** : garder la règle telle quelle (elle est figée), mais **écrire ces limites** dans L4. Le résultat sur T sera de toute façon rapporté avec la référence par culture.
3. **Important : sous-couverture hors domaine et sur le Maïs.**
   - **Constat** (`US17_calibration.md`) : sur ST, la couverture calibrée est de 0,675 (LightGBM) et 0,734 (GRU). Le Maïs hors zone est couvert à 0,34 à 0,42. Sur D, LightGBM est sur-couvert (0,862).
   - **Pourquoi c'est un problème** : 2025 porte sur des parcelles connues, donc T ressemble plutôt à S ou R qu'à ST, mais rien ne le garantit. OS4 (76 à 84 % sur 2025) n'est pas acquis.
   - **Option recommandée** : ne rien changer avant T, puisque la calibration est préenregistrée. Signaler dans L4 que la calibration par culture (Mondrian) est une piste d'amélioration non testée.
4. **Secondaire : écarts à la consigne, tous signalés.**
   - Colonne `date_publication` ajoutée au registre RAG (COR-02).
   - GRU calibré aussi sur ST (information en plus).
   - Un seul contrôle pour deux commits successifs (`244b47c` et `33b6578`).
   - **Option recommandée** : valider ou demander l'annulation de chaque écart.
5. **Statuts Jira à changer** (à faire par toi) :
   - US13 (AGRO-27), US14 (AGRO-28), US15 (AGRO-29), US16 (AGRO-30) et US17 (AGRO-31) → « Terminé », sous réserve de ta revue ;
   - US20 (AGRO-23) → « En cours » (squelette seulement) ;
   - US30 (AGRO-43, matrice) → reste « En cours ».

**Questions pour Saliou** (une phrase suffit pour chacune) :
1. Confirmes-tu le GRU comme modèle final, résultat mécanique de la règle préenregistrée, avant l'évaluation unique sur T ?
2. Gardes-tu la décision « GRU sur S et D seulement », maintenant qu'il a aussi été évalué et calibré sur ST pour la règle ?
3. Quand peux-tu fournir les documents du corpus (URL et fichiers) pour US20 ?
4. Valides-tu la colonne `date_publication` ajoutée au registre (COR-02) ?
5. Quelles réponses donnes-tu aux 5 questions de conception du RAG ci-dessus (embedding, découpage, citations, refus, mode hors ligne) ?
