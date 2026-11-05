# Plan de la recherche « v2 » (consigne 25, écrit AVANT toute mesure, le 05/11/2026)

Observé sur l'index v1 (132 passages, `artefacts/diag_v2.py`, recherche réelle e5-small, filtre de culture de la question) ; rien n'est changé dans les 20 questions, le seuil (0,80, D-83) ni le modèle d'embedding.

| Question | Passage qui contient la réponse | Rang en v1 | Cause probable observée | Changements à essayer (2 au plus) |
|---|---|---|---|---|
| Q08 (S12, cycle 90-100 jours, Centre-Sud) | `S12-021`, p. 21-22 | 9e (score 0,836 ; 1er : 0,852) | passage de 500 mots qui mêle deux articles (projet AVENIR puis Desira-ABEE) et des mots illisibles de la police mal encodée (`GHHKECEKVÅ`…) | (a) retirer les mots illisibles avant le découpage ; (b) passages plus courts |
| Q13 (S06, semis 25 juin-10 juillet, 650-750 mm) | `S06-001`, p. 1-4 | 4e (0,858 ; trois passages de S03 devant) | passage de 4 pages dont la moitié est l'en-tête bilingue de la revue de 1967 ; la réponse est à la fin | (b) passages plus courts ; (c) titre du document en tête du texte encodé |
| Q17 (S05, EARLY THAI, 85-90 jours, 4 et 6 t/ha) | `S05-004`, p. 5-8 | absent des 12 premiers | tableau aplati : la ligne EARLY THAI est noyée parmi 15 variétés ; « cycle » et « rendement » n'apparaissent que dans l'en-tête du tableau, ailleurs dans le passage | (b) passages plus courts ; (c) titre du document (« catalogue des variétés ») en tête du texte encodé |

Changements, définis une fois pour toutes : **(a) nettoyage** : mots illisibles (`mot_illisible`, consigne 21) et caractères de contrôle retirés du texte de chaque page avant le découpage ; **(b) passages courts** : 150 à 250 mots (au lieu de 300 à 500), recouvrement inchangé (50 mots) ; **(c) titre en tête** : le titre du registre est placé devant le texte du passage pour le seul calcul du vecteur (le texte stocké et cité ne change pas).
Mesure : chaque changement seul, puis les trois ensemble, sur les 16 questions de corpus (document attendu dans les 3 premiers passages, métrique de `eval-v1`) et sur 6 questions de contrôle nouvelles (`docs/rag/questions_controle_v2.csv`), qui ne servent PAS à choisir.
