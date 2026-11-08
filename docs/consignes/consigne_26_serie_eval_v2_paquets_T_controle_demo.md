# Consigne 26 — série `eval-v2` (recherche v2 et agent corrigé), vérification des paquets pour T, contrôle avant démonstration

> Écrite par la session « vérification » le 05/11/2026, après le rapport 25. Saliou a validé les 6 questions de contrôle (réponses attendues vérifiées dans les PDF par la session « vérification » ; elles sont déjà dans `docs/rag/questions_controle_v2.csv`, fichier modifié dans l'arbre : commite-le sans autre changement). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; **`evaluer_T_unique.py` NON lancé** (un ordre écrit de Saliou est requis, il viendra dans une consigne 27 s'il le donne) ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée.
Branche : `AGRO-38-US25-eval-v2` à partir de `AGRO-33-US23-recherche-v2` (poussée, 2c3aa93 + le fichier de contrôle).
**Appels réels** : exigent l'autorisation EXPLICITE de Saliou dans le message de lancement. Budget : **22 appels HTTP au plus**, tous sur `gemini-3.6-flash`, `--appels-max` réglé en conséquence. Test TCP avant la série. Arrêt au premier échec de connexion (D-87) et au premier quota par jour (D-86) : dans ce cas, rends compte et ne relance pas ; la reprise (`--reprendre`) sera décidée par Saliou. Aucun cache, aucune relance, relais désactivé, pas de repli : on mesure.
**D-80** : les 20 questions et leurs phrases ne changent pas. `eval-v1` n'est NI modifiée NI refaite : la nouvelle série s'appelle `eval-v2` et n'écrase aucun fichier de `eval-v1`.

## 1. Étape A — fichiers de contrôle et décisions (documentation)
1. Commite `docs/rag/questions_controle_v2.csv` (statuts « VALIDÉE par Saliou le 05/11/2026 »). Commit `AGRO-33 US23: questions de contrôle validées par Saliou`.
2. Décisions D-91 (recherche v2 : passages courts) et D-92 (cache valable 7 jours) : le statut dépend du message de lancement de Saliou ; s'il ne les valide pas explicitement, laisse « PROPOSÉE ». Écris dans D-91 : sur les 6 questions de contrôle, 3 (C03, C04, C06) partagent un passage avec une question de référence (Q13, Q13, Q18) : le gain mesuré sur le contrôle est donc moins indépendant qu'il n'y paraît.

## 2. Étape B — série `eval-v2` (appels réels, si autorisés)
1. `scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v2`, `gemini-3.6-flash`, réflexion `low`, limiteur actif, `--appels-max 22`. Si le script n'accepte pas encore un nom de série distinct sans toucher à `eval-v1`, corrige-le d'abord (test).
2. Pas de seuil recalculé (D-83 reste à 0,80). Pas de changement pendant la série.
3. Écris, SANS juger l'exactitude :
   - `docs/resultats/evaluation_reference_eval-v2.md` et `.csv` : mêmes mesures que pour `eval-v1` (recherche, temps total et sans limiteur, modes, jetons, vérifications automatiques, arrêts éventuels), avec la phrase « mesure sur le système v2 ; Q08, Q13, Q17 ont servi à régler la recherche : résultat optimiste ».
   - `docs/resultats/comparaison_eval-v1_eval-v2.md` : tableau par question : mode v1 / v2, documents cités v1 / v2, temps v1 / v2, vérifications automatiques v1 / v2. Marque « changement de mode » ou « changement de documents cités » quand c'est le cas. Les textes des réponses ne sont pas strictement reproductibles (pas de température) : ne dis pas « identique » ou « changé » pour le texte, laisse le jugement à Saliou.
   - `docs/resultats/evaluation_reference_eval-v2_relecture.md` et `.csv` : fiche pour Saliou, 20 questions, colonnes de jugement VIDES (mêmes quatre colonnes que `eval-v1`). En tête, la liste « à relire en priorité » : Q05, Q08, Q13, Q14, Q15, Q17, Q19, Q20 (questions non « oui » en v1) + toute question dont le mode ou les documents cités ont changé.
4. Q19 : dis ce que l'agent a fait (appel d'outil ? source affichée ?). Q15 : demande-t-il toujours la date ?
Commits `AGRO-38 US25: série eval-v2` et `AGRO-38 US25: fiche de relecture eval-v2`.

## 3. Étape C — paquets de modèle pour l'évaluation T (sans réseau, SANS lancer T)
1. Relance `scripts/verifier_paquets_T.py` (il ne modifie rien ; confirme-le en le relisant avant de le lancer, et dis s'il lit ou non des étiquettes de 2025).
2. Archive `docs/resultats/fiche_relecture_paquets_T.md` (datée du 29/10) sous un nom daté, puis écris la nouvelle fiche avec la date et l'heure UTC. Compare ligne à ligne avec l'ancienne : empreintes, noms des paquets, protocoles couverts, et tout ce qui a changé depuis le 29/10 (code, données, manifeste) ; dis ce qui est identique et ce qui diffère.
3. Écris `docs/resultats/pret_pour_T.md` : liste de ce qui doit être vrai avant l'ordre de Saliou (paquets, manifeste, scellés, commande exacte qui serait lancée, ce que le script écrit et où, ce qu'il refuse de faire une seconde fois). **Ne lance pas la commande.**
Commit `AGRO-38 US25: vérification des paquets avant T`.

## 4. Étape D — contrôle avant démonstration (sans réseau)
1. Pour `.env`, vérifie SANS lire ni afficher les valeurs (présence seulement) : `AGRO_JWT_CLE`, `AGRO_PAQUET`, `AGRO_GEMINI_CLE`, `AGRO_API_PORT`, `AGRO_INTERFACE_PORT`, `AGRO_GEMINI_MODELES_RELAIS` (doit rester vide). Existence de `config/comptes_demo.json`. Ports 8010 et 8511 libres d'après `docker ps`.
2. Écris `docs/demo/liste_controle_avant_demo.md` : ce qui est prêt, ce qui manque, les commandes à lancer (comptes de démonstration, clé), le test TCP, l'ordre des écrans, le budget d'appels du jour.
Commit `AGRO-38 US25: liste de contrôle avant la démonstration`.

## 5. Étape E — matrice, calendrier
**Aucune modification de la matrice due à `eval-v2`** avant la relecture de Saliou. Mets à jour seulement ce que les tests ou fichiers prouvent. Calendrier : état à J-1 du gel (06/11), plan chiffré jusqu'au rendu du 10/11. Statuts Jira à changer pour Saliou.

## 6. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : une question dont le mode a changé de façon défavorable entre v1 et v2 ; ce que coûte la série au quota d'un jour (démonstration et captures le même jour) ; tout écart entre les paquets du 29/10 et ceux d'aujourd'hui ; ce qui reste avant l'ordre T.

## 7. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_26.md`, puis arrête-toi.
