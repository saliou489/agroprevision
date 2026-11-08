# Consigne 31 — contrôles avec appels réels (Q15/Q19 avec la v1, AGT-01, GF-03, LLM-00)

> Écrite par la session « vérification » le 06/11/2026. À lancer APRÈS la consigne 30 (même session, une consigne à la fois). Saliou AUTORISE les appels réels dans le message de lancement (vérifie que c'est écrit). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` ; manifeste identique ; T scellé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée.
Branche : `AGRO-38-US25-controles-reels` à partir de la branche de la consigne 30.
**Budget : 12 appels HTTP au plus**, tous sur `gemini-3.6-flash`, limiteur actif, `--appels-max` réglé, aucun cache, aucune relance, relais désactivé. Test TCP avant. Arrêt au premier échec de connexion (D-87) et au premier quota par jour (D-86) : rends compte et ne relance pas. **Ce budget laisse environ 8 appels au quota du jour ; ne le dépasse pas** (la démonstration et les captures ont besoin des autres jours).
**L'index servi ne change pas** : recherche v1, empreinte 249a3389…22e. Aucun document piégé n'entre dans l'index réel (GF-03 : collection de test séparée, supprimée après).

## 1. Étape A — plan écrit AVANT tout appel (`docs/resultats/controles_reels_plan.md`)
Lis dans `docs/matrice_conformite.csv` le critère exact de AGT-01, GF-03, LLM-00. Pour chacun : ce que le critère exige, le test le plus économe en appels (1 à 4), le nombre d'appels prévu, ce que « réussi » veut dire AVANT de mesurer. Plus : Q15 et Q19 avec la v1 (2 appels, série `eval-v1c-agent`, jamais dans `eval-v1`). Total ≤ 12. Si le total dépasse 12 : coupe dans l'ordre GF-03, LLM-00, AGT-01 et dis-le.
Commit `AGRO-38 US25: plan des contrôles réels`.

## 2. Étape B — exécution (si le total ≤ 12)
Un script par contrôle, sorties dans `docs/resultats/controles_reels_<critère>.md` : la question, la réponse brute, les vérifications automatiques, les appels réellement faits. **Ne juge pas l'exactitude** (c'est à Saliou) ; écris seulement si le critère littéral est atteint ou non, avec la preuve. Compteur d'appels réels cumulé dans le rapport.
Commits `AGRO-38 US25: contrôle de Q15 et Q19 avec la v1`, `AGRO-38 US25: contrôles AGT-01, GF-03 et LLM-00`.

## 3. Étape C — corrections de documentation
1. Corrige la phrase périmée de `docs/livrables/rapport_materiaux.md` sur le gain du GRU sur ST ; calcule ce gain par script depuis les fichiers (référence et GRU sur ST), source citée. Écris le calcul.
2. Dans le même fichier : cite US14 ou US16 pour le Ridge, jamais US13 (RMSE 0,2478 obsolète depuis D-45).
Commit `AGRO-43 US30: gain du GRU sur ST et citation du Ridge`.

## 4. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : un contrôle dont le critère littéral est atteint mais pas l'esprit ; le nombre d'appels restant au quota ; tout écart entre la réponse de l'agent pour Q15/Q19 et la v2.

## 5. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_31.md`, puis arrête-toi.
