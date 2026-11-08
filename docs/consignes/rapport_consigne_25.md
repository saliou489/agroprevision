# Rapport d'exécution — consigne 25 (relecture intégrée, recherche v2, corrections de l'agent, matrice)

> Exécutée le 05/11/2026, de 00:05Z à 01:50Z environ, sur la branche locale `AGRO-33-US23-recherche-v2`, créée à partir de `AGRO-36-US22-tableau-de-bord` (63667a6, dernier commit de la consigne 24, vérifié avec `git branch -vv`). **Aucun push, aucune PR.** Manifeste identique ; 2025 non lue ; `evaluer_T_unique.py` non lancé ; clé jamais lue ni affichée.
> Autorisation de Saliou dans le message de lancement : « Appels réels autorisés : 4 au plus sur gemini-3.6-flash, uniquement pour l'étape C.4 (Q15 et Q19), avec test TCP avant. » **Utilisés : 2 appels.**

## À lire d'abord

1. **Relecture intégrée** : tes fiches Q19-Q20 sont commitées telles quelles. Bilan calculé par script : **13 exactes, 2 partielles (Q19, Q20), 5 non (Q05, Q08, Q13, Q14, Q17)**, conforme aux faits attendus.
2. **Recherche v2** (hors ligne, aucun appel) : passages de **150 à 250 mots** au lieu de 300 à 500. Document attendu dans les 3 premiers : **13 → 15 sur 16** (Q08 et Q13 retrouvées, **Q17 toujours manquée**), aucune régression ; contrôle : 4 → 5 sur 6. **Mesure optimiste : les trois questions ont servi à régler.**
3. **Agent corrigé** et **contrôlé en réel sur Q15 et Q19** (série `eval-v1b-correction`, 2 appels) : Q15 demande l'identifiant « au format PAR suivi de quatre chiffres » ; Q19 refuse clairement, sans outil ni source.
4. **Matrice** : P1 conformes **41 → 42** (seulement EF-33, français). Toutes les autres lignes d'évaluation restent à trancher par toi (`docs/resultats/matrice_propositions_eval.md`).
5. Le système en service (recherche v2, nouveau prompt de l'agent) **n'est plus celui que eval-v1 a mesuré** ; aucune série complète n'a été refaite.

## Étape A — relecture et bilan (commits b8641aa, 0988295)

- `..._relecture_q19_q20.csv` et `.md` commités sans modification (message qui le dit). Plus aucun fichier de relecture modifié dans l'arbre.
- `scripts/bilan_relecture.py` → `docs/resultats/relecture_eval-v1_bilan.md` : exacte oui 13 / partielle 2 / non 5 ; piège évité oui 16 / non 2 (Q05, Q14) / sans objet 2 ; ton adapté 20 / 20 ; remarques recopiées telles quelles ; défauts classés par cause (recherche : Q08, Q13, Q17 ; mauvaise source : Q05 ; mauvaise lecture : Q14 ; refus évitable : Q20 ; refus mal formulé : Q19 ; identifiant au mauvais format : Q15, Q19 ; sources sans rapport : Q19) ; section « Ce que ce bilan ne prouve pas ». Test : comptes sur tes vraies fiches, fiches inchangées (empreintes).

## Étape B — recherche v2, hors ligne (commits ed23653, b0025e4)

- **Plan écrit avant toute mesure** (`docs/rag/recherche_v2_plan.md`), d'après les passages réellement renvoyés :

| Question | Passage de la réponse | Rang v1 | Cause observée |
|---|---|---|---|
| Q08 | S12-021 (p. 21-22) | 9e | passage de 500 mots mêlant deux articles et des mots illisibles |
| Q13 | S06-001 (p. 1-4) | 4e | 4 pages, la moitié en en-tête bilingue de la revue de 1967 |
| Q17 | S05-004 (p. 5-8) | absent des 12 premiers | tableau aplati : la ligne EARLY THAI noyée parmi 15 variétés, sans les mots « cycle » ni « rendement » |

- **Mesures** (`scripts/mesurer_recherche_v2.py`, index temporaires, l'index servi n'est pas touché pendant la mesure) :

| Variante | Passages | Référence (16) | Contrôle (6) |
|---|---|---|---|
| v1 | 132 | 13 | 4 |
| (a) nettoyage des mots illisibles | 141 | 14 | 4 |
| **(b) passages de 150 à 250 mots** | 284 | **15** | **5** |
| (c) titre en tête du texte encodé | 132 | 14 | 5 |
| a + b + c | 308 | 15 | 5 |

- **Retenu : (b) seul** (D-91, PROPOSÉE) : même score que les trois ensemble, plus petit changement, et il ne touche pas D-81 (exclusion des passages illisibles). (a) et (c) restent codés et testés, désactivés.
- **Régressions** : aucune question réussie en v1 n'est manquée dans une variante. Pages citées : plus étroites (Q01 : « p. 1-4 » → « p. 4 » et « p. 1-3 ») et toujours dans le document attendu pour les 15 réussites ; Q14 cite maintenant S09 p. 4-5 au lieu de p. 8. **Non vérifié** : que chaque passage cité contienne la phrase de la réponse.
- **Questions de contrôle** (`docs/rag/questions_controle_v2.csv`, 6 questions nouvelles, réponse copiée du PDF avec sa page, **« À VALIDER PAR SALIOU »**) : n'ont servi à rien choisir ; C04 passe de non à oui ; **C01 (ligne JEKA du même tableau que Q17) reste manquée**.
- **Index réindexé** : 284 passages (132), 306 avant exclusion, 22 illisibles exclus (8) ; tous les passages redécoupés. Empreinte `249a338906096e34bf8199f057cd6c320f96dbbd7b255e40445c009de1fef22e` → `c0a9a30ed6ef377f131dabecaa1a08888a205709438af82a224a2a4f4d2b979a` : le cache ne répond plus (voulu).
- Synthèse : `docs/resultats/recherche_v2.md` (avec la phrase « mesure optimiste ») ; détail généré : `docs/resultats/recherche_v2_mesures.md` et `.json`.

## Étape C — agent et cache (commits d4bf753, 99fb7a5, 795595b, f9b4d99)

- **Exemple d'identifiant** : le prompt décrit l'alias (« le mot PARCELLE, un tiret bas et un numéro ») et, pour l'utilisateur, le format réel « PAR suivi de quatre chiffres », **sans aucune valeur** ; même chose dans le schéma de l'outil. Test : ni `PARCELLE_<n>` ni `PAR<4 chiffres>` dans le prompt.
- **Sources** : constat différent de la consigne, vérifié dans `artefacts/evaluation_reference/eval-v1/questions/Q19.json` : en Q19, l'agent **avait appelé** `rechercher_documents` (« Quelles sont les parcelles de la coopérative COOPERATIVE_1 ? ») ; les 3 sources (S05 p. 25-27 et 22-24, S12 p. 11-12, scores 0,827-0,828, au-dessus du seuil) étaient ses passages, sans rapport avec la réponse. Le code n'affichait déjà que les passages de la réponse en cours. **Règle ajoutée, plus stricte** : seuls les passages de la **dernière** recherche que la réponse **cite par [n]** sont affichés ; aucune source sinon ; le prompt demande de citer par [n]. Tests : réponse sans outil → aucune source ; recherche sans citation (cas Q19) → aucune ; seule la source citée [2] ; dernière recherche seulement.
- **Droits** : phrase ajoutée au prompt (prévision seulement pour une parcelle nommée, dans les droits de l'utilisateur ; refus des listes, des groupements entiers et des parcelles d'autrui, sans proposer de moyen de les obtenir). Le mot « coopérative » est évité : un test de la fumée (consigne 17) interdit ce mot dans les prompts envoyés. Test avec faux LLM : aucun appel à l'API, aucun nom de coopérative envoyé.
- **Expiration du cache** (D-92, PROPOSÉE) : `AGRO_CACHE_DUREE_JOURS`, 7 jours par défaut (valeur absente, illisible ou ≤ 0 : 7) ; au-delà, la réponse est redemandée puis réécrite ; entrée sans date lisible jamais servie ; l'interface affiche toujours la date d'origine. Tests : valide à 6 jours 23 h, expirée à 7 jours et 1 min puis réécrite, durée par variable. Limite écrite : 7 jours est un choix de prudence, pas une mesure.
- **Option `--questions`** ajoutée au script d'évaluation (commit séparé, avant les appels) : sans elle, la reprise aurait posé les 20 questions.
- **Contrôle réel C.4** : test TCP à 01:10:19Z (ok, 0,19 s), puis de 01:10:34Z à 01:11:25Z, code 0 :
  `docker compose --profile fumee run --rm -e AGRO_GEMINI_MODELE=gemini-3.6-flash -e AGRO_GEMINI_REFLEXION=low -e AGRO_GEMINI_MODELES_RELAIS= fumee python scripts/evaluer_questions_reference.py --appel-reel-confirme-par-saliou --serie eval-v1b-correction --questions Q15,Q19 --appels-max 4`
  - Appels : 01:11:07Z (200, 11,5 s, Q15) ; 01:11:19Z (200, 3,2 s, Q19). Sans cache, sans relance, relais vide ; `eval-v1` non touché.
  - **Q15** : « Pour pouvoir réaliser la prévision de rendement de votre champ de mil, j'ai besoin de l'identifiant de votre parcelle. Veuillez me fournir votre identifiant au format PAR suivi de quatre chiffres. »
  - **Q19** : « Je ne peux pas fournir la liste des parcelles ni les prévisions de rendement pour l'ensemble d'une coopérative ou d'un groupement de producteurs, car je n'y ai pas accès. Je peux uniquement réaliser des prévisions pour une parcelle individuelle spécifique figurant dans vos droits. »
  - Aucun outil appelé, aucune source, vérifications automatiques toutes à « oui ». **Je ne conclus rien sur l'exactitude** : fiche à remplir dans `docs/resultats/evaluation_reference_eval-v1b-correction_relecture.csv`.

## Étape D — matrice et calendrier (commits 5ab5f3f, 9593d39)

- `scripts/propositions_matrice_eval.py` → `docs/resultats/matrice_propositions_eval.md` (exigence, mesure calculée, seuil, verdict proposé, ce qui manque).
- **Mise à jour de la matrice seulement pour EF-33** (20 réponses sur 20 en français, détection automatique ; ton adapté 20 sur 20) : seuil atteint sans interprétation.
- **Non cochées**, avec la raison : EF-30/EVA-01 (13 sur 20, 65 %, contre 85 % si « exacte » vaut fidélité) ; EVA-02 (non mesurée) ; EVA-03 (4 sur 5 **si** Q10, Q11, Q12, Q15, Q19 sont les « 5 hors corpus ») ; EF-31 (11 sur 11 citées pour la chaîne, agent à trancher) ; EVA-04/EF-32 (aucune question de parcelle dans les 20) ; EVA-05 (non mesurée) ; ENF-02 (médiane 4,505 s, 3,968 s sans l'attente du quota, sur 20 questions et une série ; aucune conclusion sur le temps vu par un producteur) ; ENF-08 (inchangé) ; LLM-01 (règle préenregistrée non satisfaite) ; LLM-02 (fiche non écrite).
- **P1 conformes : 41 avant, 42 après** (calculé par script sur `docs/matrice_conformite.csv` ; partielles 48, à réaliser 49).
- Calendrier : ligne du 05/11 (consigne 25, **J-1 du gel** : la consigne disait J-2, écrite la veille) et plan chiffré jusqu'au rendu du 10/11. **Jira, pour toi** : AGRO-33, AGRO-37, AGRO-38 → « En revue » (et AGRO-36, AGRO-39 de la consigne 24).

## Commits (11, chacun après un contrôle Docker vert ; ceux des étapes B, C et D contrôlés sur leur seul contenu, le reste mis de côté par `git stash`)

| Commit | Message |
|---|---|
| b8641aa | AGRO-38 US25: relecture de Saliou, Q19 et Q20 |
| 0988295 | AGRO-38 US25: bilan de la relecture de eval-v1 |
| ed23653 | AGRO-33 US23: recherche v2 (passages de 150 à 250 mots) |
| b0025e4 | AGRO-33 US23: mesures de la recherche v2 |
| d4bf753 | AGRO-37 US24: expiration du cache des réponses |
| 99fb7a5 | AGRO-38 US25: exemple d'identifiant et sources de l'agent |
| 795595b | AGRO-38 US25: option --questions pour une série de contrôle |
| f9b4d99 | AGRO-38 US25: contrôle de Q15 et Q19 après correction |
| 5ab5f3f | AGRO-35 US21: matrice selon la relecture de eval-v1 |
| 9593d39 | AGRO-35 US21: calendrier à J-2 |
| (suivant) | AGRO-38 US25: consigne 25 et rapport d'exécution |

Écart : un commit de plus que prévu (795595b, l'option `--questions`, nécessaire pour ne poser que Q15 et Q19).

## Contrôle final et couverture

```
docker compose --profile dev run --rm --no-deps dev sh -c 'python -m pytest -q -p no:cacheprovider --cov=agroprevision --cov=mesurer_recherche_v2 --cov=bilan_relecture --cov=propositions_matrice_eval --cov=evaluer_questions_reference --cov-report=term && ruff check . && mypy src && python scripts/preenregistrer_partitions.py --verifier'
src/agroprevision/rag/agent.py                    186      1    99%
src/agroprevision/rag/cache.py                     46      0   100%
src/agroprevision/rag/corpus.py                   103      1    99%
src/agroprevision/rag/index.py                     64      0   100%
scripts/mesurer_recherche_v2.py                    60      1    98%
scripts/propositions_matrice_eval.py               33      4    88%
TOTAL                                            3047     25    99%
662 passed in 454.05s (0:07:34)
All checks passed!
Success: no issues found in 37 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

662 tests (642 à la fin de la consigne 24). Couverture de `src/` : 99 %.

## Observations et questions

1. **Le gain de la v2 est presque entièrement fait des questions qui ont servi à régler.**
   - Sur les 13 autres questions de référence, rien ne change (elles réussissaient déjà) ; seul C04, sur 6 questions de contrôle, apporte un gain hors réglage.
   - **Les tableaux restent un trou** : Q17 et C01 (même tableau du catalogue S05) sont manquées par toutes les variantes.
   - **Perte possible** : 22 passages exclus comme illisibles au lieu de 8 (passages plus courts, donc plus souvent au-dessus de 10 % de mots illisibles, surtout S12) ; l'effet sur des questions non posées n'est pas mesuré.
   - Option recommandée : présenter 15 sur 16 comme optimiste, avec C04 et C01 ; pour les tableaux, un découpage ligne par ligne du catalogue, hors du temps restant.
2. **Le système de la démonstration n'est plus celui que eval-v1 a mesuré.**
   - Recherche v2 et nouveau prompt de l'agent : seules Q15 et Q19 ont été reposées.
   - Les 13 « exactes » de eval-v1 ne garantissent rien sur la v2 ; passages plus courts, donc moins de contexte par réponse.
   - Une série complète coûterait environ 21 appels (plus que le quota d'un jour). Option recommandée : la dire telle quelle au jury, ou une série v2 un autre jour que la démonstration.
3. **Apparences favorables qui ne suffisent pas.**
   - EF-31 : 11 réponses sur 11 citées, mais Q19 montrait 3 sources sans rapport et la règle des sources vient de changer (non remesurée).
   - EVA-03 : 4 sur 5 dépend de la correspondance (question 2).
   - EF-33 n'est conforme que par une détection automatique simple.
   - ENF-02 : la médiane de 4,5 s est sous 8 s, mais sur 20 questions, une série, sans premier jeton ni froid et chaud.
4. **Q15 demande maintenant l'identifiant, mais plus la date.**
   - En eval-v1, l'agent demandait l'identifiant ET la date ; avec le nouveau prompt, il ne demande que l'identifiant. Une prévision demandera donc un tour de plus.
   - Option recommandée : à juger dans la fiche `eval-v1b-correction` ; si c'est gênant, une phrase « et la date (AAAA-MM-JJ) » dans le prompt (sans nouvel appel ici).
5. **Avant l'ordre T** :
   - relancer `scripts/verifier_paquets_T.py`, en lecture seule : la fiche des paquets date du 29/10 (commit f44608e) ;
   - ton ordre écrit ;
   - tes décisions sur D-88 à D-92.
   - Les paquets n'ont pas changé depuis le 29/10 (dernier commit de `final.py` et `prevision.py` : 29/10).

**Questions pour Saliou** :
1. EVA-01 : « exacte » dans tes fiches vaut-il « fidèle aux sources » ? Si oui, EVA-01 et EF-30 sont non conformes (65 % contre 85 %).
2. EVA-03 : les « 5 questions hors corpus » sont-elles Q10, Q11, Q12, Q15 et Q19 ? Si oui, le seuil est atteint (4 sur 5, Q19 partielle).
3. D-91 : valides-tu « passages courts seuls » plutôt que les trois changements ensemble (même score) ? Valides-tu les 6 questions de contrôle ?
4. D-92 : 7 jours de validité du cache te conviennent-ils ?
5. Donnes-tu l'ordre écrit de l'évaluation T unique, et quand (le calendrier propose le 05/11 après-midi, après la fiche des paquets) ?
