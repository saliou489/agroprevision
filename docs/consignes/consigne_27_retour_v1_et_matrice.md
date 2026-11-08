# Consigne 27 — retour à la recherche v1 (D-91 rejetée), relecture eval-v2 commitée, matrice

> Écrite par la session « vérification » le 05/11/2026, après le rapport 26. Saliou a relu eval-v2 (fichiers `docs/resultats/evaluation_reference_eval-v2_relecture.csv` et `.md`, verdicts DÉJÀ remplis : ne les modifie pas). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; **`evaluer_T_unique.py` NON lancé** (aucun ordre écrit de Saliou à ce jour) ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée.
**Aucun appel réel à Gemini.** Tout est hors ligne.
Branche : `AGRO-38-US25-retour-v1` à partir de `AGRO-38-US25-eval-v2` (808e7ae + relecture).

## 1. Décision de Saliou (05/11/2026)
Après relecture : eval-v1 = 13 exactes / 2 partielles / 5 non ; eval-v2 = 13 / 2 / 4 (Q12 sans réponse). Gains v2 : Q08, Q13, Q14 (non → partielle), Q19. Pertes : Q01 et Q16 (exactes → refus). Q05, Q17 inchangées, Q20 en recul côté recherche. La métrique de D-91 avait été surestimée (15/16 au lieu de 14/16). **Saliou choisit l'option A : la démonstration et le rapport reposent sur le système v1 (mesuré et relu). La v2 est conservée comme essai documenté, non retenu.** Les corrections de l'agent (identifiant, sources, droits) restent : elles sont indépendantes de l'index.

## 2. Étape A — commit de la relecture
Commite les deux fiches `evaluer..._eval-v2_relecture` (csv et md) et `docs/rag/questions_controle_v2.csv` s'il reste modifié, SANS les changer. Commit `AGRO-38 US25: relecture de Saliou, eval-v2`.

## 3. Étape B — retour à la recherche v1 (hors ligne)
1. Rends la version de la recherche **choisissable** par une variable (ex. `AGRO_RECHERCHE_VERSION`, défaut `v1`), sans supprimer le code v2 (essai documenté, testé). Test : les deux versions se construisent.
2. Reconstruis l'index v1 hors ligne. **Contrôle** : son empreinte doit être IDENTIQUE à l'ancienne empreinte v1 notée dans `docs/resultats/recherche_v2.md`, avec 132 passages. Sinon, dis-le et ne conclus pas.
3. Refais la mesure des 16 questions de corpus sur l'index v1 reconstruit : les résultats doivent égaler ceux déjà notés pour v1 (écris les deux colonnes). Écart = à déclarer.
4. Le cache : l'empreinte v1 redevient l'empreinte courante ; dis si des entrées de la v2 ou de la v1 sont encore valables (D-92) et si cela peut servir une mauvaise réponse. Le plus prudent : vider le cache de démonstration avant la répétition, dis-le.
Commit `AGRO-38 US25: retour à la recherche v1 par défaut`.

## 4. Étape C — décisions
1. **D-91 → REJETÉE par Saliou le 05/11/2026**, avec les raisons chiffrées ci-dessus (métrique corrigée 14/16, pertes Q01 et Q16, recul de Q20, gain net modeste, 3 questions de contrôle sur 6 partageant un passage avec une question de référence). Ajoute que le « nettoyage seul » (option C) reste une piste non testée.
2. D-92 (cache 7 jours) : VALIDÉE par Saliou (rappelle la date).
3. `docs/resultats/recherche_v2.md` : ajoute en tête un encadré « Essai non retenu — voir D-91 ».
Commit `AGRO-38 US25: D-91 rejetée, v2 documentée comme essai`.

## 5. Étape D — matrice (base : eval-v1 relue)
1. Recalcule les propositions de `docs/resultats/matrice_propositions_eval.md` sur eval-v1 (système retenu). Les corrections de l'agent contrôlées seulement sur eval-v2 (Q15, Q19) sont signalées à part, **non comptées** comme preuve du système v1.
2. Ne mets à jour `docs/matrice_conformite.csv` que là où le seuil est atteint sans interprétation. Les points qui demandent une décision de Saliou (EVA-01/EF-30 fidélité vs exactitude, EVA-03 définition des 5 hors-corpus : Q10, Q11, Q12, Q15, Q19) restent dans « Questions pour Saliou ».
3. P1 conformes avant/après, par script. Calendrier à J-1 du gel (06/11).
Commit `AGRO-35 US21: matrice sur la base de eval-v1 relue`.

## 6. Esprit critique
« Observations et questions » : 5 points au plus. Cherche : tout écart entre l'index v1 reconstruit et l'ancien ; ce que le retour à la v1 fait perdre à la démonstration (Q08, Q13 restent des refus) ; une exigence qui paraît remplie mais dépend d'un jugement de Saliou.

## 7. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_27.md`, puis arrête-toi.
