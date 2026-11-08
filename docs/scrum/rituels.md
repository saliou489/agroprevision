# Rituels Scrum réels — **À CONFIRMER PAR SALIOU**

> Écrit le 29/10/2026 (consigne 14) d'après les faits du dépôt. Calendrier adapté aux dates réelles (D-63) : rendu le 09/11, gel du code le 06/11. La confirmation écrite de l'enseignant pour SCR-01 est en attente.

## Sprints (dates réelles proposées)

| Sprint | Dates | Fin de sprint |
|---|---|---|
| Sprint 1 | 26/10 → 30/10 | revue et rétrospective le 30/10 (`sprint1_revue_retrospective.md`) |
| Sprint 2 | 31/10 → 03/11 | revue et rétrospective le 03/11 |
| Sprint 3 | 04/11 → 06/11 (gel du code) | revue et rétrospective finales le 06/11 |

## Daily : fréquence réelle

Il n'existe **aucune note de *daily* séparée** dans le dépôt. Les traces quotidiennes réelles sont les **consignes et leurs rapports d'exécution** (`docs/consignes/`). Chaque rapport dit ce qui a été fait, les sorties réelles et les points bloquants, ce qui correspond au contenu d'un *daily* :

| Jour | Rapports |
|---|---|
| 25/10 | 01 à 05 |
| 26/10 | 06 |
| 27/10 | 07 à 10 |
| 28/10 | 11 à 13 |
| 29/10 | 14 |

**SCR-11 demande un commentaire Jira quotidien.** Proposition : chaque jour, Saliou colle dans Jira, sur la story en cours, 3 lignes tirées du dernier rapport : fait, prévu, blocages. *(à confirmer)*

## Définition de « prêt » (DoR, SCR-09)

Titre « En tant que… je veux… afin de… », critères d'acceptation repris de la matrice, estimation Fibonacci, référence aux exigences. Les titres importés ne sont pas à ce format (D-36) : **à reformuler dans Jira par Saliou**.

## Définition de « terminé » (DoD, SCR-10)

Une story est « Terminé » seulement si :
1. le code est **fusionné dans `main`** (PR ouverte et fusionnée par Saliou) ;
2. le contrôle est vert : pytest, ruff, mypy, manifeste identique ;
3. la documentation, et le README si besoin, sont à jour ;
4. le ticket est lié aux commits (préfixe `AGRO-<n> US<xx>`) ;
5. les critères d'acceptation sont prouvés dans la matrice ;
6. la story est acceptée en revue.

État au 29/10 : seule la PR #1 (AGRO-12) est fusionnée. Les branches AGRO-29 à AGRO-35 attendent leurs PR.

## Lecture du *burndown* dans Jira

- **Axe vertical** : points restants du sprint ; **axe horizontal** : jours du sprint. La ligne idéale va de l'engagement (25 points au sprint 1) à 0.
- La courbe ne descend que lorsqu'une story passe à « Terminé » dans Jira. Le travail livré dans Git mais non passé à « Terminé » **n'apparaît pas**.
- Les stories ajoutées en cours de sprint, comme celles prises en avance, font monter la courbe : c'est à commenter en revue, pas à masquer.
- En fin de sprint, Saliou exporte le graphique et le rapport de sprint (SCR-08).

*(à confirmer par Saliou après lecture de son tableau Jira)*

## Couverture des exigences SCR par ces documents

| Exigence | Ce que ces fichiers apportent | Ce qui dépend d'un geste de Saliou |
|---|---|---|
| SCR-01 (3 sprints d'une semaine, 16/11 → 04/12) | dates réelles proposées (D-63) | confirmation écrite de l'enseignant ; sprints créés dans Jira aux dates réelles |
| SCR-02 (backlog importé tel quel) | — | vérifier dans Jira : 141 tickets aux bons sprints |
| SCR-03 (projet Jira, enseignant invité) | — | invitation de l'enseignant en lecture |
| SCR-04, SCR-05 (sprints nommés, import CSV) | — | déjà faits par Saliou d'après le 27/10 ; à prouver par une capture |
| SCR-06 (flux À faire → En cours → En revue → Terminé) | règle écrite dans la DoD ci-dessus | configurer le flux dans Jira |
| SCR-07 (clé de ticket dans branches et commits, GitHub relié à Jira) | correspondance `docs/jira_correspondance.md` ; préfixe systématique depuis le 27/10 | relier GitHub à Jira ; les commits antérieurs au 27/10 restent sans clé (non rattrapable sans réécriture, interdite) |
| SCR-08 (*burndown* et rapport de sprint) | méthode de lecture ci-dessus | exports Jira à chaque fin de sprint |
| SCR-09 (DoR) | définition ci-dessus | reformuler les titres dans Jira |
| SCR-10 (DoD) | définition ci-dessus | ouvrir et fusionner les PR |
| SCR-11 (cérémonies) | revue et rétrospective du sprint 1 en brouillon ; proposition de *daily* | tenir les cérémonies, commentaires Jira quotidiens, rétrospective complétée |
| SCR-12 (commits réguliers) | commits presque quotidiens (13 jours sur 14), du 24/10 au 06/11 ; historique : 30, 8, 42 et 25 commits du 25 au 28/10 | — (déjà visible dans Git) |
| SCR-13 (usage de l'IA déclaré dans le README) | — | **rédiger la section « Usage de l'IA » du README** (Claude Code utilisé) |
| SCR-14 (bonus seulement après les P1 du sprint) | aucune story bonus (US40 et suivantes) commencée | — |
