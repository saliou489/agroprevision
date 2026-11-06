# Consigne 32 — décisions de Saliou appliquées à la matrice, petites actions, audit des lignes « à réaliser » (hors ligne)

> Écrite par la session « vérification » le 06/11/2026 (soir), après le rapport 30 (T évaluée). À lancer APRÈS la consigne 31, AVANT la consigne 33. Lis `CLAUDE.md`, `docs/resultats/T_resultats.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF. Gel du code : **samedi 07/11 au soir** (fenêtre actuelle : tests, documentation et petites corrections, aucune nouvelle fonctionnalité).

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker (couverture ≥ 98 %) ; manifeste identique ; **T évaluée le 06/11, marqueur « termine » : T n'est PAS relancée, 2025 n'est PAS relue** ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée. **Aucun appel réel à Gemini.**
Branche : `AGRO-35-US21-matrice-et-petites-actions` à partir de la branche de la consigne 31.
**Garde-fou T** : ne modifie AUCUN fichier de `data/`, `docs/protocoles/`, `docs/modeles/`, `artefacts/`, ni `src/agroprevision/{final,prevision,features,partitions,cleaning,dataset}.py` et `src/agroprevision/models/`. Si une action l'exige, ne la fais pas et écris-le.
**Matrice** (`docs/matrice_conformite.csv`, `;`, UTF-8 avec BOM, fins LF) : sauvegarde avant ; une ligne modifiée = une ligne de diff (`git diff --stat` le prouve) ; « conforme » seulement avec une preuve nommée (fichier, test, ligne).

## 1. Étape A — décisions de Saliou du 06/11/2026 (à appliquer telles quelles)
| Exigence | Décision de Saliou |
|---|---|
| ENF-09 | **conforme** (version du modèle et des données PORTÉES par chaque réponse, testé ; non stockées en base : à écrire) |
| GF-04 | **conforme** (prompts dans le code, donc dans Git, identifiables par commit) |
| ENF-07 | **conforme** (recherche de secrets dans tout l'historique ; refais-la maintenant : clés, mots de passe, `.env`, sans afficher aucune valeur ; écris le résultat dans `docs/resultats/recherche_secrets_historique.md`) |
| ENF-01 | **conforme avec réserves écrites** : poste cible = PC de Saliou (Docker, 8 cœurs, sans réseau), p95 de 204 à 273 ms sur 3 tours de 500 requêtes, marge faible, à remesurer sur la machine de l'école si possible |
| SCR-12 | **conforme avec note** : calendrier réel plus court que celui du cahier des charges ; commits quotidiens sur toute la période (donne le décompte par jour, par script) |
| ENF-08 et GF-02 | **conformes avec limite écrite** : aucun champ nominatif envoyé ; un nom propre tapé librement dans une question n'est pas détectable (à reporter dans `docs/limites_et_perspectives.md`) |
| EF-23, MOD-04, STK-04, STK-02, TST-04 | **NON cochées**, restent « partiellement conforme », avec la raison écrite (pas de découpage par année ; GRU non évalué sur R, D-49 ; MAPIE absent du code ; GeoPandas absent du code ; règle littérale non tenue sous T, D-03) |
| RAG-06, EF-30, EVA-01 | **NON cochées** : « exacte » n'est pas « fidèle aux sources » ; EVA-01 et EF-30 : 65 % contre 85 % demandés, écart à écrire |
| MET-06 | estimateur retenu : **la moyenne** ((q10+q50+q90)/3 ou Ridge) ; somme des médianes en variante de sensibilité ; reste « partiellement conforme » (manque R, ST, T : le script de T ne calcule pas la production totale et T ne sera pas relue) |
| RAG-01 | si la date de publication est absente des PDF concernés, écris « non disponible dans le document » dans le registre (vérifie dans les PDF ; sinon relève la date) |
| EVA-03 | déjà « conforme » (4 refus sur 5) : vérifie qu'elle l'est |
Commit `AGRO-35 US21: décisions de Saliou du 06/11 appliquées à la matrice`.

## 2. Étape B — les petites actions (tri `docs/resultats/tri_partielles_P1.md`, « petit »)
AGT-04 (paragraphe dans le README) ; ARC-01 (une page + un test : seul `src/agroprevision/api` charge un paquet) ; DEC-D01 (colonne d'étiquette par script SANS ré-entraîner : seulement si le garde-fou T le permet, sinon liste-la « non faite » avec la raison) ; EF-01 (2 tests sur `schemas.py`) ; ROL-01 à ROL-05 (un test paramétré 5 rôles × 7 points d'accès, plus un cas d'agent pour ROL-05). Pour chaque action : le test ou fichier, le résultat, et passe en « conforme » SEULEMENT si le critère chiffré est atteint par la preuve. Commits `AGRO-NN USNN: …` (clé Jira de `docs/jira_correspondance.md`).

## 3. Étape C — les 7 exigences qui attendaient T (propositions, SANS cocher)
Pour EF-11, EF-13, MOD-01, VAL-01, MET-05, INC-01, DEC-D03 : écris `docs/resultats/matrice_T_propositions.md` : critère exact, valeur mesurée sur T (de `T_resultats.md`), seuil, verdict PROPOSÉ, ce qui manque. Couverture globale 80,65 % (cible 76–84 %) ; Niébé 0,85 et Sorgho 0,75 hors cible sur 40 lignes ; MET-06, biais et H3 non mesurés sur T. Ne modifie PAS la matrice pour ces 7 lignes : Saliou valide d'abord.

## 4. Étape D — audit des lignes P1 « à réaliser » (sans modifier la matrice)
Pour chacune des lignes P1 « à réaliser » (48 environ) : la preuve qui existe déjà (fichier, test), ce qui manque, l'action. **Les lignes Scrum (SCR-xx) et les preuves qui sont dans Jira : écris « à vérifier dans Jira par la session vérification », ne les juge pas.** Fichier `docs/resultats/audit_a_realiser_P1.md` et `.csv`. Compte par script : combien auraient une preuve existante complète.
Commit `AGRO-35 US21: audit des exigences P1 à réaliser`.

## 5. Étape E — textes périmés et documentation
1. Le texte de l'API (description OpenAPI, message d'erreur de 2025) qui dit que 2025 « reste scellée » : change la FORMULATION seulement (« la campagne 2025 n'est pas proposée par l'API ; évaluée une seule fois hors API, voir le rapport »), **garde le refus 422**, ajoute/ajuste le test. Ne touche pas à `dashboard/` (consigne 33).
2. `docs/limites_et_perspectives.md` : ajoute les limites de ENF-08/GF-02 (noms propres), TST-04 (parcelles de 2025 déjà vues, D-03), T (une année, 367 observations, pas de biais ni de production totale, H3 sans réponse sur T), couverture hors cible pour Niébé et Sorgho.
3. `CLAUDE.md` et `docs/plan_calendrier_09-11.md` : gel du code **samedi 07/11 au soir** ; rédaction dimanche 08/11 ; PowerPoint lundi matin ; répétition lundi après-midi ; rendu mardi 10/11. Calcule le nombre de P1 conformes avant/après, par script.
Commits `AGRO-35 US21: textes de 2025 et limites documentées`, `AGRO-35 US21: calendrier avec gel samedi soir`.

## 6. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : une exigence cochée sans preuve nommée (corrige-la) ; une action « petit » qui touche en fait un fichier protégé par T ; un chiffre de la matrice qui contredit `T_resultats.md` ; ce qui reste avant le gel de samedi soir.

## 7. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_32.md`, puis arrête-toi.
