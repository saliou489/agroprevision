# Consigne 29 — corrections avant gel, notebook L3, tri des exigences P1 « partielles »

> Écrite par la session « vérification » le 05/11/2026 (soir), après le rapport 28. Gel du développement : **06/11**. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; **`evaluer_T_unique.py` NON lancé** ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée. **Aucun appel réel à Gemini.**
Branche : `AGRO-38-US25-corrections-et-notebook` à partir de `AGRO-38-US25-demarrage-et-materiaux` (poussée par Saliou). Commits au format `AGRO-NN USNN: …` comme dans `CLAUDE.md`.
Ordre de priorité si le temps manque : A, puis C, puis B. Une étape non terminée n'est pas commitée ; dis-le dans le rapport.

## 1. Étape A — corrections petites et testées
1. **GRU sur ST dans la page Performance** : `US16_comparaison.csv` marque encore « non évalué » alors que le score du GRU sur ST existe (0,3514, rapport 28). Retrouve d'où vient la valeur (quel fichier, quelle ligne), explique pourquoi la ligne est restée « non évalué », corrige la ligne SI la valeur est dans un fichier de résultats produit par un script (sinon écris-la dans le rapport sans l'inventer). Test : la page Performance affiche le GRU sur ST avec sa source, et la valeur égale celle du fichier d'origine. Vérifie les autres lignes « non évalué » du même fichier et liste-les.
2. **Bandeau du mode forcé** : en « Forcer le mode de secours (répétition) », le bandeau dit « momentanément indisponible ». Il doit dire clairement que le mode de secours est FORCÉ pour la répétition et qu'aucune requête n'est envoyée à Google. Garde le texte de D-75 pour la vraie panne. Test (un par cas).
3. Ne touche pas à la recherche (le passage de bibliographie pour la question NPK du mil est une limite connue : note-la dans `docs/limites_et_perspectives.md`, une phrase).
Commits `AGRO-36 US22: GRU sur ST dans la page performance` et `AGRO-39 US26: bandeau du mode de secours forcé`.

## 2. Étape C — notebook L3 (REP-04, REC-02)
Le jury REJOUE le notebook et compare à L4. Objectif : un notebook exécutable de bout en bout, reproductible, qui reproduit les chiffres du rapport.
1. Dossier `notebooks/` : `agroprevision_L3.ipynb`. Contenu, dans l'ordre : contexte et données propres (comptes), partitions et protocoles (S, D, R, ST ; **T absent et jamais lu**), modèles de référence (Ridge, département × culture), LightGBM quantiles, GRU, calibration, ablation, SHAP, performance, assistant (résultats d'évaluation relus : chiffres de `relecture_eval-v1_bilan.md`).
2. **Principe** : le notebook relit les fichiers de résultats et RECALCULE les métriques à partir des prédictions hors pli (`US15_predictions_hors_pli.csv`, `US16_…`, `US17_predictions_calibrees.csv`, `US19_…`), puis les COMPARE à ceux de `docs/resultats/US1x_metriques.csv` : une cellule de contrôle par tableau affiche l'écart (attendu : nul, ou l'arrondi). Il ne réentraîne pas les modèles (trop long) ; il indique la commande du script qui les réentraîne.
3. Contraintes : exécution sans réseau, dans Docker, en moins de 10 minutes (mesure-le) ; graines fixées ; aucun accès aux étiquettes 2025 (ajoute un test qui le prouve) ; aucune clé ; sorties nettoyées avant commit pour un diff lisible, puis exécute-le pour de vrai et garde une copie HTML exécutée dans `docs/livrables/`.
4. Test automatique : `nbconvert --execute` passe dans le contrôle Docker (ajoute la dépendance seulement si elle manque, selon la procédure du projet ; dis la taille de l'image avant/après).
5. Écris `docs/livrables/L3_lisez_moi.md` : comment le rejouer, ce qu'il prouve, ce qu'il ne prouve pas.
Commits `AGRO-30 US16: notebook L3 reproductible` (ajuste la clé Jira selon `docs/jira_correspondance.md`) et `AGRO-30 US16: notebook rejoué et copie HTML`.

## 3. Étape B — tri des exigences P1 « partiellement conformes » (sans modifier la matrice)
Il y en a environ 50. Pour CHAQUE exigence P1 « partiellement conforme » : le critère chiffré, ce qui est déjà prouvé (fichier), ce qui manque, et l'effort estimé pour la rendre « conforme » : **petit** (une preuve, un test ou un paragraphe, moins d'une heure), **moyen**, **grand**, **dépend d'une décision de Saliou**. Écris `docs/resultats/tri_partielles_P1.md` (tableau trié par effort) et `.csv`. Ne mets rien « conforme » toi-même : ne propose que ce que les fichiers prouvent. Dis combien de P1 passeraient en conforme avec toutes les actions « petit », puis le total (calcul par script). Ne conclus pas sur le seuil de 70 % (la lecture de « couvertes » attend l'enseignant).
Commit `AGRO-35 US21: tri des exigences P1 partielles`.

## 4. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : un chiffre du notebook qui ne retombe pas sur les tableaux ; une ligne « non évalué » restante qui contredit le rapport ; une exigence « petit » qui dépend en fait d'un jugement de Saliou ; ce qui reste avant le gel.

## 5. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_29.md`, puis arrête-toi.
