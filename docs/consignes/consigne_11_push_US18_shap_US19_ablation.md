# Consigne 11 — push des 3 branches (ordre explicite), décisions, US18 (SHAP, faisabilité sur le GRU), US19 (ablation)

> Écrite par la session « vérification » le 27/10/2026 (soir), après le rapport 10 et les réponses de Saliou. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : contrôle Docker chaîné avec `&&`, SANS pipe ; manifeste identique ; 2025 (T) scellé et non lu ; pas de fuite ; aucune pull request. **Le push autorisé par la présente consigne est limité à l'étape A.** Aucun autre push.

## 1. Étape A — push des 3 branches (AUTORISATION EXPLICITE DE SALIOU, le 27/10/2026)
Pour chacune des branches `AGRO-29-US15-gru`, `AGRO-30-US16-comparaison`, `AGRO-31-US17-calibration` : `git push -u origin <branche>` (jamais `--force`). Puis `git fetch origin` et, pour chaque branche, `git log origin/<branche>..<branche> --oneline` (doit être vide). Montre les sorties réelles. Aucune pull request. Si un push est refusé (droits, réseau), arrête-toi, montre l'erreur, ne contourne rien.
Ensuite crée `AGRO-32-US18-shap` à partir de `AGRO-31-US17-calibration` (cette nouvelle branche n'est PAS poussée).

## 2. Étape B — décisions de Saliou du 27/10 (documentation seulement)
Dans `docs/decisions_et_ambiguities.md` (numérotation à la suite de D-47), puis une ligne dans `CLAUDE.md` (section décisions) :
1. **Règle de choix** : appliquée mécaniquement, elle désigne le GRU (rang moyen 1,33 contre 1,67). Saliou la confirme, **sous condition** que SHAP soit faisable sur le GRU (étape C). Limites à écrire : marge de 0,0014 t/ha sur S, LightGBM nettement meilleur sous D (0,194 contre 0,220), le rang moyen ignore l'ampleur des écarts, Ridge exclu faute d'intervalle, RMSE de Ridge et LightGBM connus avant la rédaction de la règle.
2. **Périmètre du GRU** : S, D et ST (R n'entre pas dans la règle).
3. **`date_publication`** dans le registre RAG : validée (COR-02).
4. **Conception RAG** (propositions de la session de vérification, validées par Saliou) : crée `docs/rag/conception.md` : embedding **local** (`multilingual-e5-small`, ce qui règle ENF-08) ; passages d'environ 300 à 500 mots avec petit recouvrement, par section quand c'est possible ; citation = titre, page, URL, 3 passages au plus ; refus = seuil de similarité (réglé sur les 20 questions de référence, jamais sur les 5 questions de la recette) ET consigne « réponds uniquement avec les passages » ; mode hors ligne minimal (petit modèle local, D-02). Marque chaque point « à valider par mesure » : aucun chiffre ne doit être présenté comme établi.
Commit `AGRO-32 US18: décisions D-48 et suivantes, conception RAG`.

## 3. Étape C — US18 : SHAP (EF-14) avec test de faisabilité sur le GRU
Contexte : la règle a retenu le GRU ; TreeSHAP est exact et rapide sur LightGBM, mais pas sur un GRU. Il faut savoir si on peut expliquer le modèle retenu AVANT l'évaluation unique sur T.
1. **LightGBM** : SHAP exact (TreeExplainer) sur la sortie q50, par pli de S, sur les lignes de test. Importance globale (|SHAP| moyen), et une explication « top 3 variables » pour une prédiction donnée.
2. **GRU** : explique la sortie q50 avec une méthode agnostique (par ex. KernelExplainer ou une méthode par permutation) sur des variables interprétables : les 7 valeurs NDVI d1…d7 et les variables statiques de la configuration « tout ». Fond (background) et nombre de lignes expliquées à régler pour tenir **environ 40 minutes au plus** ; sinon arrête-toi, réduis, dis-le.
3. **Cohérence** : compare les classements globaux du GRU et de LightGBM (corrélation de rang) ; rapporte l'écart tel quel. Aucune variable interdite ne doit apparaître (département, région, coopérative ; `decade_max_d7` absente, D-45).
4. **Calibration et SHAP** : SHAP explique la sortie brute du modèle (q50), pas l'intervalle calibré ; écris-le.
5. **Verdict de faisabilité** dans le rapport et dans `docs/resultats/US18_shap.md` : (a) faisable pour le GRU en un temps acceptable pour l'assistant (temps par explication mesuré) ; (b) faisable seulement hors ligne ; (c) infeasible. Si (b) ou (c), NE CHANGE PAS le modèle retenu : pose la question à Saliou avec les options (SHAP du GRU précalculé et mis en cache ; ou modèle de repli LightGBM pour l'explication, avec mention honnête qu'on explique un autre modèle).
Tests : la fonction « top-k contributions » sur un cas fait à la main ; refus de T ; variables interdites absentes ; reproductibilité (graine). Couverture ≥ 98 %. Commits `AGRO-32 US18: ...`.

## 4. Étape D — US19 : ablation (INC-03), préenregistrée
Relis d'abord l'exigence exacte dans la matrice et le cahier des charges ; si l'intitulé diffère de ce qui suit, applique le CdC et signale l'écart.
1. **Avant tout calcul**, crée `docs/protocoles/preenregistrement_ablation.md` et ajoute son SHA-256 à `addendum_empreintes.md` : groupes de variables (à déduire des noms réels de la liste blanche : par ex. NDVI, météo hors saison, sol, pratiques, autres ; ne retiens que des groupes existants), modèles (GRU et LightGBM), protocoles (S et D ; ST si le temps le permet), métriques (RMSE hors pli regroupé, couverture calibrée, largeur), et la règle de lecture (différence relative au modèle complet). Inclure obligatoirement l'ablation « sans pratiques » (D-43). Commit séparé `AGRO-34 US19: préenregistrement de l'ablation`.
2. Exécute, journalise MLflow (tag `story = US19`), résultats dans `docs/resultats/US19_ablation.md` + csv, interprétation en 5 lignes, honnête (une ablation qui ne change presque rien se dit telle quelle). T non utilisé. Durée totale : si elle dépasse environ 60 minutes, réduis le périmètre et dis-le.
3. Tests : retrait d'un groupe = colonnes retirées seulement, rien d'autre ; refus de T. Couverture ≥ 98 %.

## 5. Étape E — matrice, calendrier, Jira
Matrice (générateur) pour EF-14 et INC-03 selon les preuves réelles ; ligne P1 du calendrier ; liste des statuts Jira à changer (pour Saliou : US18 et US19 selon l'avancement).

## 6. Esprit critique
« Observations et questions » : 5 points au plus, les plus graves d'abord (constat avec fichier/ligne, pourquoi, option recommandée). Cherche en particulier : fuites dans l'explication ou l'ablation, un résultat SHAP qui contredit l'agronomie, la faisabilité d'un essai à blanc complet le 01/11, les P1 sans preuve.

## 7. Fin
Aucun autre push. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture), rapport `docs/consignes/rapport_consigne_11.md`, puis arrête-toi.
