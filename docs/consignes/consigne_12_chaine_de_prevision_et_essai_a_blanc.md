# Consigne 12 — déclaration de la variante « sans parcelle », entraînement final, chaîne de prévision, essai à blanc SANS 2025, limites

> Écrite par la session « vérification » le 28/10/2026, après le rapport 11 et les réponses de Saliou. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : contrôle Docker chaîné avec `&&` DIRECTEMENT avant chaque `git commit` (le commit ne suit QUE le code de sortie du contrôle, jamais un `grep` ni un `tee`) ; manifeste identique ; 2025 (T) scellé et non lu ; pas de fuite ; **aucun push, aucune pull request** (la branche `AGRO-32-US18-shap` reste locale tant que Saliou ne l'ordonne pas). Crée la branche `AGRO-35-US21-chaine-prevision` à partir de `AGRO-32-US18-shap` (AGRO-35 = US21 dans `docs/jira_correspondance.md` ; vérifie la clé).

## 1. Étape A — décisions de Saliou du 28/10 (documentation)
Dans `docs/decisions_et_ambiguities.md` (numéros à la suite de D-51) et une ligne dans `CLAUDE.md` :
1. **Configuration pour T** : « tout », comme préenregistré. Saliou la garde.
2. **GRU confirmé définitivement** comme modèle final (D-48 : condition SHAP remplie, verdict (a), 0,041 s par explication). Réserve écrite : accord de rang avec LightGBM de 0,59 ; l'explication exacte de LightGBM reste la preuve de INC-02.
3. **Regroupements dans l'explication servie** (présentation seulement, le modèle ne change pas) : « culture et variété » ; « NDVI de fin de période » (`ndvi_d7` + `ndvi_seq_d7`). Contributions regroupées = somme des contributions de Shapley des joueurs regroupés (l'additivité est conservée) ; teste-le.
4. **Variante « sans parcelle »** (voir étape B).
Commit `AGRO-35 US21: décisions D-52 et suivantes`.

## 2. Étape B — déclaration de la variante « sans parcelle » AVANT tout script touchant T
Constat de l'ablation (US19) : retirer les variables de parcelle améliore LightGBM sous D (−7,5 %) et ST (−8,6 %), et le GRU sous D (−4,5 %). D est une seule année sèche (378 lignes) : ce n'est pas une preuve.
Crée `docs/protocoles/preenregistrement_variante_sans_parcelle.md` et ajoute son SHA-256 à `addendum_empreintes.md` (sans toucher aux autres préenregistrements ni au manifeste) :
- L'évaluation unique sur T produira, dans la même exécution, deux résultats : **principal = GRU « tout »** (D-48, rien d'autre) et **secondaire = GRU « sans parcelle »** (mêmes hyperparamètres choisis par réglage interne, groupe « parcelle » défini exactement comme dans `preenregistrement_ablation.md`), plus les deux références (culture seule ; département × culture).
- Les deux sont rapportés ; **aucun choix ne se fait sur T** ; le principal reste « tout » quoi que montre le secondaire. La limite est consignée dans le rapport scientifique (L4).
- La calibration CQR s'applique à chacun selon `preenregistrement_calibration.md`, sans changement.
Commit séparé `AGRO-35 US21: déclaration de la variante sans parcelle`, AVANT l'étape C.

## 3. Étape C — entraînement final
Crée `scripts/entrainer_final.py` (et le code dans `src/agroprevision/`) qui :
1. lit le manifeste et ne prend que les lignes d'apprentissage du protocole T (2022-2024) ; **refuse 2025** ;
2. règle les hyperparamètres par validation interne (comme `evaluer`), calibre Q par CQR sur les prédictions hors pli internes, entraîne le GRU et LightGBM sur tout l'apprentissage ;
3. sauvegarde un paquet d'artefacts versionné : poids du modèle, prétraitements (imputation, standardisation, médiane d'engrais par culture), liste ordonnée des variables, hyperparamètres, Q, version du code (hash git), empreinte des données d'entrée, date, graine. Le dossier d'artefacts est ignoré par Git ; un fichier de métadonnées (JSON, sans donnée nominale) est commité ;
4. journalise dans MLflow (tag `story = US21`).
Option `--jusqu-a-annee N` : n'utilise que les années strictement inférieures à N (sert à l'essai à blanc ; refuse N ≥ 2025 sauf lors de l'évaluation finale future, qui n'est PAS dans cette consigne).
Tests : refus de 2025 ; artefacts rechargés → mêmes prédictions (reproductibilité) ; aucune variable interdite dans la liste. Commit(s) `AGRO-35 US21: ...`.

## 4. Étape D — chaîne de prévision
Crée `src/agroprevision/prevision.py` (+ une commande `python -m agroprevision.prevision` avec un exemple lisible) :
- entrée : les données d'une parcelle jusqu'à la décade 7 ; validation stricte (schéma), refus explicite si la série NDVI à d7 est inexploitable ; troncature à d7 AVANT interpolation (comme à l'entraînement) ;
- sortie : q10, q50, q90 **calibrés**, bornés à 0 et non croisés, version du modèle, et l'explication « top 3 » par joueurs regroupés, avec nom lisible en français et sens (hausse / baisse) ; l'explication porte sur q50 brut, pas sur l'intervalle calibré (à écrire dans la sortie) ;
- mesure du temps (médiane et 90e centile sur au moins 100 appels), prévision seule puis prévision + explication ;
- agrégat par coopérative : somme des q50 × surface ET estimateur de type moyenne, avec la mention (déjà décidée) que la somme de médianes n'est pas la médiane de la somme.
Tests : sortie triée et ≥ 0 ; Q appliqué ; troncature (retirer les décades 8 à 12 ne change rien) ; regroupements = somme des contributions ; refus de données hors schéma ; cas fait à la main pour l'agrégat. Couverture ≥ 98 %.

## 5. Étape E — essai à blanc de la chaîne SANS 2025
Objet : vérifier que la chaîne complète fonctionne de bout en bout, pas évaluer la performance sur T. Entraîne avec `--jusqu-a-annee 2024` (apprentissage 2022-2023), prédis l'année 2024 de bout en bout (calibration, explication, agrégat par coopérative), et vérifie les invariants : quantiles ordonnés et ≥ 0, additivité des explications, aucune variable interdite, temps mesurés, artefacts rechargeables. Rapporte les temps et les invariants ; si tu donnes un RMSE ou une couverture, étiquette-le « essai à blanc, 2022-2023 → 2024, pas une évaluation » et n'en tire aucune conclusion. 2025 n'est ni lue ni regardée. Commit `AGRO-35 US21: essai à blanc de la chaîne (2022-2023 vers 2024)`.
**Écris** aussi le script `scripts/evaluer_T_unique.py` (évaluation finale future) SANS L'EXÉCUTER : il refuse de tourner sans le drapeau `--evaluation-unique-confirmee-par-saliou`, refuse si le fichier `docs/protocoles/T_deja_evalue.txt` existe, l'écrit à la fin, et produit les deux résultats déclarés à l'étape B plus les deux références. Un test vérifie le refus sans drapeau. Ne lance jamais ce script.

## 6. Étape F — limites (pour L4)
Crée `docs/limites_et_perspectives.md` : liste factuelle, une ligne par limite avec le fichier source : D-48 (5 limites) ; ablation « parcelle » sous D et ST ; sous-couverture CQR sous ST et sur le Maïs hors zone ; effet de R11 (D-47) ; référence département × culture non informative sous S et ST ; pratiques supposées connues à d7 (D-43) ; RMSE de Ridge et de LightGBM connus avant la règle de choix ; une seule année sèche pour D ; explications du GRU par permutations (estimation, stabilité 0,986) ; calibration par culture (Mondrian) non testée. N'ajoute rien qui n'a pas de source dans le dépôt.

## 7. Étape G — matrice, calendrier, Jira
Matrice (générateur) selon les preuves réelles (EF-* concernés, ENF-02 : une mesure de temps de la chaîne locale existe mais PAS celle de Gemini → ne change pas le statut ENF-02) ; ligne P1 du calendrier ; liste des statuts Jira à changer pour Saliou.

## 8. Esprit critique
« Observations et questions » : 5 points au plus, les plus graves d'abord (constat avec fichier/ligne, pourquoi, option recommandée). Cherche en particulier : fuite entre l'entraînement final et T ; un moyen d'exécuter l'évaluation finale par accident ; incohérences entre l'essai à blanc et la chaîne servie ; P1 sans preuve ; risque de calendrier pour l'API (US21 complète : FastAPI, JWT) et le RAG.

## 9. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture), rapport `docs/consignes/rapport_consigne_12.md`, puis arrête-toi.
