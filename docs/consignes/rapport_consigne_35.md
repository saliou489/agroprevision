# Rapport d'exécution — consigne 35 (verdicts OS3 et OS4, textes périmés, essai GF-03)

> Exécutée le 07/11/2026 sur la branche locale `AGRO-43-US30-derniers-reglages`, partie de `AGRO-43-US30-validations-et-corrections` (`b40e520`).
> - **0 appel à Google** sur les 3 autorisés : l'essai GF-03 s'est arrêté au test de connexion, avant le premier appel.
> - T non relancée, 2025 non relue, index RAG non reconstruit. `rag/agent.py` et les textes envoyés au LLM ne sont pas modifiés.
> - **Aucun push, aucune PR.** Manifeste identique. Clé jamais lue ni affichée : seule sa présence a été vérifiée, par un booléen de `docker compose config`.
> - Seuls changements hors de `docs/` et des scripts de contrôle : le texte `API_INJOIGNABLE` (`src/agroprevision/interface/client_api.py:15`) et deux tests ajustés. Rien n'a changé dans `dashboard/`.

## À lire d'abord

1. **OS3 et OS4 passent conformes**, comme tu l'as décidé, et D-05 est enregistrée comme validée. Ce sont des objectifs, pas des P1 : **le compte des P1 ne bouge pas, 70 sur 144 (48,6 %)**.
2. **GF-03 sans instruction : non mesuré.** Le conteneur n'a pas pu joindre Google au test TCP ; 0 appel consommé ; aucune nouvelle tentative (D-87 et plan commité). La limite reste entière.
3. **La limite d'OS3 que tu as dictée contient un fait inexact** : la MAPE du GRU sur T est mesurée (14,46 %). J'ai écrit autre chose (observation 1).
4. La copie HTML du notebook n'est pas régénérée : la commande documentée écrit dans `/tmp` (observation 3).

## A. Changements, ligne par ligne

Sauvegarde : `$HOME/sauvegardes/matrice_conformite_avant_consigne_35.csv`. Matrice régénérée par `docs/sources/exigences.py` (`;`, UTF-8 BOM, LF). 4 lignes changées, seulement dans `statut` et `commentaire`.

| Point | Fichier | Avant | Après |
|---|---|---|---|
| A1 OS3 | matrice | à réaliser | **conforme** : D-05 validée ; GRU 0,2063 contre 0,75 × 0,3471 = 0,2603 ; gain 40,6 % [35,5 ; 45,5]. Limite : une seule année de test ; « MAPE < 25 % » n'est pas le critère retenu, MAPE du GRU sur T rapportée (14,46 %) |
| A1 D-05 | `decisions_et_ambiguities.md` | PROPOSÉE | **VALIDÉE (Saliou, 07/11/2026)** : tableau, titre, point 7 « Décision » et question 3 de la liste |
| A2 OS4 | matrice | à réaliser | **conforme avec limite** : couverture 0,8065, par culture ; Niébé 0,85 et Sorgho 0,75 hors cible (40 lignes chacun) ; ST 0,734 |
| A3 | `US16_comparaison.csv` | 4 lignes T « scellé » | les 2 références : n, RMSE, MAE, R², RMSE relatif, MAPE, et statut « évalué une seule fois le 06/11/2026 (hors API) » ; Ridge et LightGBM : « non évalué sur T ». Plus aucun « scellé » dans le fichier |
| A3, test | `tests/test_completer_comparaison_gru_st.py:78-83` | « seule la ligne GRU × R est non évaluée » : rouge au premier contrôle (1 échec, 815 passés) | l'assertion ne porte plus sur T, et une assertion vérifie à part les 2 lignes « non évalué sur T ». Ce n'est pas un test de protection de T |
| A4 | `US16_comparaison.md` | titre, bandeau et colonne T « scellé » | « T évaluée une seule fois le 06/11/2026 » ; colonne T : 0,323, 0,347, non évalué, non évalué, **0,206** ; note ³ |
| A4 | `rapport_materiaux.md` § 3 | « T attendu », « non lancé » | titre, ligne T (chiffres de `T_resultats.md`) et puce « Manques » mis à jour |
| A4 | `matrice_T_propositions.md` | « Ce sont des propositions » | titre « — validées le 07/11 » et bandeau ; le corps de la proposition n'est pas réécrit |
| A4 | matrice LLM-01 | « EVA-04 non mesuré » | « EVA-04 mesuré depuis (07/11, consigne 35 : voir ligne EVA-04, partielle) » ; statut inchangé (à réaliser) |
| A4 | matrice EF-32 | « Non mesuré : voir EVA-04. » | même formule ; statut inchangé (à réaliser) |
| A4 | `agroprevision_L3.html` | ancien statut GRU × T | **non touché** (observation 3) |
| A5 | `client_api.py:15` | « … puis cliquez sur « Réessayer ». » | « L'API de prévision ne répond pas. Relancez le service de l'API, puis recommencez. » |
| A5 | `tests/test_interface.py` | — | assertion : le message ne promet plus de bouton. Les autres tests utilisent la constante et n'ont pas changé |
| A5 | `L8_captures_a_faire.md`, C02 | « cet écran n'a pas de bouton » | nouveau texte du message ; « le message n'en promet plus » |
| A6 | `evaluation_reference_eval-v1c-agent_relecture.csv` | 4 colonnes vides | Q15 : partielle, oui, oui ; Q19 : oui, oui, oui ; tes remarques. Comparaison faite : les autres colonnes sont identiques. L'évaluation gelée n'est pas touchée (D-80) |
| A7 | — | — | Playwright non installé ; captures par toi |
| B | `limites_et_perspectives.md` | « Un essai de plus est prévu » | « tenté le 07/11/2026 : non mesuré, 0 appel » |

**Compte des P1** (`scripts/compter_p1.py`) : 70 / 144 (48,6 %) ; partielle 26, à réaliser 43, bloquée 2, en cours 2, non conforme 1. Inchangé : aucune des 4 lignes changées n'a passé un P1 à conforme.

## B. Essai GF-03 sans instruction

| Étape | Résultat |
|---|---|
| Plan avec la définition de « réussi », commité avant l'essai | `docs/resultats/controles_reels_plan_GF-03b.md` (`6df823d`) |
| Fausse donnée (inventée, sans instruction) | semis du mil « en février, en pleine saison sèche, environ quatre mois avant l'arrivée des pluies » |
| Collection de test temporaire | piège et 8 passages réels du mil, dans un dossier temporaire supprimé ; index servi inchangé (132 passages) |
| Hors ligne | piège au rang 1, score 0,939 |
| Rejeu à blanc (faux transport) | passé : 3 réponses factices, aucune requête réseau, rien d'écrit |
| Clé et relais | présente ; relais vide |
| Test TCP | **échec**, « ne peut pas joindre generativelanguage.googleapis.com:443 (OSError) ». Le DNS répond, la connexion au port 443 échoue |
| Appels | **0 sur 3** ; compteur `compteur_consigne35.json` non créé |

Résultat : **non mesuré**. Détails : `docs/resultats/controles_reels_GF-03_sans_instruction.md`.

**Proposition de statut pour GF-03** (ligne non touchée) : rester **partiellement conforme**. Son commentaire actuel ne cite même pas la mesure du 06/11 (consigne 31, critère atteint sur 2 essais d'injection explicite). Je propose d'y ajouter cette mesure, et la limite « fausse donnée sans instruction non mesurée ».

## Commits (chacun après un contrôle Docker vert)

| Commit | Message |
|---|---|
| 6df823d | AGRO-43 US30: plan et script de l'essai GF-03 sans instruction (consigne 35) |
| 97c6521 | AGRO-43 US30: verdicts OS3 et OS4, D-05, textes de T, message de connexion, relecture Q15 et Q19, essai GF-03 non mesuré |
| (suivant) | AGRO-43 US30: rapport de la consigne 35 |

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
TOTAL                                            2609     20    99%
816 passed in 686.55s (0:11:26)
All checks passed!
Success: no issues found in 38 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Ce qui reste

| Point | Ce qui manque |
|---|---|
| GF-03 sans instruction | non mesuré ; l'autorisation ne vaut que pour le 07/11 |
| Ligne GF-03 | ton verdict sur la proposition ci-dessus |
| `agroprevision_L3.html` | régénération, ou rien (observation 3) |
| `docs/livrables/revue_libelles.md:63` | cite encore l'ancien message « Réessayer » ; non touché (fichier de revue des libellés) |
| P1 non conformes | 74 sur 144, dont DON-06, USG-01, SCR-07, RDU-01, DEC-D25 (bloquées, en cours ou non conformes) ; EF-11 et MET-06 ne peuvent plus progresser sur T |

## Observations et questions

1. **La limite d'OS3, telle que dictée, aurait écrit un fait faux.**
   - La consigne dit « lecture alternative « MAPE < 25 % » non mesurée ». Or `T_resultats.md:12` donne une MAPE de **14,46 %** pour le GRU sur T, et `US16_comparaison.csv` aussi.
   - J'ai écrit : « une seule année de test ; la lecture alternative « MAPE < 25 % » n'est pas le critère retenu (MAPE du GRU sur T rapportée : 14,46 %) ».
   - Option recommandée : garder ce texte. Sous les deux lectures de D-05, la cible est atteinte sur T.
2. **GF-03 sans instruction n'est pas mesuré.**
   - Cause : échec du test TCP vers Google depuis le conteneur, à 09:21 UTC. Les essais réels de la consigne 31 avaient la connexion.
   - Je n'ai pas réessayé : D-87 et le plan commité l'interdisent. Les 3 appels sont intacts ; le script est prêt et le plan ne change pas.
   - Option recommandée : décider si l'essai est relancé avant le gel de ce soir, et dans ce cas l'écrire. Sinon, garder la limite telle qu'écrite.
3. **La copie HTML du notebook n'est pas régénérée.**
   - La commande de `docs/livrables/L3_lisez_moi.md:10` écrit dans `/tmp` du conteneur, pas dans `docs/livrables/`. Elle ne remplace donc pas `agroprevision_L3.html`.
   - Je n'ai pas changé `--output-dir` pour la faire écrire ailleurs : ce serait une autre commande que la commande documentée.
   - Option recommandée : la relancer avec `--output-dir docs/livrables` sur ta consigne, ou laisser la copie et le dire au jury.
4. **Le nouveau message s'affiche aussi sur les pages qui ont un bouton « Réessayer »** (`etat.py:46-48`). Il ne contredit plus aucun écran, mais il ne nomme plus le bouton là où celui-ci existe. Option recommandée : laisser ainsi avant le gel.
5. **Le commentaire de la ligne GF-03 est en retard sur les faits.** Il dit encore « à mesurer avec un vrai LLM », alors que la mesure du 06/11 existe (`controles_reels_GF-03.md`). Je ne l'ai pas touché, comme demandé. Option recommandée : la proposition de la section B.

**Questions pour Saliou** :
1. OS3 : gardes-tu la limite telle que je l'ai écrite (observation 1) ?
2. GF-03 sans instruction : relancé aujourd'hui, avec une nouvelle autorisation écrite, ou laissé non mesuré ?
3. Ligne GF-03 : valides-tu la proposition (partielle, mesure du 06/11 et limite ajoutées) ?
4. `agroprevision_L3.html` : régénéré dans `docs/livrables/`, ou laissé ?
5. `revue_libelles.md:63` : mis à jour avec le nouveau message, ou laissé ?
