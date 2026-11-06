# Consigne 30 — évaluation unique sur T (2025), sur ordre écrit de Saliou

> Écrite par la session « vérification » le 06/11/2026, après le rapport 29. **Cette consigne ne s'exécute que si le message de lancement de Saliou contient son ORDRE ÉCRIT** (phrase exacte plus bas). Sans cette phrase : n'exécute RIEN d'autre que la lecture, et réponds que l'ordre manque. Lis `CLAUDE.md`, puis `docs/resultats/pret_pour_T.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée. **Aucun appel à Gemini.** Branche : `AGRO-38-US25-evaluation-T` à partir de `AGRO-38-US25-corrections-et-notebook` (poussée).
Phrase d'ordre attendue dans le message de Saliou : « Je donne l'ordre écrit de lancer l'évaluation unique sur T (2025), une seule fois, avec les paquets désignés dans pret_pour_T.md. » Vérifie qu'elle y est, mot pour mot ou de sens identique ; sinon arrête-toi.
**T est évalué UNE SEULE FOIS.** Après le lancement : aucun réglage, aucun second essai, aucun choix de modèle sur T, même si le résultat déçoit ou si le script échoue (le marqueur `T_deja_evalue.txt` interdit une seconde exécution ; une relance exigerait une décision écrite de Saliou).

## 1. Étape A — avant le lancement (tout doit être vrai, sinon ARRÊT et rapport)
1. Arbre Git propre (fichiers suivis). `git status -sb` copié dans le rapport.
2. Relance `scripts/verifier_paquets_T.py` : archive l'ancienne fiche sous un nom daté, écris la nouvelle (date et heure UTC). Attendu : « TOUT EST CONFORME ». Commit `AGRO-38 US25: fiche des paquets avant T (06/11)`. L'arbre doit être propre APRÈS ce commit.
3. Contrôle `docs/protocoles/T_deja_evalue.txt` absent, manifeste identique (SHA-256 de `pret_pour_T.md`), contrôle Docker complet vert. Dis-le avant de continuer.
4. Si une condition échoue : arrête-toi, ne lance pas la commande, explique.

## 2. Étape B — le lancement (une seule fois)
La commande exacte de `pret_pour_T.md` §2. Recopie la sortie complète. S'il échoue : ne relance PAS, rends compte (le marqueur dira « commence » ou « termine »).

## 3. Étape C — consigner SANS interpréter
1. Écris `docs/resultats/T_resultats.md` : les chiffres de `T_evaluation_unique.json` et `T_evaluation_unique_par_culture.csv`, TELS QUELS, par culture et au total : RMSE, MAE, R², biais, couverture de l'intervalle à 80 % (cible 76–84 %), erreur sur la production totale si le script la calcule ; pour le paquet principal et le secondaire, et pour les deux références (culture ; département × culture). À côté, les valeurs correspondantes des protocoles S, D, ST (depuis les fichiers déjà produits) pour que Saliou compare. Phrase en tête : « T évaluée une seule fois le 06/11/2026 sur ordre écrit de Saliou ; aucun réglage après ce résultat. »
2. Ne juge pas « bon » ou « mauvais ». Écris seulement : quels critères chiffrés du cahier des charges sont comparables (MET-01 à MET-06, EF-13, INC-01) avec leur seuil et la valeur mesurée, sans proposer de verdict de matrice. Ne modifie PAS `matrice_conformite.csv`.
3. Vérifie que le marqueur est « termine », que l'exécution MLflow existe, que le manifeste est identique et que le modèle n'a pas changé (empreinte).
Commits `AGRO-38 US25: évaluation unique sur T (2025)` (résultats bruts du script) et `AGRO-38 US25: consignation des résultats de T`.

## 4. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : un écart marqué entre T et S/D/ST (dis-le sans l'expliquer comme une certitude) ; une couverture hors de 76–84 % ; une culture ou un département où T est très mauvaise ; ce que T ne prouve pas (une seule année, 377 parcelles) ; ce qui reste à écrire dans L4.

## 5. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_30.md`, puis arrête-toi.
