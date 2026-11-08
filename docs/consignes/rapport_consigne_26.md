# Rapport d'exécution — consigne 26 (série eval-v2, paquets pour T, contrôle avant démonstration)

> Exécutée le 05/11/2026, de 11:15Z à 13:40Z environ, sur la branche locale `AGRO-38-US25-eval-v2`, créée à partir de `AGRO-33-US23-recherche-v2` (2c3aa93, poussée par Saliou ; plus le fichier de contrôle modifié dans l'arbre). **Aucun push, aucune PR.** Manifeste identique ; 2025 non lue ; **`evaluer_T_unique.py` non lancé** ; clé jamais lue ni affichée.
> Message de lancement de Saliou : « Appels réels autorisés : 22 au plus sur gemini-3.6-flash pour la série eval-v2, avec test TCP avant. D-91 et D-92 sont validées par moi le 05/11/2026. Le relais reste désactivé. » **Utilisés : 20 appels.**

## À lire d'abord

1. **Erreur de ma part dans la consigne 25, corrigée** : `scripts/mesurer_recherche_v2.py` comptait une question réussie dès qu'**un** document attendu était dans les 3 premiers ; eval-v1 exige **tous** les documents attendus. Recalcul avec la règle de eval-v1 : v1 13, (a) nettoyage 14, **(b) passages courts 14 (gagne Q08 et Q13, PERD Q20)**, (c) titre 13, a + b + c 14 sur 16. Le « 15 sur 16, aucune régression » de la consigne 25 était faux. **Tu as validé D-91 sur ce chiffre faux** : je ne l'ai pas changée, je te demande de la reconfirmer (question 1). La série réelle confirme : Q20 sans S11.
2. **Série eval-v2** : 20 appels (11:16Z-11:21Z), 19 réponses, **Q12 en erreur 503** (« high demand ») ; ce n'est ni un échec de connexion ni un quota par jour, la série a continué ; **Q12 non reposée** (à toi de décider). Changements de mode : Q08 et Q13 répondues (favorable) ; **Q01 et Q16 deviennent « Je ne sais pas »** (défavorable) ; Q12 erreur.
3. **Paquets pour T** : fiche refaite le 05/11 à 12:45 UTC sur un arbre propre : **TOUT EST CONFORME, identique au 29/10** sauf la ligne de date et de commit. `pret_pour_T.md` écrit. **T non lancé.**
4. **Ton `.env` n'est pas prêt pour la démonstration** : `AGRO_JWT_CLE` et `AGRO_PAQUET` absentes, `config/comptes_demo.json` absent, **`AGRO_GEMINI_MODELES_RELAIS` non vide** (présence vérifiée sans lire de valeur).
5. **Quota** : la série a pris 20 appels, soit tout le quota gratuit lu pour la journée : ni captures ni répétition avec appels ce jour.

## Étape A — contrôle et décisions (commits 4982f6e, 727598a)

- `docs/rag/questions_controle_v2.csv` commité tel que tu l'as modifié.
- D-91 et D-92 : statut « VALIDÉE par Saliou le 05/11/2026 », d'après ton message.
- D-91 complétée : (1) **les questions de contrôle C03, C04, C06 partagent un passage avec Q13, Q13, Q18** ; vérifié dans les mesures : en v2, C04 et C06 retrouvent exactement les mêmes passages que Q13 et Q18, C03 le passage voisin (S06 p. 4-5, recouvrement de 50 mots) ; le gain du contrôle (C04) n'est donc pas une preuve indépendante ; (2) la **correction** de la mesure (ci-dessus), avec « choix à reconfirmer par Saliou ».
- `docs/resultats/recherche_v2.md` et `recherche_v2_mesures.md` / `.json` régénérés avec la bonne règle ; l'ancien texte faux est remplacé et la correction est écrite en tête.

## Étape B — série eval-v2 (commits f46087f, 5939b4e)

- Test TCP à 11:15:46Z : ok (0,25 s). Commande (11:16:06Z → 11:21:37Z, code de sortie 1 à cause de Q12) :
  `docker compose --profile fumee run --rm -e AGRO_GEMINI_MODELE=gemini-3.6-flash -e AGRO_GEMINI_REFLEXION=low -e AGRO_GEMINI_MODELES_RELAIS= fumee python scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v2 --appels-max 22`
  Le script acceptait déjà un nom de série distinct : aucune correction. Seuil inchangé (0,80), rien changé pendant la série ; eval-v1 non touchée.
- **Mesures** (`docs/resultats/evaluation_reference_eval-v2.md` et `.csv`, avec la phrase « mesure sur le système v2 ; Q08, Q13, Q17 ont servi à régler la recherche : résultat optimiste ») :

| Mesure | eval-v1 | eval-v2 |
|---|---|---|
| Répondues | 20 (après reprises) | 19 (Q12 : 503) |
| Modes | chaîne 11, agent 2, refus de forme 1, refus du LLM 6 | chaîne 11, agent 2, refus du LLM 6, erreur 1 |
| Document attendu dans le top 3 | 13 sur 16 (Q08, Q13, Q17 manqués) | 13 sur 15 répondues (Q17, Q20 manqués) |
| Temps total : médiane / p95 | 4,505 s / 49,075 s | 4,544 s / 50,111 s |
| Sans le limiteur : médiane / p95 | 3,968 s / 8,080 s | 3,516 s / 9,949 s |
| Jetons d'entrée (questions posées) | 52 376 | 27 249 (passages plus courts) |

- **Comparaison** (`docs/resultats/comparaison_eval-v1_eval-v2.md`, `scripts/comparer_series.py`) : 5 changements de mode (Q01, Q08, Q12, Q13, Q16) ; 6 changements de documents cités (Q01, Q08, Q13, Q14, Q16, Q19 ; les pages seules ne comptent pas, elles changent presque toutes avec le découpage). Aucun verdict sur le texte.
- **Q19** : l'agent n'a appelé **aucun outil**, **aucune source** affichée ; réponse : « Désolé, je ne peux pas fournir de prévisions pour l'ensemble d'un groupement ou d'une coopérative, ni la liste de leurs parcelles. Je n'ai pas accès à ces informations. »
- **Q15** : **oui, il demande la date** cette fois : « … au format PAR suivi de quatre chiffres, ainsi que la date souhaitée pour la prévision. » (En `eval-v1b-correction`, il ne la demandait pas : le texte varie d'un passage à l'autre.)
- **Fiche de relecture** (`..._eval-v2_relecture.md` et `.csv`, 20 questions, 4 colonnes vides), en tête **« À relire en priorité » : Q01, Q05, Q08, Q12, Q13, Q14, Q15, Q16, Q17, Q19, Q20**.

## Étape C — paquets pour T (commit 4ca3e4a), SANS lancer T

- `scripts/verifier_paquets_T.py` relu avant d'être lancé : il ne lit que les métadonnées, les octets des paquets (sans les charger), l'état Git, le marqueur et des empreintes ; **il ne lit aucune donnée, donc aucune étiquette de 2025**, et n'écrit que la fiche.
- Premier essai à 12:29Z sur un arbre non propre (un commit avait échoué) : « REFUS » à cause du seul « arbre Git propre » ; fiche restaurée, relancée à 12:45Z sur un arbre propre : **TOUT EST CONFORME**.
- Ancienne fiche archivée : `docs/resultats/fiche_relecture_paquets_T_2026-10-29.md`. `diff` : **seule la ligne de date et de commit diffère**. Identiques : noms, empreintes, métadonnées et variables des deux paquets, années 2022 à 2024, empreintes du manifeste et des préenregistrements, marqueur absent. Depuis le 29/10, **aucun des 104 commits** ne touche les données, les protocoles, les métadonnées des modèles, le code de modélisation ni les scripts de T.
- `docs/resultats/pret_pour_T.md` : conditions, commande exacte (non lancée), ce que le script écrit (`T_evaluation_unique.json`, `T_evaluation_unique_par_culture.csv`, une exécution MLflow, le marqueur « commence » puis « termine ») et ses refus (sans drapeau ; marqueur présent, même après un échec ; manifeste ou déclaration changés ; paquets non désignés).

## Étape D — contrôle avant démonstration (commit a40e903)

- Vérifié par `docker compose config` (ce que reçoivent les services), **sans lire `.env` ni afficher de valeur** : `AGRO_JWT_CLE` **absente**, `AGRO_PAQUET` **absente**, `AGRO_GEMINI_CLE` présente (`interface` et `fumee`), `AGRO_GEMINI_MODELES_RELAIS` **non vide** pour `fumee` (donc renseignée dans `.env`) mais forcée à vide dans `interface` ; ports résolus 8010 et 8511 ; la présence de `AGRO_API_PORT` et `AGRO_INTERFACE_PORT` dans `.env` n'est pas vérifiable sans lire le fichier. `config/comptes_demo.json` **absent**. Ports 8010 et 8511 libres (`docker ps` : `project_hospital` sur 8000 et 8501).
- `docs/demo/liste_controle_avant_demo.md` : état, commandes (comptes, clé, `AGRO_PAQUET`, relais vide), test TCP, ordre des écrans, budget du jour.

## Étape E — matrice, calendrier, Jira (commit 6194d3c)

- **Matrice inchangée** : aucune modification due à eval-v2 avant ta relecture ; rien d'autre de nouveau n'est prouvé par un test (P1 : 42 conformes, 48 partielles, 49 à réaliser).
- Calendrier : ligne du 05/11 midi (J-1 du gel) et plan chiffré jusqu'au 10/11.
- **Jira, pour toi** : rien de nouveau à fermer ; AGRO-38 (US25) reste « En revue » jusqu'à ta relecture de eval-v2.

## Commits (9, chacun après un contrôle Docker vert, sur son seul contenu)

| Commit | Message |
|---|---|
| 4982f6e | AGRO-33 US23: questions de contrôle validées par Saliou |
| 727598a | AGRO-33 US23: D-91 et D-92 validées ; correction de la mesure de la recherche v2 |
| f46087f | AGRO-38 US25: série eval-v2 |
| 5939b4e | AGRO-38 US25: fiche de relecture eval-v2 |
| 4ca3e4a | AGRO-38 US25: vérification des paquets avant T |
| a40e903 | AGRO-38 US25: liste de contrôle avant la démonstration |
| 6194d3c | AGRO-35 US21: calendrier à J-1 du gel |
| (suivant) | AGRO-38 US25: consigne 26 et rapport d'exécution |

Écart : un commit en plus (727598a, la correction de la mesure). Le commit de la série a d'abord échoué au contrôle (une ligne trop longue, `ruff E501`) ; corrigé, recontrôlé, puis commité.

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=comparer_series --cov=mesurer_recherche_v2 --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/comparer_series.py                         56      0   100%
scripts/mesurer_recherche_v2.py                    60      1    98%
TOTAL                                            2704     21    99%
664 passed in 461.57s (0:07:41)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **La v2 a deux effets défavorables sur des questions jugées exactes en v1.**
   - **Q01 (quantité de semences) et Q16 (arrachage et humidité)** répondent maintenant « Je ne sais pas d'après les documents disponibles » alors que S08 est dans les passages retrouvés : avec des passages de 150 à 250 mots, la phrase utile n'est plus dans les passages renvoyés (probable, non vérifié passage par passage).
   - **Q20** perd S11 (repère du 25 juin que tu voulais voir cité).
   - Le gain (Q08, Q13 répondues) est fait de questions qui ont servi à régler. Bilan net sur les questions jugées : +2 répondues, −2 répondues, Q20 moins bien sourcée.
   - Option recommandée : reconsidérer D-91 (question 1) ; (a) nettoyage seul atteignait le même score de recherche sans perdre Q20, mais il n'a pas été mesuré en réel.
2. **La mesure de la consigne 25 était fausse, et tu as validé dessus.** Erreur de règle de comptage de ma part (un document au lieu de tous). Corrigée et écrite dans D-91 et `recherche_v2.md`.
3. **Le quota du 05/11 est épuisé** par la série (20 appels, quota lu : 20 par jour). Pas de captures ni de répétition avec appels aujourd'hui ; si tu reposes Q12, ce sera demain. La démonstration et les captures ne doivent jamais tomber le même jour qu'une série.
4. **Paquets du 29/10 et d'aujourd'hui : aucun écart.** Mêmes empreintes, même manifeste, aucun commit sur les chemins qui comptent. Il reste seulement : ton ordre écrit (consigne 27), et une nouvelle fiche si un commit a lieu entre la fiche et l'ordre (elle exige un arbre propre).
5. **La démonstration ne peut pas démarrer en l'état** : sans `AGRO_JWT_CLE` l'API refuse de démarrer, sans `AGRO_PAQUET` les prévisions répondent 503, sans comptes aucune connexion. Et `AGRO_GEMINI_MODELES_RELAIS` est non vide dans `.env` (sans effet sur l'interface ni les séries, qui le forcent à vide, mais contraire à ta décision).

**Questions pour Saliou** :
1. Après la correction (14 sur 16, Q20 perdue, Q01 et Q16 devenues des refus en réel), maintiens-tu D-91 (passages courts), ou reviens-tu à la v1, ou essaies-tu (a) nettoyage seul (une série réelle de plus, environ 20 appels, un autre jour) ?
2. Reposes-tu Q12 (`--reprendre --appels-max 2`, demain, le quota du jour étant épuisé) ?
3. Complètes-tu `.env` (`AGRO_JWT_CLE`, `AGRO_PAQUET`, relais vide) et crées-tu les comptes de démonstration toi-même (commandes dans `docs/demo/liste_controle_avant_demo.md`) ?
4. Donnes-tu l'ordre écrit de l'évaluation T (consigne 27), et quand ?
5. Après ta relecture de eval-v2, faut-il mettre la matrice à jour sur eval-v2 ou sur eval-v1 (le système présenté est la v2) ?
