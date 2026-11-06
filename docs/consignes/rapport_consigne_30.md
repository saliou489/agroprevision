# Rapport d'exécution — consigne 30 (évaluation unique sur T, 2025)

> Exécutée le 06/11/2026 sur la branche locale `AGRO-38-US25-evaluation-T`, partie de `AGRO-38-US25-corrections-et-notebook` (`d7e794e`).
> **Ordre écrit de Saliou, dans le message de lancement** : « Je donne l'ordre écrit de lancer l'évaluation unique sur T (2025), une seule fois, avec les paquets désignés dans pret_pour_T.md. »
> - **T évaluée une seule fois** (16:22 UTC), réussie du premier coup. Aucun réglage, aucun second essai, aucun choix sur T.
> - **Aucun appel à Gemini. Aucun push, aucune PR.**
> - Manifeste identique, empreintes des deux paquets inchangées. `docs/matrice_conformite.csv` non modifiée.

## À lire d'abord

| GRU « tout » (principal) | Valeur sur T |
|---|---|
| RMSE | **0,2063 t/ha** |
| MAE | 0,1487 t/ha |
| R² | 0,8146 |
| Couverture calibrée à 80 % (cible 76 à 84 %) | **0,8065** |
| Gain sur la référence département × culture | 40,6 % [35,5 ; 45,5] |
| Gain sur la référence culture | 36,2 % [31,4 ; 41,4] |

- Tous les chiffres, par culture, avec les références et S, D, ST à côté : [T_resultats.md](docs/resultats/T_resultats.md).
- Le script ne calcule **ni le biais, ni la production totale**, et n'a pas sauvegardé ses prédictions : ces deux points sont marqués « non calculé » (observation 3).
- Je ne donne aucun verdict de matrice. Les constats ci-dessous sont des écarts mesurés, pas des explications certaines.

## Étape A — avant le lancement

1. **Ordre écrit** : présent, mot pour mot.
2. **Arbre Git** : `git status -sb` copié avant la fiche :
   ```
   ## AGRO-38-US25-evaluation-T
   ?? docs/consignes/consigne_30_evaluation_T_unique.md
   ?? docs/consignes/consigne_31_appels_reels_controles.md
   ```
   Fichiers suivis propres ; les deux consignes non suivies n'y comptent pas (`--untracked-files=no`, comme dans le script). Après le commit de la fiche, la même sortie.
3. **Scripts relus avant tout lancement** : `evaluer_T_unique.py` et `verifier_paquets_T.py`. `git log f44608e..HEAD` sur `data`, `docs/protocoles`, `docs/modeles`, les modules de modélisation et les deux scripts de T : **vide**.
4. **Essai à blanc, ajouté de ma propre initiative, non demandé par la consigne** : les tests couvrent les garde-fous, mais pas le code qui suit le marqueur « commence ». Une erreur à cet endroit aurait brûlé l'unique exécution.
   - J'ai fait tourner `main()` sans 2025 : dépôt monté en lecture seule, `--network none`, lignes de 2025 retirées (`annee < 2025`, comme `final.charger_jeu_sans_2025`) dans un dossier temporaire, 2024 en faux test, vérification d'empreintes des paquets neutralisée.
   - Résultat : `marqueur : etat: termine`, deux fichiers de sortie écrits, base MLflow créée.
   - Les chiffres de cet essai n'ont pas été affichés et n'ont aucune valeur (les paquets ont appris sur 2024). Rien n'est resté dans le dépôt. Le script se trouve seulement dans le dossier temporaire de la session.
5. **Fiche des paquets** : ancienne fiche archivée sous `fiche_relecture_paquets_T_2026-11-05.md`, nouvelle fiche du **06/11/2026 à 16:05 UTC, commit `d7e794e` : « TOUT EST CONFORME »**. Commit 5a95961. Le seul commit entre la fiche et T est celui de la fiche elle-même.
6. **Dernier contrôle avant lancement** :
   ```
   678 passed in 789.76s (0:13:09)
   All checks passed!
   Success: no issues found in 37 source files
   Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
   ```
   Marqueur `T_deja_evalue.txt` absent, vérifié juste avant.

## Étape B — le lancement (une seule fois)

Commande exacte de `pret_pour_T.md` §2 :
```sh
docker compose --profile dev run --rm --no-deps dev python scripts/evaluer_T_unique.py --evaluation-unique-confirmee-par-saliou \
    --principal artefacts/gru-tout-2022-2024-8334c7d --secondaire artefacts/gru-sans_parcelle-2022-2024-8334c7d
```
Lancée à 16:21:40Z, code de sortie **0**, terminée à 16:22:23Z. Sortie complète :

```json
{
  "date_utc": "2026-11-06T16:22:17Z",
  "commit": "5a959615089007b4104f7442f6d56ebf6c20d5c7",
  "sha_manifeste": "a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058",
  "declaration": "preenregistrement_variante_sans_parcelle.md",
  "n_test": 367,
  "regle": "principal = GRU « tout » ; aucun choix sur T",
  "resultats": {
    "principal_gru_tout": {
      "n_test": 367,
      "rmse": 0.20628211575819222,
      "mae": 0.14867508912671162,
      "r2": 0.8145712144143311,
      "rmse_relatif_pct": 18.41504437610076,
      "mape_pct": 14.458193433779673,
      "mape_n_exclues": 0,
      "pinball_q10": 0.032058553874200306,
      "pinball_q50": 0.07433754456335581,
      "pinball_q90": 0.03578467385593487,
      "couverture_80": 0.8065395095367848,
      "largeur_80": 0.5075997704641046,
      "couverture_80_brute": 0.7629427792915532,
      "Q": 0.020071020126342765,
      "version": "gru-tout-2022-2024-8334c7d",
      "gain_sur_reference_culture": {
        "gain_pct": 36.18997949074917,
        "ic95_bas_pct": 31.406753301257602,
        "ic95_haut_pct": 41.398506339739285,
        "n_grappes": 367,
        "n_tirages": 2000
      },
      "gain_sur_reference_departement_culture": {
        "gain_pct": 40.577611603010375,
        "ic95_bas_pct": 35.50490534742283,
        "ic95_haut_pct": 45.467795964025456,
        "n_grappes": 367,
        "n_tirages": 2000
      }
    },
    "secondaire_gru_sans_parcelle": {
      "n_test": 367,
      "rmse": 0.20432925558838605,
      "mae": 0.1497855865494107,
      "r2": 0.8180654816808269,
      "rmse_relatif_pct": 18.24071027760113,
      "mape_pct": 14.665235730839266,
      "mape_n_exclues": 0,
      "pinball_q10": 0.031065713179014038,
      "pinball_q50": 0.07489279327470535,
      "pinball_q90": 0.03623464119051068,
      "couverture_80": 0.8038147138964578,
      "largeur_80": 0.5159271184677002,
      "couverture_80_brute": 0.7574931880108992,
      "Q": 0.017776506423950234,
      "version": "gru-sans_parcelle-2022-2024-8334c7d",
      "gain_sur_reference_culture": {
        "gain_pct": 36.794065051094606,
        "ic95_bas_pct": 32.070353764008566,
        "ic95_haut_pct": 41.19436293914301,
        "n_grappes": 367,
        "n_tirages": 2000
      },
      "gain_sur_reference_departement_culture": {
        "gain_pct": 41.14015971857877,
        "ic95_bas_pct": 35.74589980425888,
        "ic95_haut_pct": 46.269506263465104,
        "n_grappes": 367,
        "n_tirages": 2000
      }
    },
    "reference_culture": {
      "n_test": 367,
      "rmse": 0.3232754261978125,
      "mae": 0.22884320795514004,
      "r2": 0.5445933315735428,
      "rmse_relatif_pct": 28.859173260148136,
      "mape_pct": 24.754704473933945,
      "mape_n_exclues": 0
    },
    "reference_departement_culture": {
      "n_test": 367,
      "rmse": 0.3471454468979954,
      "mae": 0.24756943582482788,
      "r2": 0.47485776677822766,
      "rmse_relatif_pct": 30.990077768455492,
      "mape_pct": 25.8308066760399,
      "mape_n_exclues": 0
    }
  }
}
```

Marqueur :
```
etat: termine
date_debut_utc: 2026-11-06T16:22:12Z
commit: 5a959615089007b4104f7442f6d56ebf6c20d5c7
principal: gru-tout-2022-2024-8334c7d
secondaire: gru-sans_parcelle-2022-2024-8334c7d
date_fin_utc: 2026-11-06T16:22:17Z
Ce fichier interdit toute nouvelle exécution. Une relance (par exemple après un échec survenu après l'état « commence ») exige une décision écrite de Saliou, consignée dans docs/decisions_et_ambiguities.md, AVANT de supprimer ce fichier.
```

## Étape C — consignation et vérifications

- **Commit des résultats bruts** (c6d7deb) : `T_evaluation_unique.json`, `T_evaluation_unique_par_culture.csv`, marqueur.
- **`tests/test_evaluer_T.py` modifié, à ta connaissance** : `test_marqueur_absent_dans_le_depot` était faux par construction après T. Il est remplacé par `test_marqueur_termine_et_seconde_execution_refusee`, qui vérifie l'état « termine » et le refus d'une seconde exécution par `verifier_autorisation`, sans rien relancer.
- **Une tentative de commit a été bloquée** par le contrôle (erreur de collecte) : mon heredoc avait cassé ce test. Corrigé, puis contrôle complet refait. T n'a pas été relancée.
- **`docs/resultats/T_resultats.md`** (805b3c9) : phrase de tête demandée, chiffres tels quels, comparaison S, D, ST, critères comparables sans verdict. Produit par `scripts/consigner_resultats_T.py`, qui ne lit que des fichiers de résultats.
- **Vérifications après T** :
  | Contrôle | Résultat |
  |---|---|
  | Marqueur | `etat: termine`, début 16:22:12Z, fin 16:22:17Z, commit `5a95961` |
  | Exécution MLflow | `evaluation-unique-T`, statut `FINISHED`, `86ae22a4db6841e79b3c6211735ca67e`, tags story `T`, commit et manifeste |
  | Manifeste | `a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`, identique |
  | Paquets | empreintes `be4c82077790a285…` et `73311898507d0274…`, égales aux métadonnées commitées |

## Critères chiffrés comparables (sans verdict)

| Exigence | Seuil ou attendu | Valeur sur T |
|---|---|---|
| MET-01 | aucun seuil chiffré | RMSE 0,2063 ; MAE 0,1487 |
| MET-02 | aucun seuil chiffré | RMSE relatif 18,42 % ; MAPE 14,46 % |
| MET-03 | aucun seuil chiffré | R² 0,8146 |
| MET-04 | aucun seuil chiffré | pinball q10 0,0321 ; q50 0,0743 ; q90 0,0358 |
| MET-05, EF-13 | couverture 76 à 84 % | 0,8065 (brute 0,7629) |
| MET-06 | aucun seuil chiffré | non calculée par le script |
| INC-01 | couverture 2025 et par culture, pinball | rapportées (`T_resultats.md`, § 1 et § 3) |
| OS3 (lecture D-05, à valider) | RMSE ≤ 0,75 × 0,3471, soit ≤ 0,2604 | 0,2063 |

## Commits (chacun après un contrôle Docker vert)

| Commit | Message |
|---|---|
| 5a95961 | AGRO-38 US25: fiche des paquets avant T (06/11) |
| c6d7deb | AGRO-38 US25: évaluation unique sur T (2025) |
| 805b3c9 | AGRO-38 US25: consignation des résultats de T |
| (suivant) | AGRO-38 US25: consigne 30 et rapport d'exécution |

`docs/consignes/consigne_31_appels_reels_controles.md` et `consigne_33_design_sobre_de_l_interface.md` ne sont pas de cette consigne : laissées non suivies, non lues.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
TOTAL                                            2595     20    99%
678 passed in 484.96s (0:08:04)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Écart marqué : T fait mieux que les trois protocoles hors pli.**
   - RMSE du GRU : T 0,2063 ; D 0,2199 ; S 0,2554 ; ST 0,3514. R² : T 0,8146 ; S 0,7862 ; D 0,7394 ; ST 0,6975.
   - Les références aussi sont meilleures sur T : culture 0,3233 contre 0,3669 (S), 0,3824 (D), 0,4539 (ST).
   - Pistes possibles, **aucune n'est établie** : toutes les parcelles de T ont déjà des campagnes en apprentissage (D-03), contrairement à S et ST ; 2025 peut être une année plus facile à prévoir.
   - Pourquoi c'est important : le jury peut trouver ce résultat trop beau. Présenter T seul donnerait une image trop favorable.
   - Option recommandée : dans L4, présenter T avec S, D et ST, et citer ST comme borne prudente hors zone.
2. **Le secondaire a un RMSE un peu plus bas que le principal, sans que cela permette un choix.** 0,2043 contre 0,2063, soit 0,002 t/ha ; ses intervalles de gain recouvrent presque entièrement ceux du principal. D-55 interdit tout choix sur T : le GRU « tout » reste le modèle présenté. Option recommandée : l'écrire tel quel dans L4, sans en tirer de décision.
3. **Biais et MET-06 ne sont pas mesurés, et le script n'a pas gardé ses prédictions.**
   - La consigne demandait le biais, et la production totale « si le script la calcule ». Le script ne calcule que les métriques de `metriques()` : aucun biais ni production.
   - Les obtenir exigerait de relire 2025 et de reprédire. Ce n'est pas un réglage, mais c'est une nouvelle lecture des étiquettes, que l'ordre ne couvre pas. Je ne l'ai pas fait.
   - **Pas de découpage par département non plus** : je ne peux donc pas dire si un département est très mauvais.
   - Option recommandée : les laisser « non mesurés sur T » dans L4, ou décider par écrit d'un script qui ne fait que ce calcul descriptif, sans aucune relance d'évaluation.
4. **Par culture, deux couvertures sont hors de 76 à 84 %, sur de petits effectifs.**
   - Principal : Niébé 0,85 et Sorgho 0,75, avec 40 lignes chacun ; une seule parcelle y pèse 2,5 points.
   - R² du Niébé : 0,2142, le plus faible. RMSE du Maïs : 0,3942, le plus élevé, comme sur les autres protocoles.
   - **Ce que T ne prouve pas** : une seule année ; 367 observations notées sur les 377 lignes de 2025 ; aucune comparaison avec LightGBM sur T, donc **H3 n'est pas tranchée par T** ; rien sur un département ou une année inconnus.
5. **Ce qui reste à écrire ou à revoir.**
   - **Textes de l'interface périmés** : `dashboard/Accueil.py:42` et `dashboard/pages/4_Performance.py:25` disent que 2025 « reste scellée », tout comme `src/agroprevision/api/performance.py:44` et `donnees.py:88`. La page ne montre pas T. Je n'ai rien changé (gel).
   - `docs/livrables/rapport_materiaux.md:53` dit encore « non lancé ».
   - **L4** : résultats de T, § limites, verdicts OS3 et H1 à H3.
   - **Matrice** : EF-11, EF-13, MOD-01, VAL-01, MET-05, INC-01, DEC-D03 attendaient T ; verdicts à décider par toi.
   - `docs/resultats/tri_partielles_P1.md` compte encore ces 7 lignes comme attendant T.

**Questions pour Saliou** :
1. Veux-tu que la matrice soit mise à jour pour les exigences qui attendaient T ? Une consigne devra dire quels verdicts tu valides.
2. Biais et MET-06 sur T : les laisses-tu « non mesurés », ou décides-tu par écrit un calcul descriptif (relecture de 2025, sans relance de l'évaluation) ?
3. Faut-il corriger les textes « reste scellée » de l'interface malgré le gel, et l'API doit-elle continuer à refuser 2025 ? Je recommande de garder le refus et le fait de ne pas afficher T.
4. La page Performance doit-elle afficher les résultats de T ? D-90 dit « jamais T » ; je ne l'ai pas rouvert.
5. Confirmes-tu la modification de `tests/test_evaluer_T.py` ? Elle était nécessaire pour que le contrôle reste vert après T.
