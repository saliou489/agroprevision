# Consigne 10 — règle de choix du modèle final (préenregistrée), calibration conforme (US17), corrections de l'US16, squelette du corpus RAG

> Écrite par la session « vérification » le 27/10/2026, après le rapport 09 et les réponses de Saliou. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : contrôle Docker chaîné avec `&&`, SANS pipe (y compris pour un contrôle partiel) ; manifeste identique ; 2025 (T) scellé ; pas de fuite ; aucun push ; aucune pull request. Un point ambigu → « Questions pour Saliou », avec l'option la plus prudente appliquée.
Branche : crée `AGRO-31-US17-calibration` à partir de `AGRO-30-US16-comparaison`. Un seul numéro Jira par commit.

## 1. Étape A — corrections de l'US16 (petites)
1. Dans `US16_comparaison.md` et `US16_gain_reference.csv`, affiche le gain sur **les deux références** (culture seule ET département × culture) pour chaque modèle et protocole. Précise que, sous D, la référence département × culture est moins bonne que la culture seule (0,407 contre 0,382), donc que le gain calculé sur elle est flatté ; la référence « la plus dure » est la culture seule sous D. Pas de nouveau calcul de modèle : seulement les gains.
2. `docs/matrice_conformite.csv` : corrige la preuve attendue de MOD-01 (`references.py`, pas `baseline.py`) via le générateur `docs/sources/exigences.py`. Utilise désormais les intitulés de la matrice (MET-02 = erreur relative/MAPE entre cultures ; VAL-05 = d1-7 contre série complète).
Commit `AGRO-30 US16: gains sur les deux références et preuve MOD-01`.

## 2. Étape B — règle de choix du modèle final (À PRÉENREGISTRER AVANT TOUT RÉSULTAT D'US17)
Crée `docs/protocoles/preenregistrement_choix_modele.md` et ajoute son SHA-256 à `docs/protocoles/addendum_empreintes.md` (sans toucher à `preenregistrement.md` ni au manifeste). Contenu à fixer :
- **Candidats** : Ridge, LightGBM quantile, GRU. Le GRU n'est candidat que s'il est évalué sur S, D ET ST ; si une exécution ST du GRU dépasse environ 40 minutes, arrête-toi, réduis la grille et dis-le : à défaut, le GRU est comparé et rapporté mais n'est pas candidat.
- **Critère principal** : meilleur **rang moyen** du RMSE hors pli regroupé sur S, D et ST (1 = meilleur). Égalité de rang moyen : le modèle le plus simple (Ridge < LightGBM < GRU). Aucune pondération, aucun seuil décidé après coup.
- **Contrainte de couverture (après calibration US17)** : un candidat n'est éligible que si sa couverture calibrée sur S est **≥ 0,75**. Sans modèle probabiliste (Ridge), l'intervalle vient de l'étape C seulement s'il est préenregistré là ; sinon Ridge n'est pas candidat pour l'assistant, mais reste la référence de comparaison. Dis-le clairement.
- **Utilisation de T** : le modèle retenu et la référence culture sont évalués sur 2025 **une seule fois** à l'évaluation finale, jamais avant. Le choix ne dépend d'aucune valeur lue sur T.
- Dis explicitement que cette règle est une PROPOSITION de la session de vérification, validée par Saliou, et qu'elle est figée dès le commit.
Commit séparé `AGRO-31 US17: préenregistrement de la règle de choix du modèle`. Ce commit doit précéder tout code ou résultat de calibration.

## 3. Étape C — US17 : calibration conforme (CQR) selon `docs/protocoles/preenregistrement_calibration.md`
- Applique **exactement** le préenregistrement existant (score = max(q10 − y, y − q90) ; Q = quantile d'ordre ⌈(n+1)·0,8⌉/n ; intervalle [q10 − Q ; q90 + Q], puis bornage à 0). N'y change rien ; si un point est impossible à appliquer tel quel, consigne-le dans « Questions pour Saliou » et prends l'option la plus prudente.
- Calibration UNIQUEMENT sur des prédictions hors pli internes à l'apprentissage du pli évalué (`plis_de_reglage` restreints à l'apprentissage) ; jamais le test évalué, jamais 2025 ; pour D, 2023 exclue de la calibration.
- Modèles : LightGBM sur R, S, ST, D ; GRU sur S et D (temps limite des 40 minutes, sinon réduis et dis-le). Ridge : pas de quantiles, donc pas de CQR ici ; n'invente pas d'intervalle pour Ridge.
- Rapport : par protocole ET par culture, couverture réalisée et largeur moyenne **avant et après** calibration, avec l'écart à 0,80 rapporté tel quel (aucun réglage sur le test). Nombre de lignes de calibration par pli.
- Tests : valeur de Q sur un cas fait à la main ; couverture exacte sur un jeu synthétique ; refus de 2025 ; calibration sans accès aux lignes de test (test de non-fuite) ; bornage à 0 et non-croisement. Couverture de tests ≥ 98 %.
- Résultats : `docs/resultats/US17_calibration.md` (+ csv), interprétation honnête en 5 lignes. Journalisation MLflow, tag `story = US17`.
- Commits `AGRO-31 US17: ...` en plusieurs étapes (code, tests, résultats).

## 4. Étape D — squelette du corpus RAG (US20, flux B) — SANS CONTENU INVENTÉ
Crée seulement la structure, aucun document inventé, aucune source citée de mémoire :
- `docs/rag/README.md` : objectif (≈ 30 documents publics, 20 questions de référence, 5 questions sur des parcelles), critères d'admission d'un document (public, licence ou conditions de réutilisation notées, date d'accès, langue, pertinence agricole), et interdiction de toute donnée nominale vers un LLM externe (ENF-08).
- `docs/rag/registre_sources.csv` : colonnes `id, titre, organisme, url, licence_ou_conditions, date_acces, langue, theme, statut` ; **vide** (en-tête seulement).
- `docs/rag/questions_reference.csv` : colonnes `id, question, type (agronomie|donnees|hors_champ), document_attendu, reponse_attendue_resume, a_refuser (oui/non)` ; vide.
- Dans le rapport : liste d'au plus 5 questions de conception que tu poserais à Saliou (modèle d'embedding, découpage, citations, refus, hors-ligne). N'effectue aucune recherche web.
Commit `AGRO-23 US20: squelette du corpus RAG`.

## 5. Étape E — matrice et plan
Mets à jour `docs/matrice_conformite.csv` (générateur) pour les exigences de calibration/intervalles réellement prouvées, et la ligne P1 du calendrier (« conformes / 144 », seuil ≈ 101). Pas de « conforme » sans preuve. Commit séparé.

## 6. Esprit critique
« Observations et questions » : 5 points au plus, les plus graves d'abord (constat avec fichier/ligne, pourquoi, option recommandée). Cherche en particulier : fuites dans la calibration ; une règle de choix qui favoriserait un modèle par construction ; les P1 sans preuve ; les risques de calendrier pour le 09/11 ; les statuts Jira à changer (liste pour Saliou).

## 7. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture), rapport `docs/consignes/rapport_consigne_10.md`, puis arrête-toi.
