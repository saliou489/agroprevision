# Recherche v2 : mesures hors ligne (générées)

> Généré par `scripts/mesurer_recherche_v2.py`. **Mesure optimiste : les trois questions Q08, Q13 et Q17 ont servi à régler.** Métrique de eval-v1 : document attendu dans les 3 premiers passages (filtre de culture de l'assistant, seuil 0,80). Les questions de contrôle (C01 à C06, à valider par Saliou) n'ont servi à rien choisir.

| Variante | Passages | Exclus (illisibles) | Référence (sur 16) | Contrôle (sur 6) |
|---|---|---|---|---|
| v1 | 132 | 8 | 13 | 4 |
| a_nettoyage | 141 | 0 | 14 | 4 |
| b_passages_courts | 284 | 22 | 14 | 5 |
| c_titre_en_tete | 132 | 8 | 13 | 5 |
| v2 | 308 | 0 | 14 | 5 |

## Questions de référence : document attendu dans les 3 premiers (oui / non)

| Question | v1 | a_nettoyage | b_passages_courts | c_titre_en_tete | v2 |
|---|---|---|---|---|---|
| Q01 | oui | oui | oui | oui | oui |
| Q02 | oui | oui | oui | oui | oui |
| Q03 | oui | oui | oui | oui | oui |
| Q04 | oui | oui | oui | oui | oui |
| Q05 | oui | oui | oui | oui | oui |
| Q06 | oui | oui | oui | oui | oui |
| Q07 | oui | oui | oui | oui | oui |
| Q08 | **non** | oui | oui | **non** | oui |
| Q09 | oui | oui | oui | oui | oui |
| Q12 | oui | oui | oui | oui | oui |
| Q13 | **non** | **non** | oui | oui | oui |
| Q14 | oui | oui | oui | oui | oui |
| Q16 | oui | oui | oui | oui | oui |
| Q17 | **non** | **non** | **non** | **non** | **non** |
| Q18 | oui | oui | oui | oui | oui |
| Q20 | oui | oui | **non** | **non** | **non** |

## Questions de contrôle (à valider par Saliou) : document attendu dans les 3 premiers (oui / non)

| Question | v1 | a_nettoyage | b_passages_courts | c_titre_en_tete | v2 |
|---|---|---|---|---|---|
| C01 | **non** | **non** | **non** | **non** | **non** |
| C02 | oui | oui | oui | oui | oui |
| C03 | oui | oui | oui | oui | oui |
| C04 | **non** | **non** | oui | oui | oui |
| C05 | oui | oui | oui | oui | oui |
| C06 | oui | oui | oui | oui | oui |

## Pages citées du document attendu (v1 puis variante retenue : b_passages_courts)

| Question | v1 | b_passages_courts |
|---|---|---|
| Q01 | S08 p. 1-4 | S08 p. 4-4, S08 p. 1-3 |
| Q02 | S08 p. 4-5, S08 p. 1-4 | S08 p. 4-4, S08 p. 3-4 |
| Q03 | S03 p. 1-2, S03 p. 9-12, S03 p. 12-13 | S03 p. 3-3, S03 p. 1-2, S03 p. 2-2 |
| Q04 | S04 p. 8-9, S04 p. 2-3, S04 p. 7-8 | S04 p. 4-4, S04 p. 3-4, S04 p. 2-2 |
| Q05 | S07 p. 2-3, S07 p. 8-10, S07 p. 3-4 | S07 p. 2-3, S07 p. 2-3, S07 p. 9-10 |
| Q06 | S09 p. 3-4, S09 p. 6-8, S09 p. 1-3 | S09 p. 6-7, S09 p. 3-3, S09 p. 1-2 |
| Q07 | S11 p. 1-2, S11 p. 4-4 | S11 p. 1-1, S11 p. 4-4 |
| Q08 | — | S12 p. 22-22, S12 p. 21-22 |
| Q09 | S01 p. 4-5, S01 p. 1-2 | S01 p. 1-2, S01 p. 6-6, S01 p. 4-5 |
| Q12 | S09 p. 5-6 | S09 p. 5-6, S09 p. 4-5 |
| Q13 | — | S06 p. 3-4, S06 p. 9-12 |
| Q14 | S09 p. 8-8 | S09 p. 4-5 |
| Q16 | S08 p. 1-4, S08 p. 5-6 | S08 p. 4-4, S08 p. 3-4 |
| Q17 | — | — |
| Q18 | S10 p. 2-3, S10 p. 3-3, S10 p. 1-2 | S10 p. 2-3, S10 p. 2-2, S10 p. 1-1 |
| Q20 | S08 p. 1-4, S08 p. 5-6, S11 p. 2-3 | S08 p. 4-4, S08 p. 1-3, S08 p. 4-5 |

## Régressions (réussie en v1, manquée dans la variante)

- b_passages_courts : Q20
- c_titre_en_tete : Q20
- v2 : Q20
