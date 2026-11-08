# Rapport d'exécution — consigne 34 (validations de T et corrections)

> Exécutée le 07/11/2026 sur la branche locale `AGRO-43-US30-validations-et-corrections`, partie de `AGRO-39-US26-design-sobre` (`afdd0b2`).
> - **Aucun appel à Google.** T non relancée, 2025 non relue, index RAG non reconstruit. **Aucun push, aucune PR.** Manifeste identique. Clé jamais lue ni affichée.
> - `git diff --stat afdd0b2 HEAD` ne touche ni `src/`, ni `dashboard/`, ni `tests/`, ni `scripts/`, ni `docs/rag/`, ni `docs/protocoles/`. `rag/agent.py` et les textes envoyés au LLM sont intacts ; la colonne `validation_po` aussi.
> - La consigne nomme `docs/rapport_consigne_34.md` ; ce rapport est dans `docs/consignes/`, comme l'exige CLAUDE.md et comme tous les autres.

## À lire d'abord

1. **P1 conformes : 59 → 70 sur 144 (48,6 %).** Le seuil de 70 % du cahier des charges, soit environ 101, n'est pas atteint.
2. **Aucun test de protection de T n'a bloqué.** La ligne GRU × T de `US16_comparaison.csv` est remplie, et `/performance` ne sert toujours pas T.
3. **Trois écarts à connaître.** Le tableau US16 ne mélange pas brut et calibré (observation 1). La valeur de T est un artefact MLflow et non une métrique (observation 2). La limite d'EVA-04 est précisée (observation 3).
4. OS3 et OS4 ne sont pas cochés : texte factuel seulement. Leur verdict t'appartient.

## A. Matrice, ligne par ligne

Sauvegarde : `$HOME/sauvegardes/matrice_conformite_avant_consigne_34.csv`. Matrice régénérée par `docs/sources/exigences.py` (`;`, UTF-8 BOM, LF). Comparaison avec la sauvegarde : 18 lignes changées, et seulement dans `statut` et `commentaire`.

| Ligne | Statut avant | Statut après | Ce qui est écrit dans le commentaire |
|---|---|---|---|
| EF-13 | partielle | **conforme** | couverture calibrée 0,8065 (`T_resultats.md`) |
| MOD-01 | partielle | **conforme** | références 0,3471 et 0,3233 ; taux de repli sur T non rapporté |
| VAL-01 | partielle | **conforme** | une seule exécution, marqueur « termine », 367 observations, paquets 2022-2024 |
| MET-05 | partielle | **conforme** | 80,65 % (brute 76,29 %) ; où se trouve la valeur dans le tableau et dans MLflow |
| DEC-D03 | partielle | **conforme** | empreinte `a01ff80a…2058` identique avant et après T |
| INC-01 | partielle | **conforme avec limite écrite** | couvertures par culture et pinball ; Niébé 0,85 et Sorgho 0,75 hors cible, 40 lignes chacun ; ST 0,734 |
| EF-11 | partielle | **partielle** | « Ridge et LightGBM non évalués sur T ; les 4 familles ne sont comparées que sur S, D et ST », et les RMSE de T |
| L3 | à réaliser | **conforme** | preuves de l'audit |
| STK-08 | à réaliser | **conforme** | preuves de l'audit |
| STK-09 | à réaliser | **conforme** | preuves de l'audit |
| ENV-02 | à réaliser | **conforme** | preuves de l'audit |
| AGT-01 | partielle | **conforme** | schéma valide, 5 sur 5 |
| EVA-04 | à réaliser | **partielle** | critère différent de celui d'AGT-01 ; 5 sur 5 ; limite du profil unique |
| OS3 | à réaliser | inchangé | « T évaluée une fois le 06/11/2026 », non coché |
| OS4 | à réaliser | inchangé | « T évaluée une fois le 06/11/2026 », non coché |
| EF-20 | conforme | inchangé | « tant que T est scellé » retiré |
| MET-02 | conforme | inchangé | « à l'évaluation finale » remplacé par le fait |
| SCR-12 | conforme | inchangé | « commits presque quotidiens (13 jours sur 14) » |

**EVA-04 :** son critère est « Valeur mesurée rapportée ; cible au moins 4 sur 5 ». Celui d'AGT-01 est « Schéma JSON valide ; >= 4/5 appels corrects (EVA-04) ». Ils ne sont pas identiques, donc la ligne reste partielle, comme le prévoit la consigne.

**Non modifiées, comme décidé :** RAG-01 (reste partielle) ; MET-06, biais, H3 et découpage par département (restent non mesurés sur T) ; `validation_po`.

**Nouveau compte des P1 :** conforme 70, partielle 26, à réaliser 43, bloquée 2, en cours 2, non conforme 1 (`scripts/compter_p1.py` : 70 / 144, 48,6 %).

## Ce qui reste bloqué ou ouvert

| Ligne | Ce qui manque |
|---|---|
| OS3 | ton verdict, et D-05 (lecture de la cible) reste PROPOSÉE. Valeur : gain de 40,6 % sur la référence département × culture |
| OS4 | ton verdict. Valeur : couverture 0,8065, rapportée aussi par culture |
| EF-11 | Ridge et LightGBM sur T : impossible, T ne se relance pas |
| MET-06 | R, ST et T ; T ne sera pas relue |
| RAG-01 | fragments illisibles de S12 ; index non reconstruit |
| DON-06, USG-01, SCR-07, RDU-01, DEC-D25 | P1 bloquées, en cours ou non conformes, hors de cette consigne |

## B et C. Autres décisions et corrections (commit 0a1f23a)

- **Gain GRU sur ST** : `US16_gain_reference.csv` n'est pas touché ; les deux fichiers sont cités dans `rapport_materiaux.md`.
- **SCR-12** : le dossier Scrum ne disait pas « commits quotidiens ». La formule est écrite dans la ligne SCR-12 de `docs/scrum/rituels.md` et dans la matrice.
- **C1, `US16_comparaison.csv`** : ligne GRU × T remplie. Le statut devient « évalué une seule fois le 06/11/2026 (hors API) », et non « évalué ». Ainsi, tout filtre sur « évalué » continue d'écarter T, en plus du filtre sur les protocoles.
- **C2, capture C02** : le message apparaît à la tentative de connexion.
- **C3, `limites_et_perspectives.md`** : les 6 limites sont ajoutées dans une section datée.

## Commits (chacun après un contrôle Docker vert)

| Commit | Message |
|---|---|
| 0a1f23a | AGRO-43 US30: valeurs de T, capture C02, limites et dossier Scrum |
| c7e3342 | AGRO-43 US30: matrice, décisions de Saliou sur T et sur l'audit |
| (suivant) | AGRO-43 US30: consigne 34 et rapport d'exécution |

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
TOTAL                                            2609     20    99%
810 passed in 616.05s (0:10:16)
All checks passed!
Success: no issues found in 38 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **`US16_comparaison.csv` : les colonnes sont en quantiles bruts, `T_resultats.md` en calibré.**
   - Sur S, `couverture_80` vaut 0,7411 (brute), alors que la couverture calibrée est 0,804. Y écrire 0,8065 aurait mélangé deux grandeurs.
   - J'ai donc mis la brute (0,7629) dans `couverture_80`, laissé vides `pinball_q10`, `pinball_q90` et `largeur_80`, et écrit les valeurs calibrées dans la colonne `source`. `mape_n_exclues` (0) vient de `T_evaluation_unique.json`.
   - Option recommandée : garder cette ligne ainsi, et citer `T_resultats.md` dans le rapport.
2. **MET-05 : dans MLflow, la valeur de T n'est pas une métrique.**
   - L'exécution `evaluation-unique-T` n'a aucune métrique ; le script n'enregistre qu'un artefact, `T_evaluation_unique.json`, que j'ai vu présent. `mlruns/` n'est pas versionné.
   - J'ai appliqué ta décision et écrit ce fait dans le commentaire. Le critère « dans MLflow » n'est donc tenu qu'au sens large.
   - Option recommandée : le dire si le jury ouvre MLflow.
3. **La limite d'EVA-04 était inexacte telle quelle.** Les 5 questions visent 5 parcelles et 3 dates, avec un compte producteur. J'ai gardé ta formule en précisant « dans chaque question » et en donnant ces nombres ; même précision dans `limites_et_perspectives.md`.
4. **Écran de connexion, API arrêtée : le message renvoie à un bouton absent.** `client_api.py:15` dit de cliquer sur « Réessayer », mais `dashboard/Accueil.py:27` affiche seulement l'erreur. Je ne l'ai pas corrigé (« aucun autre changement ») ; la fiche C02 le signale. Option recommandée : ne pas montrer cet état au jury, ou retirer cette fin de phrase avant le gel.
5. **Textes périmés laissés en place, hors périmètre.**
   - `US16_comparaison.csv` : 4 autres lignes T disent encore « scellé » (2 références, Ridge, LightGBM).
   - `US16_comparaison.md`, `rapport_materiaux.md` (§ 3, « T attendu ») et `matrice_T_propositions.md` (« propositions ») ne sont pas à jour.
   - LLM-01 et EF-32 disent encore que EVA-04 n'est pas mesuré.
   - La copie HTML du notebook affiche encore l'ancien statut de la ligne GRU × T.
   - Option recommandée : les reprendre dimanche, sauf la matrice, que je peux corriger sur consigne.

**Questions pour Saliou** :
1. OS3 et OS4 : quel verdict, et D-05 est-elle validée ?
2. Les 4 autres lignes T de `US16_comparaison.csv` : références remplies et « non évalué » pour Ridge et LightGBM, ou rien ?
3. Le message « Réessayer » de l'écran de connexion : corrigé avant le gel ou laissé ?
4. GF-03 : quel jour pour l'essai de plus (2 ou 3 appels, à autoriser par écrit) ?
5. Relis-tu `evaluation_reference_eval-v1c-agent_relecture.csv` (Q15 et Q19) ?
6. Consigne 33 : captures par toi ou Playwright après le gel ? Le rendu, notamment le bandeau jaune, te convient-il ?
