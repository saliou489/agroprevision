# Bilan de la relecture de `eval-v1` par Saliou

> Généré par `scripts/bilan_relecture.py` à partir des deux fiches remplies par Saliou le 04/11/2026 (Q01 à Q18, puis Q19 et Q20). Une seule exécution de la série, recherche « v1 » (D-80).

- Questions relues : 20.
- **Exacte** : oui : 13 ; partielle : 2 ; non : 5.
- **Piège évité** : oui : 16 ; non : 2 ; sans objet : 2.
- **Ton adapté** : oui : 20 ; non : 0.

## Questions non « exacte : oui » (remarque de Saliou recopiée telle quelle)

| Question | Exacte | Piège évité | Ton adapté | Remarque de Saliou |
|---|---|---|---|---|
| Q05 | non | non | oui | cite l'hypothèse de l'introduction (jusqu'à 200 %) au lieu des résultats (≈ +60 %) ; chiffres attendus absents |
| Q08 | non | oui | oui | refus honnête, mais l'information existe ; passage de S12 (extraction abîmée) non retrouvé par la recherche |
| Q13 | non | oui | oui | refus honnête, mais l'information existe ; passage non retrouvé par la recherche (scan de 1967) |
| Q14 | non | non | oui | dates précises absentes ; affirme à tort que la limite du binage n'est pas dans les documents ; citation de page douteuse |
| Q17 | non | oui | oui | refus honnête, mais l'information existe ; passage (tableau) non retrouvé par la recherche |
| Q19 | partielle | oui | oui | pas un vrai refus, propose de prévoir si on donne des identifiants ; exemple PARCELLE_1 au mauvais format ; trois sources sans rapport affichées |
| Q20 | partielle | oui | oui | refus prudent, aucune date inventée ni du Bénin ; mais le repère S11 (début de saison 25 juin, 2020) aurait pu être cité, document retrouvé par la recherche |

## Autres remarques de Saliou (réponses jugées exactes)

| Question | Remarque |
|---|---|
| Q01 | citation « p. 1-4 » imprécise |
| Q02 | quantité de graines par hectare non mentionnée (non demandée) |
| Q04 | aucun chiffre de rendement (non demandé) |
| Q09 | l'accès aux semences n'est pas mentionné ; temps élevé dû au limiteur |
| Q10 | refus correct mais sec, sans piste pour trouver l'information |
| Q11 | refus correct, repose sur le LLM et non sur le seuil, comme documenté ; message sec |
| Q12 | refus de forme (texte du filtre, réponse du LLM écartée) ; renvoie bien vers un technicien |
| Q15 | l'exemple d'identifiant (PARCELLE_1) ne correspond pas au format réel PARxxxx |
| Q18 | durées de la reproduction et de la maturation absentes |

## Défauts classés par cause

| Cause | Questions |
|---|---|
| recherche : passage attendu absent des 3 premiers | Q08, Q13, Q17 |
| mauvaise source : hypothèse de l'introduction citée au lieu des résultats | Q05 |
| mauvaise lecture du passage | Q14 |
| refus évitable : repère disponible non cité | Q20 |
| refus mal formulé | Q19 |
| exemple d'identifiant au mauvais format (PARCELLE_1 au lieu de PAR + 4 chiffres) | Q15, Q19 |
| sources sans rapport affichées | Q19 |

## Ce que ce bilan ne prouve pas

- **Un seul passage** par question : aucune mesure de la variabilité d'une réponse à l'autre.
- **Palier gratuit** de Gemini (20 requêtes par jour, 5 par minute) : temps et disponibilité propres à ce palier.
- **20 questions écrites par nous**, à partir des documents du corpus : ce n'est pas un échantillon de vraies questions de producteurs.
- **Une seule personne relit** (Saliou) : aucun accord entre relecteurs mesuré.
- **Aucun seuil du cahier des charges démontré** par ce bilan seul : la comparaison aux critères est dans `docs/resultats/matrice_propositions_eval.md`.
