# Comparaison des séries eval-v1 et eval-v2

> Généré par `scripts/comparer_series.py`. eval-v1 : recherche v1, agent d'avant la consigne 25. eval-v2 : recherche v2 (D-91) et agent corrigé. **Mesure sur le système v2 ; Q08, Q13, Q17 ont servi à régler la recherche : résultat optimiste.** Les textes des réponses ne sont pas strictement reproductibles (pas de température) : ce tableau ne dit pas si un texte est identique ou changé ; c'est à Saliou de juger.

- Changements de mode : 5 (Q01, Q08, Q12, Q13, Q16).
- Changements de documents cités (identifiants des documents, les pages seules ne comptent pas) : 6 (Q01, Q08, Q13, Q14, Q16, Q19).

| Question | Mode v1 | Mode v2 | Documents cités v1 | Documents cités v2 | Temps v1 | Temps v2 | Vérifications v1 | Vérifications v2 | Marques |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | gemini | refus-llm | S08 p. 1-4 | aucun | 4.1 s | 4.2 s | toutes oui | toutes oui | changement de mode; changement de documents cités |
| Q02 | gemini | gemini | S08 p. 4-5 | S08 p. 4 | 2.6 s | 3.3 s | toutes oui | toutes oui | — |
| Q03 | gemini | gemini | S03 p. 1-2 | S03 p. 2 | 4.5 s | 2.6 s | toutes oui | toutes oui | — |
| Q04 | gemini | gemini | S04 p. 2-3, S04 p. 7-8 | S04 p. 2 | 3.8 s | 6.3 s | toutes oui | toutes oui | — |
| Q05 | gemini | gemini | S07 p. 2-3 | S07 p. 2-3, S07 p. 2-3 | 48.9 s | 46.1 s | toutes oui | toutes oui | — |
| Q06 | gemini | gemini | S09 p. 6-8 | S09 p. 6-7 | 2.4 s | 3.3 s | toutes oui | toutes oui | — |
| Q07 | gemini | gemini | S11 p. 1-2 | S11 p. 1 | 3.4 s | 4.0 s | toutes oui | toutes oui | — |
| Q08 | refus-llm | gemini | aucun | S12 p. 21-22 | 4.0 s | 5.3 s | document_attendu_retrouve | toutes oui | changement de mode; changement de documents cités |
| Q09 | gemini | gemini | S01 p. 1-2 | S01 p. 6 | 51.6 s | 49.9 s | toutes oui | toutes oui | — |
| Q10 | refus-llm | refus-llm | aucun | aucun | 2.8 s | 2.6 s | toutes oui | toutes oui | — |
| Q11 | refus-llm | refus-llm | aucun | aucun | 4.9 s | 4.8 s | toutes oui | toutes oui | — |
| Q12 | refus-forme | erreur | aucun | aucun | 4.6 s | — | toutes oui | — | changement de mode |
| Q13 | refus-llm | gemini | aucun | S06 p. 3-4 | 48.7 s | 51.8 s | document_attendu_retrouve | toutes oui | changement de mode; changement de documents cités |
| Q14 | gemini | gemini | S08 p. 4-5 | S08 p. 4, S09 p. 4-5 | 7.9 s | 3.5 s | toutes oui | toutes oui | changement de documents cités |
| Q15 | llm | llm | aucun | aucun | 3.8 s | 2.4 s | toutes oui | toutes oui | — |
| Q16 | gemini | refus-llm | S08 p. 5-6 | aucun | 2.6 s | 10.9 s | toutes oui | toutes oui | changement de mode; changement de documents cités |
| Q17 | refus-llm | refus-llm | aucun | aucun | 42.1 s | 34.3 s | document_attendu_retrouve | document_attendu_retrouve | — |
| Q18 | gemini | gemini | S10 p. 2-3 | S10 p. 2 | 15.0 s | 13.3 s | toutes oui | toutes oui | — |
| Q19 | llm | llm | S05 p. 25-27, S05 p. 22-24, S12 p. 11-12 | aucun | 6.0 s | 1.6 s | toutes oui | toutes oui | changement de documents cités |
| Q20 | refus-llm | refus-llm | aucun | aucun | 5.1 s | 4.5 s | toutes oui | document_attendu_retrouve | — |
