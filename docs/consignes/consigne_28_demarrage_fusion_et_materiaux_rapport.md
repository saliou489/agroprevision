# Consigne 28 — démarrage de l'ensemble, préparation de la fusion dans main, matériaux du rapport (hors ligne)

> Écrite par la session « vérification » le 05/11/2026 (soir), après le rapport 27. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; **`evaluer_T_unique.py` NON lancé** ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée. **Aucun appel réel à Gemini** (le contrôle de Q15 et Q19 avec la v1 est prévu demain, dans une autre consigne).
Branche : `AGRO-38-US25-demarrage-et-materiaux` à partir de `AGRO-38-US25-retour-v1` (poussée par Saliou). Le fichier `docs/matrice_conformite.csv` est modifié dans l'arbre (EVA-03 passée « conforme », 4 refus sur 5, décision de Saliou le 05/11) : commite-le SANS autre changement. Commit `AGRO-35 US21: EVA-03 conforme (4 refus sur 5)`.

## 1. Étape A — démarrage de l'ensemble (sans appel à Google)
1. Contrôle `.env` : présence seulement des variables (jamais les valeurs). Ports 8010 et 8511 libres. Test TCP de Docker vers Internet (rapport 23).
2. `docker compose --profile api --profile interface up -d`. Vérifie : l'API répond (santé), l'interface répond sur le port 8511, connexion avec un compte de démonstration (`config/comptes_demo.json`, sans afficher de mot de passe), pages Parcelles, Courbe NDVI, Performance, Assistant en MODE DE SECOURS FORCÉ (aucun envoi à Google). Dis ce qui marche et ce qui ne marche pas, avec les messages d'erreur réels (sans secret). Arrête proprement.
3. Si un défaut apparaît : corrige-le seulement s'il est petit et testé ; sinon note-le dans le rapport sans le masquer. Aucune nouvelle fonctionnalité (gel du développement le 06/11).
4. Compte de calls : confirme que la page Assistant, avec « Forcer le mode de secours », n'envoie rien (test ou journal du limiteur : compteur à 0).
Commit `AGRO-36 US22: contrôle de démarrage de l'ensemble` (rapport de test dans `docs/demo/controle_demarrage_05-11.md`).

## 2. Étape B — préparation de la fusion dans main (sans push)
1. Vérifie que `AGRO-38-US25-retour-v1` contient TOUS les commits des branches de travail (cache, tableau de bord, recherche v2, eval-v2, retour v1) : `git branch --contains`, `git log main..HEAD --oneline` (nombre de commits). Ne fais ni merge ni rebase.
2. Écris `docs/scrum/fusion_dans_main.md` : la liste des commits à fusionner par user story (AGRO-33, 36, 37, 38, 39), les commandes exactes que SALIOU lancera (création de la PR depuis `AGRO-38-US25-retour-v1` vers `main`, fusion), le test à lancer avant, et le risque (conflits ? fichiers volumineux ? `.env` ou clés dans l'historique : cherche, sans afficher de valeur). La définition de « terminé » du Jira dit « code fusionné dans main ».
Commit `AGRO-35 US21: plan de fusion dans main`.

## 3. Étape C — matériaux du rapport (AGRO-43), sans rédaction finale
Écris `docs/livrables/rapport_materiaux.md` : pour CHAQUE section du plan du rapport (vérifie le plan exigé dans le cahier des charges ou `docs/livrables/`), la liste des faits, chiffres et fichiers sources utilisables (chemin + ligne ou valeur), et ce qui manque. Au minimum : contexte et données, nettoyage, modèle de prévision (protocoles S, D, R, ST ; T attendu), calibration et intervalles, assistant RAG (index v1, seuil 0,80, résultats eval-v1 relus : 13 exactes, 2 partielles, 5 non), essai v2 non retenu (D-91 rejetée, chiffres), agent et droits, interface, conformité (matrice : 43 P1 sur 144, écart honnête EVA-01/EF-30 : 65 % contre 85 %), limites et honnêteté, Scrum (sprints, burndown). Chaque chiffre porte sa source. Aucun chiffre non retrouvé dans un fichier.
Commit `AGRO-43 rapport: matériaux sourcés`.

## 4. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : un défaut au démarrage que la démonstration ferait apparaître ; un secret ou une donnée de 2025 dans l'historique git ; un chiffre du rapport qui n'a pas de source ; ce qui reste avant le gel du 06/11.

## 5. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_28.md`, puis arrête-toi.
