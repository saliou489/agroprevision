# Consigne 09 — CLAUDE.md, référence département × culture, US16 complet (sans 2025), décisions LLM, calendrier

> Écrite par la session « vérification » le 27/10/2026, après les réponses de Saliou au rapport 08. Lis `CLAUDE.md` puis cette consigne en entier avant d'agir. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` (contrôle Docker chaîné `&&` sans pipe avant chaque commit ; manifeste identique ; 2025 scellé ; pas de fuite ; aucun push ; aucune pull request). Branche de travail : reste sur `AGRO-29-US15-gru` pour l'étape A, puis crée `AGRO-30-US16-comparaison` à partir d'elle.

## 1. Étape A — commit de CLAUDE.md
`CLAUDE.md` est non suivi. Relis-le : corrige-le s'il contient une erreur de fait. Commit séparé `AGRO-29 US15: CLAUDE.md (règles permanentes)`.

## 2. Étape B — référence département × culture (MOD-01) — correction d'une erreur de la consigne 06
- Ajoute `ReferenceDepartementCulture` : prédiction = moyenne d'apprentissage du rendement du couple (département, culture) ; repli sur la moyenne de la culture si le couple est absent de l'apprentissage ; le repli est compté et rapporté (nombre et % de lignes de test concernées).
- Sous S et ST, le département de test est absent de l'apprentissage PAR CONSTRUCTION : le repli sera systématique, dis-le en clair dans les résultats au lieu de le présenter comme un score informatif.
- Statistiques apprises sur l'apprentissage du pli seul. Tests : couple connu, couple absent, culture absente, refus de 2025.
- Évalue-la sur R, D, S, ST avec les mêmes lignes de test que les autres modèles. Commit `AGRO-27 US13: référence département × culture`.

## 3. Étape C — US16 : tableau comparatif complet (T EXCLU)
- Une seule table `docs/resultats/US16_comparaison.csv` + `docs/resultats/US16_comparaison.md` : modèles (référence culture, référence département × culture, Ridge, LightGBM, GRU) × protocoles (R, D, S, ST ; GRU : S et D seulement, dis-le) × métriques (RMSE, MAE, R², pinball, couverture brute, largeur) × culture. Réutilise les prédictions déjà produites ; ne ré-entraîne que ce qui manque.
- **Protocole T (2025) : NON exécuté ici.** La colonne T reste vide avec la mention « scellé jusqu'à l'évaluation finale ». Une seule évaluation T aura lieu plus tard, après US17, US18 et un essai à blanc.
- **Agrégats (MET-06)** : compare deux estimateurs de la production totale par coopérative sur S et D : (a) somme des `q50 × surface_ha` ; (b) somme d'un estimateur de moyenne (par ex. Ridge, ou la moyenne des quantiles q10/q50/q90 si tu la justifies). Explique en deux phrases pourquoi on n'additionne pas des médianes. Ne choisis pas sur T ; consigne seulement ton constat sur S, la décision revient à Saliou avant US21.
- **MET-02** (comparaison à la référence) et **VAL-05** : implémente la comparaison explicite à la référence (gain relatif en RMSE, avec un intervalle par rééchantillonnage des plis ou des parcelles si c'est faisable sans fuite ; sinon écris la limite). Chaque story doit avoir sa preuve (test ou fichier) dans la matrice.
- Interprétation honnête en 5 lignes au plus. Commit `AGRO-30 US16: tableau comparatif et MET-02/VAL-05`.

## 4. Étape D — décisions (documentation seulement)
Dans `docs/decisions_et_ambiguities.md` (et `docs/plan_de_developpement.md` / `docs/matrice_conformite.csv` si cités) :
- **D-02 (LLM)** : consigne la décision de Saliou du 27/10 : LLM par API (Gemini) comme modèle principal ; petit modèle local (≈ 3 B, quantifié) facultatif, désactivé par défaut, conservé pour ENF-04 et le repli ; mention « confirmation écrite de l'enseignant en attente ». N'écris pas que l'enseignant a confirmé par écrit.
- **D-43** : l'enseignant a confirmé ORALEMENT (27/10) que les pratiques (engrais, irrigation, appui, semence) sont connues à d7 ; analyse de sensibilité sans ces variables maintenue.
- **ENF-02** : définition la plus stricte (réponse complète ≤ 8 s « si possible ») ; rapporter la médiane honnêtement, ainsi que le délai du premier jeton et le temps total. Ne déclare aucune mesure qui n'existe pas.
- Gemini : ne note AUCUN quota, prix ou condition d'utilisation de mémoire. Ajoute seulement : « à vérifier avant l'intégration ». Aucune clé dans le dépôt (ENF-07), `.env` ignoré.
Commit `AGRO-30 US16: décisions LLM et pratiques`.

## 5. Étape E — calendrier et Scrum
Corrige `docs/plan_calendrier_09-11.md` :
1. Ligne « banc Ollama » du 29/10 périmée → « intégration de Gemini, mesure du temps de réponse (médiane, premier jeton, total), mesure mémoire/latence du petit modèle local (ENF-04) ».
2. Évaluation unique sur T : déplacée au 02/11, après calibration (US17), SHAP (US18) et essai à blanc complet sur S ; pas avant.
3. Créneaux Scrum P1 (SCR, 10 % de la note) : revue et rétrospective du sprint 1 le 30/10 (15 min), clôture du sprint, ouverture du sprint suivant, notes de daily / burndown ; un rappel par fin de sprint.
4. Suivi du seuil P1 : indique « conformes / 144 » avec le seuil 70 % ≈ 101 ; recalcule depuis la matrice, n'invente pas.
5. Flux B : démarrage du corpus RAG (US20) signalé comme prochaine priorité après US16/US17.
Commit `AGRO-30 US16: calendrier corrigé`.

## 6. Étape F — matrice
Mets à jour `docs/matrice_conformite.csv` avec les preuves réelles (MOD-01, MET-02, MET-06, VAL-05, LLM/ENF-02/ENF-04 en « partiel/décision »). Pas de « conforme » sans preuve vérifiable. Dis le nouveau décompte.

## 7. Esprit critique
Section « Observations et questions » du rapport : 5 points au plus, les plus graves d'abord (constat avec fichier/ligne, pourquoi, option recommandée). Cherche en particulier : fuites, P1 sans preuve, incohérences plan/matrice/CdC, risques pour le 09/11. Tu proposes, tu ne décides pas.

## 8. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet, rapport `docs/consignes/rapport_consigne_09.md`, puis arrête-toi.
