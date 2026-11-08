# Rapport d'exécution — consigne 09 (CLAUDE.md, référence département × culture, US16, décisions LLM, calendrier, matrice)

> Session de code du 27/10/2026. Toutes les sorties citées sont réelles. **Aucun push, aucune pull request.** Le protocole T (2025) n'a été ni exécuté, ni regardé.

## Branches et commits

- Étape A sur `AGRO-29-US15-gru`, puis création de `AGRO-30-US16-comparaison` à partir d'elle (`git switch -c`).
- Chaque commit a été précédé du contrôle Docker vert, exécuté avec `&&` entre les commandes.

| Étape | Commit | Message |
|---|---|---|
| A | `dce37bd` | AGRO-29 US15: CLAUDE.md (règles permanentes) |
| B | `e3d371a` | AGRO-27 US13: référence département × culture |
| C | `8aff15c` | AGRO-30 US16: tableau comparatif et MET-02/VAL-05 |
| D | `bed66b6` | AGRO-30 US16: décisions LLM et pratiques |
| E | `d0a4279` | AGRO-30 US16: calendrier corrigé |
| F | `5a6529b` | AGRO-43 US30: matrice de conformité mise à jour (consigne 09 : MOD-01, MET-02, MET-06, VAL-05, LLM) |
| Fin | (ce commit) | AGRO-30 US16: consigne 09 et rapport d'exécution |

## A. CLAUDE.md

J'ai relu le fichier et corrigé deux erreurs de fait :

1. « D-43, confirmé par l'enseignant » devient « confirmé **oralement** par l'enseignant le 27/10 ; analyse de sensibilité sans ces variables maintenue ». La confirmation n'est pas écrite.
2. « décision à consigner dans D-02 une fois la confirmation écrite reçue » contredisait l'étape D, qui demande de la consigner dès maintenant. Le texte devient « décision de Saliou du 27/10, D-02 ; confirmation écrite de l'enseignant en attente ».

J'ai vérifié le reste : la commande de contrôle, le SHA du manifeste, les fichiers cités dans « Où chercher » (tous présents) et `ensembles_de_reglage` (présent dans `src/`).

## B. Référence département × culture (MOD-01)

- `ReferenceDepartementCulture` (`src/agroprevision/models/references.py`) prédit la moyenne d'apprentissage du couple (département, culture). Si le couple est absent, elle se replie sur la moyenne de la culture, puis sur la moyenne globale. La méthode `niveau()` indique le niveau utilisé pour chaque ligne.
- Dans `evaluer`, le repli est compté (`n_repli`, `pct_repli`, colonne `niveau_reference`).
- Le département vient du **manifeste** et ne sert que de clé à cette référence. Il n'entre dans aucun jeu de variables : `jeu_d7.csv` et la liste blanche ne changent pas.
- Tests ajoutés dans `tests/test_modeles.py` :
  - couple connu, couple absent et culture absente, vérifiés sur un cas fait à la main ;
  - moyenne d'un couple recalculée sur l'apprentissage seul (D) ;
  - repli à 100 % sous S, identique à la référence par culture ;
  - refus de T.

Sortie réelle de `python scripts/run_reference_departement_culture.py` :

```
 R reference_culture              RMSE 0.3638  MAE 0.2575  R² 0.5597
 R reference_departement_culture  RMSE 0.3625  MAE 0.2620  R² 0.5606  repli 0/1101 (0.0 %)
 D reference_culture              RMSE 0.3824  MAE 0.2919  R² 0.2118
 D reference_departement_culture  RMSE 0.4068  MAE 0.3062  R² 0.1079  repli 0/378 (0.0 %)
 S reference_culture              RMSE 0.3659  MAE 0.2584  R² 0.5344
 S reference_departement_culture  RMSE 0.3659  MAE 0.2584  R² 0.5344  repli 1101/1101 (100.0 %)
ST reference_culture              RMSE 0.4527  MAE 0.3166  R² 0.4358
ST reference_departement_culture  RMSE 0.4527  MAE 0.3166  R² 0.4358  repli 361/361 (100.0 %)
```

Ce qui est écrit en clair dans `docs/resultats/US13_reference_ridge.md` (section « Correctif du 27/10 ») :
- sous S et ST, le repli est systématique par construction et le score **n'est pas informatif** ;
- sous D, le couple fait **moins bien** que la culture.

Contrôle avant le commit : 147 tests passés, ruff et mypy OK, manifeste IDENTIQUE. Ce contrôle a été lancé avec `| tail -6`, mais j'ai contrôlé le code de sortie de Docker avec `PIPESTATUS[0]` avant de commiter (voir l'observation 5). Tous les contrôles suivants ont été faits sans pipe.

## C. US16 — tableau comparatif (T exclu)

Script : `scripts/run_comparaison.py`. Fonctions pures et testées : `src/agroprevision/models/comparaison.py` et `tests/test_comparaison.py` (5 tests).

- **Prédictions réutilisées** : Ridge, LightGBM et GRU sur S et D (US15).
- **Prédictions recalculées** : Ridge et LightGBM sur R et ST. Elles retrouvent **exactement** les RMSE d'US14 :

```
 R ridge                          RMSE moyen des plis 0.2584  (US14 : 0.2584)
 R lightgbm_quantile              RMSE moyen des plis 0.2501  (US14 : 0.2501)
ST ridge                          RMSE moyen des plis 0.3327  (US14 : 0.3327)
ST lightgbm_quantile              RMSE moyen des plis 0.3679  (US14 : 0.3679)
```

- **Incident pendant l'exécution.** Le premier passage s'est arrêté sur `ValueError: MAPE indéfini : rendement observé nul ou négatif`, à cause du rendement nul de PAR0292 en 2024 (D-22). Le MAPE est désormais calculé sur les seuls rendements positifs, et la ligne exclue est comptée (`mape_n_exclues` = 1 sur R, S et ST, 0 sur D). Le test correspondant est ajouté et le second passage a abouti.
- **Fichiers produits** (`docs/resultats/`) :
  - `US16_comparaison.csv` et `.md` (modèle × protocole × culture ; T : « scellé jusqu'à l'évaluation finale » ; GRU R et ST : « non évalué ») ;
  - `US16_predictions_hors_pli.csv` ;
  - `US16_gain_reference.csv` ;
  - `US16_agregats_production.csv` ;
  - `US16_val05_d7_contre_complet.csv`.
- **Résultats** (RMSE sur les prédictions hors pli regroupées, en t/ha) :

| Modèle | R | D | S | ST | T |
|---|---|---|---|---|---|
| Réf. culture | 0,3644 | 0,3824 | 0,3669 | 0,4539 | scellé |
| Réf. dép. × culture | 0,3638 | 0,4068 | 0,3669 | 0,4539 | scellé |
| Ridge | 0,2596 | 0,2663 | 0,2601 | 0,3355 | scellé |
| LightGBM | 0,2510 | 0,1942 | 0,2568 | 0,3701 | scellé |
| GRU | — | 0,2199 | 0,2554 | — | scellé |

- **Gain sur la référence du CdC**, avec intervalle à 95 % par grappes de parcelles (sortie réelle extraite) :
  - Ridge : S 29,11 % [25,55 ; 32,92] ; D 34,53 % [28,92 ; 39,35] ; R 28,63 % [24,63 ; 32,56] ; ST 26,07 % [21,12 ; 30,59] ;
  - LightGBM : S 29,99 % [25,13 ; 35,29] ; D 52,27 % [47,43 ; 56,71] ; R 30,99 % [26,16 ; 36,20] ; ST 18,47 % [13,45 ; 23,41] ;
  - GRU : S 30,40 % [25,91 ; 34,84] ; D 45,95 % [40,91 ; 50,14].

  Le rééchantillonnage porte uniquement sur les lignes de test, sans ré-entraînement, donc sans fuite. Sa limite (variabilité du ré-entraînement non prise en compte) est écrite dans le code et dans le `.md`.
- **MET-06, agrégats sur S** (erreur sur la production totale) :
  - Ridge : −0,001 % ;
  - LightGBM : q50 sommée −3,574 %, moyenne des quantiles −2,380 % ;
  - GRU : q50 sommée −3,178 %, moyenne des quantiles −0,790 %.

  Sur D, l'ordre s'inverse : Ridge +10,075 % ; LightGBM q50 +2,946 %. J'ai consigné ce constat sans rien choisir, et la décision te revient avant US21. Les deux phrases sur les médianes sont dans le `.md`.
- **VAL-05** : série complète contre d7, avec Ridge et LightGBM sur R, D, S et ST. Le RMSE baisse de 5 à 17 % ; le résultat est étiqueté RÉTROSPECTIF, avec runs MLflow (tag `exigence = VAL-05`). Le GRU n'est pas évalué sur la série complète.
- L'interprétation en 5 lignes est à la fin de `US16_comparaison.md`.

## D. Décisions (documentation seulement)

- **`docs/decisions_et_ambiguities.md`** :
  - **D-02** : nouvelle section « mise à jour du 27/10 ». API Gemini en principal ; petit modèle local d'environ 3 B, quantifié, facultatif et désactivé par défaut (ENF-04 et repli). « Confirmation écrite de l'enseignant en attente ».
  - **ENF-02** : définition la plus stricte. Aucune mesure Gemini n'est déclarée, parce qu'il n'en existe aucune.
  - **Gemini** : « quotas, prix, conditions […] à vérifier avant l'intégration », sans aucun chiffre noté de mémoire.
  - **ENF-07** : `git check-ignore -v .env` renvoie `.gitignore:3:.env`. Je n'ai pas lu `.env`.
  - **D-43** : « confirmé oralement le 27/10 », avec l'analyse de sensibilité maintenue.
  - **D-28** : marqué appliqué. La question 8 au client est barrée.
- **`docs/plan_de_developpement.md`** : la ligne « LLM » et la tâche D-02 sont mises à jour.

## E. Calendrier

Modifications de `docs/plan_calendrier_09-11.md` :

1. Le 29/10 n'est plus « banc LLM ». Il devient : intégration de Gemini, mesure du temps de réponse (médiane, premier jeton, total) et mesure de la mémoire et de la latence du petit modèle local (ENF-04).
2. L'évaluation T quitte le 31/10 pour le **02/11**, après US17 (29/10), US18 (30/10) et un **essai à blanc complet sur S** (01/11).
3. Section « Rituels Scrum » :
   - *daily* et *burndown* chaque jour ;
   - revue et rétrospective du sprint 1 le 30/10 (15 min), clôture du sprint 1 et ouverture du sprint 2 ;
   - fins de sprint les 03/11 et 06/11 ;
   - un rappel à chaque fin de sprint.

   Les dates des sprints dans Jira sont à vérifier par toi.
4. Section « Suivi du seuil P1 » : 21/144 avant la consigne, puis **22/144 (15,3 %)**. Le seuil de 70 % correspond à environ 101.
5. Le corpus RAG (US20) est signalé comme prochaine priorité, dès que US16 et US17 sont faits.

J'ai aussi barré la ligne US16 du 28/10 (fait le 27/10) et clôturé le « point ouvert » sur le LLM, avec la mention de la confirmation écrite en attente.

## F. Matrice

Le générateur `docs/sources/exigences.py` a reçu un bloc « consigne 09 ». Sortie réelle :

```
182 {'partiellement conforme': 20, 'conforme': 24, 'à réaliser': 133, 'bloqué': 2, 'non conforme': 1, 'en cours': 2} P1: 144 {'partiellement conforme': 20, 'conforme': 22, 'à réaliser': 97, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}
```

| Exigence | Nouveau statut | Raison |
|---|---|---|
| MET-02 | conforme | Passe de « à réaliser » à « conforme » : RMSE relatif et MAPE par culture, fonction testée |
| MOD-01 | partiellement conforme | Implémentée et testée, mais pas encore calculée sur T (scellé) |
| VAL-05 | partiellement conforme | Ridge et LightGBM faits ; GRU absent |
| MET-06 | partiellement conforme | Deux estimateurs sur S et D ; ni R, ni ST, ni T |
| EF-11 | partiellement conforme | Tableau unique ; GRU absent de R et ST |
| ENF-02, ENF-04, LLM-01, DEC-D02 | inchangé (« à réaliser ») | Commentaire « décision du 27/10 » ajouté ; voir la question 4 |
| OS3, TST-03 | inchangé | Commentaires mis à jour |

Décompte P1 : **22 conformes / 144**, 20 partiellement conformes, 97 à réaliser. Seules ces 11 lignes changent dans le CSV, toujours en LF.

## Fin : sorties finales

Contrôle complet, avec couverture (`--cov`, chaîné avec `&&`), code 0 :

```
src/agroprevision/models/comparaison.py            29      0   100%
src/agroprevision/models/evaluation.py            115      0   100%
src/agroprevision/models/references.py             28      0   100%
TOTAL                                             807     12    99%
152 passed in 185.39s (0:03:05)
All checks passed!
Success: no issues found in 16 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

`git status -sb` (avant le commit du rapport) :

```
## AGRO-30-US16-comparaison
?? docs/consignes/consigne_09_US16_comparaison_et_plan.md
```

`git log --oneline -15` (avant le commit du rapport) :

```
5a6529b AGRO-43 US30: matrice de conformité mise à jour (consigne 09 : MOD-01, MET-02, MET-06, VAL-05, LLM)
d0a4279 AGRO-30 US16: calendrier corrigé
bed66b6 AGRO-30 US16: décisions LLM et pratiques
8aff15c AGRO-30 US16: tableau comparatif et MET-02/VAL-05
e3d371a AGRO-27 US13: référence département × culture
dce37bd AGRO-29 US15: CLAUDE.md (règles permanentes)
cfe473f AGRO-29 US15: consigne 08 et rapport d'exécution
bccea40 AGRO-29 US15: tests de la branche GRU d'evaluer et des pinballs internes (couverture 98 %)
aab56dd AGRO-43 US30: matrice de conformité mise à jour avec les preuves au 27/10 (EF-10 à EF-14, MOD, VAL, MET)
26a5342 AGRO-30 US16: résultats MET-06 (production par coopérative) sur S et D
ce351a5 AGRO-29 US15: résultats du GRU sur S et D, comparés à Ridge et LightGBM
3432833 AGRO-30 US16: script MET-06 sur les prédictions hors pli de S et D
6d32cab AGRO-29 US15: script d'évaluation du GRU sur S et D, comparaison à Ridge et LightGBM, MLflow
003bd28 AGRO-30 US16: MET-06, erreur sur la production totale par coopérative (fonction pure, testée à la main)
3ee7386 AGRO-29 US15: séquence NDVI d1-7 causale et GRU compact en quantiles (CPU, graine fixe)
```

## Observations et questions

1. **Grave : seuil P1 très loin, à 10 jours du gel.**
   - **Constat** : `docs/matrice_conformite.csv` compte 22 P1 conformes sur 144 (15,3 %). Il en manque 79 pour atteindre 101. Le flux B (US20 à US28 : corpus, RAG, agent, API, tableau de bord, évaluation du LLM) porte une grande partie des P1 et n'a pas commencé.
   - **Pourquoi c'est un problème** : le CdC §13.3 exige au moins 70 % de P1 couvertes.
   - **Option recommandée** : démarrer US20 dès la fin d'US17, comme prévu au calendrier. Faire aussi clarifier par l'enseignant si « couvertes » veut dire « conformes » ou « conformes et partiellement conformes » : dans le second cas, on en est à 42 sur 144.
2. **Important : le choix du modèle final pour T n'est pas préenregistré.**
   - **Constat** : `US16_comparaison.md` montre qu'aucun modèle ne domine. LightGBM est le meilleur sur D (0,194) mais le moins bon sur ST (0,370, avec un gain de seulement 18,5 % sur la référence). Ridge est le meilleur sur ST (0,336). Sur S, les trois modèles sont à égalité.
   - **Pourquoi c'est un problème** : choisir après avoir vu T reviendrait à utiliser 2025 pour choisir, ce que la règle 4 interdit.
   - **Option recommandée** : écrire avant le 01/11 une règle de choix fondée sur S, D et ST (par exemple, la meilleure moyenne de rang sur les trois), puis la commiter avant l'essai à blanc.
3. **Important : la consigne et le CdC ne désignent pas la même chose par MET-02 et VAL-05.**
   - **Constat** : la consigne parle de « MET-02 (comparaison à la référence) et VAL-05 ». Dans la matrice, MET-02 est « MAPE ou erreur relative entre cultures » et VAL-05 la comparaison « d1-7 contre série complète ».
   - **Ce que j'ai fait** : j'ai implémenté les deux sens, avec un fichier de preuve pour chacun (gain sur la référence ; RMSE relatif et MAPE ; d7 contre complet). Il n'y a pas de manque, mais les consignes futures devraient reprendre les intitulés de la matrice.
4. **Important : statut d'ENF-02, ENF-04 et LLM-01.**
   - **Constat** : la consigne les voulait en « partiel/décision ». Je les ai laissés « à réaliser », avec la décision en commentaire, car aucune mesure ni intégration n'existe. Les marquer « partiellement conforme » aurait été un statut sans preuve.
   - **Question pour toi** : gardes-tu cette option prudente ?
5. **Secondaire : écarts de méthode de ma part, déjà corrigés ou documentés.**
   - Le contrôle de l'étape B a été lancé avec `| tail`. Le code de sortie a bien été vérifié (`PIPESTATUS`), mais c'est contraire à la lettre de la règle 1. Tous les contrôles suivants ont été faits sans pipe.
   - La matrice cite encore `src/agroprevision/models/baseline.py` comme preuve attendue de MOD-01, alors que la classe est dans `references.py`. Le commentaire le dit, et la colonne d'origine n'a pas été modifiée.

**Questions pour Saliou** (une phrase suffit pour chacune) :
1. Pour les agrégats MET-06, choisis-tu Ridge, la médiane sommée ou la moyenne des quantiles (décision attendue avant US21) ?
2. Valides-tu une règle de choix du modèle final fondée sur S, D et ST, à commiter avant le 01/11 ?
3. Que veut dire « P1 couvertes » au §13.3 : conformes seulement, ou aussi partiellement conformes ?
4. Gardes-tu ENF-02, ENF-04 et LLM-01 en « à réaliser » tant qu'aucune mesure n'existe ?
5. Quelles sont les dates réelles des sprints dans Jira, pour caler les rituels Scrum ?
