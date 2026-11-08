# Rapport d'exécution — consigne 29 (corrections avant gel, notebook L3, tri des P1 partielles)

> Exécutée du 05/11/2026 au soir au 06/11/2026 (nuit), sur la branche locale `AGRO-38-US25-corrections-et-notebook`, partie de `AGRO-38-US25-demarrage-et-materiaux` (`870f3f5`).
> - **Aucun appel réel à Gemini.**
> - **Aucun push, aucune PR. T non lancé.**
> - Manifeste identique. Les trois étapes sont faites, dans l'ordre A, C puis B.

## À lire d'abord

1. **La page Performance affiche le GRU sur ST** : RMSE 0,3514, avec sa source (`US17_predictions_calibrees.csv`). La ligne était restée « non évalué » parce que le tableau US16 date d'avant D-49. Elle est recalculée par un script, sans ré-entraîner, et contrôlée sur S.
2. **En mode forcé, le bandeau dit** « Mode de secours FORCÉ pour la répétition (choix de l'utilisateur, pas une panne) : aucune requête n'est envoyée à Google. » La vraie panne garde le texte de D-75.
3. **Le notebook L3 est exécutable de bout en bout** :
   - 22 contrôles recalculés depuis les prédictions hors pli, tous dans l'arrondi de leur fichier ;
   - 31 s dans Docker sans réseau (7,6 s de calcul) ;
   - aucune étiquette de 2025 lue (testé) ;
   - le contrôle Docker l'exécute à chaque fois.
4. **Tri des 48 P1 partielles** : petit 11, moyen 8, grand 2, décision de Saliou 27. Avec toutes les actions « petit », on passerait de **43 à 54** P1 conformes (52 sans les 2 qui attendent ton jugement). Je ne conclus rien sur le seuil de 70 %.

## Étape A.1 — GRU sur ST (commit 0556e4f)

- **D'où vient 0,3514** :
  - les **361 prédictions** du GRU sur ST sont dans `docs/resultats/US17_predictions_calibrees.csv` (colonnes `modele = gru`, `protocole = ST`), écrites par `scripts/run_calibration.py` ;
  - le RMSE regroupé est dans `docs/resultats/US17_choix_modele.json` (`rmse.gru.ST = 0.3513841118140296`).
- **Pourquoi la ligne était restée « non évalué »** :
  - `US16_comparaison.csv` a été produit le 27/10 par `scripts/run_comparaison.py`, dont la constante `GRU_ABSENT` (ligne 41) écrit « non évalué (décision de Saliou : GRU sur S et D seulement) » pour R et ST (D-46) ;
  - le même jour, D-49 a ajouté ST pour la règle de choix, mais seulement dans la calibration US17 ;
  - le tableau US16 n'a jamais été regénéré.
- **Correction** : `scripts/completer_comparaison_gru_st.py`.
  - Le script recalcule les lignes GRU × ST (toutes cultures et par culture) avec la **même fonction `metriques`** qu'US16, sur les prédictions brutes, comme les autres lignes. La moyenne des plis vient de `US17_calibration_par_pli.csv`.
  - **Garde-fou** : le script refuse d'écrire si les prédictions US17 du GRU sur S ne retrouvent pas les lignes US16. Sortie réelle : « contrôle GRU sur S (US17 contre US16) : écart maximal 0.000046 ».
  - **Résultat** : `gru,ST,toutes,évalué,361.0,0.3514,…`, plus 5 lignes par culture (Maïs : RMSE 0,7596, couverture brute 0,32).
  - Diff : 7 lignes ajoutées, 2 retirées ; le reste du fichier est inchangé.
- **Lignes « non évalué » restantes** : **une seule**, GRU × R. Son motif est mis à jour : « D-49 : GRU sur S, D et ST ; R n'entre pas dans la règle de choix ». Les 6 lignes de T sont « scellé jusqu'à l'évaluation finale ».
- **Tests** :
  - `tests/test_completer_comparaison_gru_st.py` (4 tests : remplacement et ordre, refus si S ne correspond pas, refus de 2025, fichier réel égal à US17 et recalcul indépendant) ;
  - `tests/test_pages_donnees.py::test_performance_gru_sur_st_avec_sa_source` : la page affiche le GRU sur ST, l'origine « US17_predictions_calibrees.csv », et un RMSE égal à `US17_choix_modele.json`.
- `docs/resultats/US16_comparaison.md` : la case ST du GRU vaut 0,351, avec une note ² datée.

## Étape A.2 — bandeau du mode forcé (commit 5655679)

- `src/agroprevision/interface/assistant.py` : la constante `BANDEAU_FORCE` est ajoutée. En mode forcé, elle **remplace** `BANDEAU_SECOURS` en tête des mentions. L'ancienne mention de fin « Répétition : … » est supprimée, car elle faisait doublon.
- `BANDEAU_SECOURS` (D-75) n'est **pas modifié** : la vraie panne l'affiche toujours.
- Un test par cas :
  - `test_bandeau_force_dit_repetition_et_aucun_envoi` ;
  - `test_vraie_panne_garde_le_bandeau_de_d75`.
  - Les 3 tests existants du mode forcé sont adaptés : 0 appel, rien en cache, un seul bandeau dans la page.
- A.3 : une phrase dans `docs/limites_et_perspectives.md` sur le passage de bibliographie de S10 pour « Quelle dose d'engrais NPK pour le mil ? ». La recherche n'est pas modifiée.
- Contrôle des deux commits : `674 passed`, ruff et mypy OK, manifeste identique.

## Étape C — notebook L3 (commits 80cc8a0 et c73c426)

- **`notebooks/agroprevision_L3.ipynb`** : 24 cellules, dont 13 de code, commité **sans sorties**. Il compte 10 sections : données, partitions, RMSE des plis, tableau US16 et gains, calibration et règle de choix, ablation, SHAP, Performance de l'API, assistant, bilan.
- **Principe** :
  - il relit `US16_predictions_hors_pli.csv`, `US17_predictions_calibrees.csv`, `US19_predictions_hors_pli.csv` et `US18_contributions.csv` ;
  - il recalcule les métriques avec le code du projet et les compare à `US14_metriques.csv`, `US15_metriques.csv`, `US16_comparaison.csv`, `US16_gain_reference.csv`, `US17_calibration_par_pli.csv`, `US17_choix_modele.json`, `US19_ablation.csv`, `US18_importance_globale.csv`, à `/performance` et aux relectures eval-v1 ;
  - une cellule `controle(...)` par tableau affiche l'écart maximal et **s'arrête** au-delà de la tolérance ;
  - il ne ré-entraîne rien et donne les commandes des scripts qui le font.
- **Sortie réelle du bilan** : « 22 contrôles, tous dans l'arrondi de leur fichier. Durée d'exécution : 7.6 s. » La règle de choix est retrouvée : rangs `{'lightgbm_quantile': 1.67, 'gru': 1.33}` → GRU. Relecture : `{'oui': 13, 'non': 5, 'partielle': 2}`.
- **Contraintes** :
  - **sans réseau** : `docker run --network none …`, durée totale **31 s**, sous les 10 minutes ;
  - **graine** : `np.random.seed(42)`, rien n'est tiré au hasard ;
  - **aucune clé** ;
  - **2025** :
    - la colonne cible n'est jamais chargée (`usecols=sans_cible`) ;
    - chaque fichier de prédictions relu est refusé s'il contient un `id_obs` de 2025 ;
    - `tests/test_notebook_L3.py` le prouve : lectures interdites absentes, fichiers relus sans 2025, notebook commité sans sorties, exécution complète.
- **nbconvert** :
  - déjà présent : `requirements.in:39`, `requirements.lock:125` (7.17.2), `nbclient` 0.11.0, `ipykernel` 7.4.0 ;
  - **aucune dépendance ajoutée**, image inchangée : 4 275 202 684 octets avant et après ;
  - le test lance l'exécution avec `nbclient`, la bibliothèque de `nbconvert --execute`.
- **Copie exécutée** : `docs/livrables/agroprevision_L3.html` (391 Ko, 0 erreur).
- **Lisez-moi** : `docs/livrables/L3_lisez_moi.md` (comment le rejouer, tolérances, ce qu'il prouve et ce qu'il ne prouve pas).
- **Clé Jira** : la consigne propose `AGRO-30 US16`. La matrice rattache L3 à « US10-US19 » et REP-04 à « US01, US13, US30 ». J'ai gardé `AGRO-30 US16`, puisque le notebook rejoue surtout le tableau comparatif (question 4).

## Étape B — tri des P1 partielles (commit e597a31)

`docs/resultats/tri_partielles_P1.md` et `.csv`, produits par `scripts/tri_partielles_p1.py`. La matrice est **lue, pas modifiée**.
- Pour chacune des 48 exigences : critère chiffré (recopié de la matrice), ce qui est déjà prouvé (fichier), ce qui manque, l'effort, si ton jugement est requis, et l'action proposée.
- **Sortie du script** : `P1 144 ; conformes 43 ; partielles 48 ; {'petit': 11, 'moyen': 8, 'grand': 2, 'décision de Saliou': 27} ; avec les « petit » : 54 ; petits sans jugement : 52`.
- **Les 11 « petit »** :
  - EF-01 : 2 tests de schéma brut ;
  - ROL-01 à ROL-05 : un test paramétré 5 rôles × 7 points d'accès, plus l'agent pour l'administrateur ;
  - ARC-01 : une page et un test « seule l'API charge un paquet » ;
  - DEC-D01 : une colonne d'étiquette « RÉTROSPECTIF » ;
  - AGT-04 : un paragraphe dans le README ;
  - ENF-07 et RAG-01 : marqués « jugement : oui » (observation 3).
- **Les 27 « décision de Saliou »** : 7 attendent l'ordre de T (EF-11, EF-13, MOD-01, VAL-01, MET-05, INC-01, DEC-D03) ; les autres demandent une lecture de critère, des appels réels ou des documents de ta part.

## Commits (chacun après un contrôle Docker vert sur son seul contenu)

| Commit | Message |
|---|---|
| 0556e4f | AGRO-36 US22: GRU sur ST dans la page performance |
| 5655679 | AGRO-39 US26: bandeau du mode de secours forcé |
| 80cc8a0 | AGRO-30 US16: notebook L3 reproductible |
| c73c426 | AGRO-30 US16: notebook rejoué et copie HTML |
| e597a31 | AGRO-35 US21: tri des exigences P1 partielles |
| (suivant) | AGRO-38 US25: consigne 29 et rapport d'exécution |

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
TOTAL                                            2595     20    99%
678 passed in 572.30s (0:09:32)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Des chiffres du notebook ne retombent pas exactement sur les tableaux : ils restent sous la borne due à l'arrondi, sans plus.**
   - Les fichiers de prédictions sont arrondis à 4 décimales, alors que les scripts ont calculé sur des valeurs exactes. Écart maximal : 6,0e-4 sur R² (référence par culture, D, Niébé, 39 lignes), pour une borne de propagation de 9,2e-4 ; RMSE relatif jusqu'à 0,005 point.
   - Autre point : **US13 et US14 donnent deux RMSE différents pour le même Ridge « tout »** (S : 0,2478 dans `US13_metriques.csv`, 0,2586 dans `US14_metriques.csv`). US13 date d'avant D-45 (`decade_max_d7` retirée).
   - Pourquoi c'est un problème : le jury compare L4 au notebook. Si L4 cite US13 pour Ridge, il trouvera un écart.
   - Option recommandée : dans L4, citer US14 et US16 pour Ridge, jamais US13. Dire en une phrase que les tolérances viennent de l'arrondi des fichiers.
2. **Le gain sur la référence du GRU sur ST n'existe pas** dans `US16_gain_reference.csv`. Seule la ligne du tableau a été complétée ; le gain demande un bootstrap à relancer.
   - La seule ligne « non évalué » restante (GRU × R) est cohérente avec D-49 et ne contredit aucun rapport.
   - En revanche, `docs/livrables/rapport_materiaux.md` (§ 3, « Incohérence à corriger ») est maintenant **périmé** sur ce point.
   - Option recommandée : corriger cette phrase des matériaux à la rédaction de L4. Si tu veux le gain GRU × ST, c'est un calcul de quelques secondes, à autoriser.
3. **Deux actions « petit » dépendent en fait de ton jugement** (`tri_partielles_P1.md`) :
   - ENF-07 : la recherche de motifs de la consigne 28 vaut-elle « scan », ou faut-il gitleaks, donc une nouvelle dépendance ?
   - RAG-01 : la date de publication de S05, S08, S09 et S10 n'est peut-être pas écrite dans les PDF.
   - Plusieurs « décision de Saliou » sont aussi des lectures de critère où la preuve existe déjà : GF-04, ENF-09, STK-04, MOD-04. Une décision de ta part suffirait.
   - Option recommandée : trancher ces lectures en une fois. Chaque « oui » ajoute un P1 conforme sans code.
4. **Le changement de bandeau modifie ce que le jury voit en répétition.**
   - Le compte rendu de démarrage du 05/11 (`docs/demo/controle_demarrage_05-11.md`) décrit encore l'ancien affichage, avec deux lignes.
   - Option recommandée : à la prochaine répétition, regarder le nouveau bandeau à l'écran. Je ne l'ai vérifié que par les tests (AppTest), pas dans le navigateur.
5. **Ce qui reste avant le gel du 06/11** :
   - ton accord pour les 9 actions « petit » sans jugement (tests et documentation, aucune nouvelle fonctionnalité) ;
   - le contrôle de l'agent avec la v1 sur Q15 et Q19 (appels à autoriser) ;
   - ta connexion avec les vrais comptes ;
   - l'ordre écrit de T (puis la fiche des paquets sur arbre propre) ;
   - la PR et la fusion dans `main` : la branche à fusionner est maintenant `AGRO-38-US25-corrections-et-notebook`.
   - Par ailleurs, le contrôle complet est plus long : le test du notebook ajoute environ 37 s.

**Questions pour Saliou** :
1. Autorises-tu, avant le gel, les 9 actions « petit » sans jugement (EF-01, ROL-01 à ROL-05, ARC-01, DEC-D01, AGT-04) ?
2. ENF-07 : la recherche de motifs suffit-elle comme « scan » ? RAG-01 : si une date n'est pas dans le PDF, que mettre ?
3. Veux-tu le gain GRU × ST sur la référence (bootstrap, quelques secondes, sans ré-entraîner) ?
4. La clé Jira du notebook te convient-elle (`AGRO-30 US16`), ou préfères-tu `AGRO-43 US30` (le rapport) ?
5. Pour la PR, pars-tu maintenant de `AGRO-38-US25-corrections-et-notebook`, qui contient tout ?
