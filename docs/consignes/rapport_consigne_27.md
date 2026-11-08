# Rapport d'exécution — consigne 27 (retour à la recherche v1, D-91 rejetée, matrice sur eval-v1)

> Exécutée le 05/11/2026, de 13:58Z à 15:40Z environ, sur la branche locale `AGRO-38-US25-retour-v1`, créée à partir de `AGRO-38-US25-eval-v2` (808e7ae, plus ta relecture). **Aucun appel réel à Gemini** (tout hors ligne). **Aucun push, aucune PR.** **T non lancé.** Manifeste identique ; clé jamais lue ni affichée.
> Message de lancement : « Décision de Saliou : option A, retour à la recherche v1 pour la démo et le rapport. D-91 est rejetée et D-92 est validée. »

## À lire d'abord

1. **Le système servi est revenu à la v1, à l'identique** : index reconstruit hors ligne, **132 passages, empreinte `249a338906096e34bf8199f057cd6c320f96dbbd7b255e40445c009de1fef22e`, identique à l'ancienne** ; mesure des 16 questions : **13 sur 16, comme la v1 notée, mêmes documents dans le top 3, aucun écart** (contrôle : 4 sur 6, aucun écart).
2. **La v2 reste un essai documenté** : `AGRO_RECHERCHE_VERSION=v2` la reconstruit ; défaut `v1`. D-91 est **REJETÉE**, D-92 **VALIDÉE**.
3. **Matrice : 42 P1 conformes avant, 42 après** : aucun seuil nouveau atteint sans interprétation sur la base de eval-v1.
4. **Cache** : vide (0 fichier dans `artefacts/cache_reponses/`) : rien d'ancien ne peut être servi.

## Étape A — relecture eval-v2 (commit df22d59)

`evaluation_reference_eval-v2_relecture.csv` et `.md` commités tels quels. Comptés : 13 exactes, 2 partielles (Q14, Q20), 4 non (Q01, Q05, Q16, Q17), Q12 sans verdict (erreur 503), conforme à ton résumé. `questions_controle_v2.csv` n'était plus modifié (commité en consigne 26).

## Étape B — retour à la v1 (commit a0398e5)

- `src/agroprevision/rag/corpus.py` : `DECOUPAGES = {"v1": (300, 500), "v2": (150, 250)}`, `version_recherche()` lit `AGRO_RECHERCHE_VERSION` (vide ou absente : `v1` ; valeur inconnue : refus). `MOTS_MIN`, `MOTS_MAX` = v1. `scripts/indexer_corpus.py` découpe selon la version et l'écrit dans `US23_ingestion.json`. Tests : les deux versions se construisent, v1 par défaut, version inconnue refusée. Le code v2 (et les options nettoyage et titre) n'est pas supprimé.
- **Index v1 reconstruit** : 140 passages avant exclusion, 8 exclus, **132 servis**, empreinte **identique** à celle notée dans `docs/resultats/recherche_v2.md`. `US23_ingestion.json` comparé à sa version commitée d'avant la v2 (`ed23653^`) : seule différence, le champ ajouté `"version_recherche": "v1"`.
- **Mesure sur l'index reconstruit** (`scripts/controler_index_servi.py` → `docs/resultats/retour_v1_controle.md`, règle de eval-v1) : référence 13 sur 16 notés, 13 mesurés ; contrôle 4 sur 6 notés, 4 mesurés ; 0 écart de résultat et 0 écart dans les documents du top 3, question par question.
- **Cache** : l'empreinte v1 redevient l'empreinte courante. Le dossier du cache est **vide** : aucune entrée v1 ni v2 n'existe, donc aucune ne peut être servie. Si des entrées v1 existaient, elles seraient de nouveau valables pendant 7 jours (D-92) et la clé comprend la question, les passages, le prompt, le modèle et l'empreinte : une réponse v1 serait servie pour la même question v1. **Le plus prudent reste de vider le cache de démonstration avant la répétition** (écrit au calendrier).

## Étape C — décisions (commit 4168ca9)

- **D-91 → REJETÉE par Saliou le 05/11/2026**, raisons chiffrées : métrique corrigée 14 sur 16 (et non 15) ; Q01 et Q16, exactes en v1, deviennent des refus en eval-v2 ; Q20 recule côté recherche ; gain net modeste (eval-v2 : 13 / 2 / 4 et Q12 sans réponse, contre 13 / 2 / 5 en eval-v1 ; gains Q08, Q13, Q14 non → partielle, Q19) ; 3 questions de contrôle sur 6 partagent un passage avec une question de référence. **Le « nettoyage seul » (option C) reste une piste non testée en réel.** Les corrections de l'agent sont conservées. L'historique de la proposition reste écrit en dessous.
- **D-92 → VALIDÉE par Saliou le 05/11/2026** (confirmée en consigne 27).
- `docs/resultats/recherche_v2.md` : encadré « **ESSAI NON RETENU — voir D-91** » en tête.

## Étape D — matrice et calendrier (commit f2d8bd9)

- `docs/resultats/matrice_propositions_eval.md` recalculé sur **eval-v1** (base retenue) ; nouvelle section « signalé à part, NON compté » : les corrections de l'agent n'ont été contrôlées que dans des séries faites avec la v2 (`eval-v1b-correction`, `eval-v2`, où tu as jugé Q15 et Q19 exactes) ; elles ne changent aucune ligne (EVA-03 garde Q19 « partielle » de eval-v1).
- `docs/matrice_conformite.csv` : **aucun statut changé** (commentaires « consigne 27 » ajoutés aux lignes d'évaluation). **P1 conformes : 42 avant, 42 après** (partielles 48, à réaliser 49), calculé par script.
- Calendrier : ligne du 05/11 après-midi (J-1 du gel) et plan jusqu'au 10/11 (vider le cache avant les captures et la répétition).

## Commits (5, chacun après un contrôle Docker vert, sur son seul contenu)

| Commit | Message |
|---|---|
| df22d59 | AGRO-38 US25: relecture de Saliou, eval-v2 |
| a0398e5 | AGRO-38 US25: retour à la recherche v1 par défaut |
| 4168ca9 | AGRO-38 US25: D-91 rejetée, v2 documentée comme essai |
| f2d8bd9 | AGRO-35 US21: matrice sur la base de eval-v1 relue |
| (suivant) | AGRO-38 US25: consigne 27 et rapport d'exécution |

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=controler_index_servi --cov=propositions_matrice_eval --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
scripts/controler_index_servi.py                   22      0   100%
src/agroprevision/rag/corpus.py                   110      1    99%
TOTAL                                            2650     24    99%
666 passed in 420.35s (0:07:00)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Index v1 reconstruit : aucun écart.** Même empreinte, mêmes 132 passages, mêmes top 3 sur les 22 questions. Le retour est donc exact, pas approché.
2. **Ce que le retour à la v1 fait perdre à la démonstration** : Q08 et Q13 redeviennent des refus (« je ne sais pas » alors que l'information existe), Q14 redevient « non » (mauvaise lecture), Q17 reste manquée. À ne pas poser au jury, ou à présenter comme limite connue. En échange, Q01 et Q16 redeviennent des réponses exactes.
3. **L'agent présenté n'a jamais été mesuré avec la v1.** Ses corrections (format, sources, droits) n'ont été contrôlées qu'avec la recherche v2 (Q15 et Q19, jugées exactes par toi en eval-v2). Avec la v1, elles devraient se comporter pareil (elles ne dépendent pas de l'index), mais ce n'est pas mesuré. Ta remarque sur Q19 (« refuse aussi pour un technicien qui y a droit dans le tableau de bord ») vaut pour les deux versions.
4. **Des exigences paraissent remplies mais dépendent de ton jugement** :
   - EVA-03 (4 sur 5) n'est atteint que si Q10, Q11, Q12, Q15, Q19 sont les « 5 hors corpus » ;
   - EVA-01 et EF-30 ne sont jugés non conformes (65 %) que si « exacte » vaut « fidèle aux sources ».
   - EF-33 est conforme par une détection automatique simple.
5. **Avant l'ordre T** : la fiche des paquets du 05/11 12:45 a été faite avant les 5 commits de cette consigne ; elle exige un arbre propre et la consigne qui lancera T devra la refaire juste avant (rien n'a touché les paquets, les données ni les protocoles).

**Questions pour Saliou** :
1. EVA-01 et EF-30 : « exacte » dans tes fiches vaut-il « fidèle aux sources » ? Si oui, non conformes (13 sur 20, 65 % contre 85 %).
2. EVA-03 : les « 5 questions hors corpus » sont-elles Q10, Q11, Q12, Q15 et Q19 ? Si oui, 4 sur 5 : seuil atteint.
3. Pour la démonstration, retires-tu Q08, Q13, Q14 et Q17 des questions à poser, ou les montres-tu comme limites connues ?
4. Veux-tu une petite série de contrôle de l'agent sur la v1 (Q15, Q19 : 2 appels, un autre jour que la démonstration) ?
5. Donnes-tu l'ordre écrit de l'évaluation T, et quand ?
