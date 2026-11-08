# Calendrier réel — rendu le 10/11/2026 (le nom du fichier garde l'ancienne date du 09/11)

> **Mise à jour du 06/11/2026 (consigne 32, D-93)** : **gel du code samedi 07/11 au soir** ; rédaction dimanche 08/11 ; PowerPoint lundi matin 09/11 ; répétition lundi après-midi ; rendu **mardi 10/11/2026**. Cette mise à jour remplace toutes les dates de gel écrites plus bas.

> **Mise à jour du 04/11/2026 (consigne 24)** : rendu le **10/11/2026** (et non plus le 09/11) ; gel du code inchangé, le **06/11/2026**. Les tableaux ci-dessous gardent les dates d'origine pour la traçabilité ; la date de la présentation orale reste à confirmer par Saliou.

> Proposition du 25/10/2026, **à valider par Saliou**. Elle remplace les dates du CdC (sprints du 16/11 au 04/12) pour l'organisation du travail.
> Hypothèses : 3 à 4 h par jour, 5 à 6 h les 07 et 08/11 (révisé le 25/10) ; **gel du code le 06/11/2026** ; rapport les 07 et 08/11 ; PowerPoint le 08/11 ; rendu et présentation le **09/11/2026**.
> Périmètre : toutes les P1 d'abord ; les P2/P3 seulement si tout fonctionne. Le GRU (US15) ne doit bloquer aucune autre tâche.
> Décisions de Saliou du 25/10/2026 : LLM **local** avec Ollama (D-02, **remplacé le 27/10** : API Gemini en principal, voir la fin du document) ; **pas de Colab** (le GRU compact s'entraîne sur CPU) ; une seule session de code jusqu'au 30/10, puis une 2e session pour le flux B ; travail de Saliou : 3 à 4 h par jour, 5 à 6 h les 07 et 08/11.
> Tableau révisé le 25/10 (consigne 02), **proposition à valider par Saliou**.

| Date | Flux A (modèles, session 1) | Flux B (application et IA, session 2 à partir du 30/10) | Saliou (manuel) |
|---|---|---|---|
| dim. 25/10 | consigne 01 faite | — | créer PUBLICATION_AUTORISEE |
| lun. 26/10 | B0, B1, B2 | — | valider la consigne 02 ; importer le backlog dans Jira (20 min) |
| mar. 27/10 | B3, B4, B5 | — | — |
| mer. 28/10 | US13 référence naïve + Ridge, MLflow | — | — |
| jeu. 29/10 | US14 LightGBM quantiles, réglage via `ensembles_de_reglage` ; critère préenregistré pour `decade_max_d7` : « retirée des modèles si, sur les plis S, son importance SHAP moyenne est inférieure à 2 % du total ET que sa suppression ne dégrade pas le RMSE sur S de plus de 1 % ; sinon conservée. La décision n'utilise jamais 2025. » | — | — |
| ven. 30/10 | US16 tableau T, D, S, R, ST (sans GRU pour l'instant) ; MET-06 : erreur sur la production totale par coopérative (somme de `q50 × surface_ha` par coopérative sur les prédictions hors pli, comparée au total réel, en tonnes et en %), sans 2025 | US20 corpus RAG + 20 questions de référence ; banc Ollama (`scripts/bench_llm.py`, D-02) | — |
| sam. 31/10 | US17 calibration conforme | banc Ollama (mesures à froid et à chaud, fiche LLM) | — |
| dim. 01/11 | US18 SHAP ; US19 ablation, avec sensibilité avec / sans pratiques (D-43, question restante pour l'enseignant) | US23 index vectoriel | note de cadrage L1 (2 pages), relue avec Claude |
| lun. 02/11 | US15 GRU sur CPU ; mise à jour du tableau US16 | US24 RAG avec citations et refus | — |
| mar. 03/11 | US09 PostgreSQL ; US21 API FastAPI + JWT | US25 agent à 2 outils (appelle l'API) | — |
| mer. 04/11 | US22 tableau de bord Streamlit | US26 interface assistant ; US28 garde-fous | — |
| jeu. 05/11 | intégration, correction des défauts | US27 évaluation du LLM (20 questions) | — |
| ven. 06/11 | **gel du code** : `docker compose up`, couverture ≥ 50 %, matrice de conformité | idem | — |
| sam. 07/11 | rapport scientifique L4 | fiche LLM L6 | 5-6 h |
| dim. 08/11 | fin du rapport, PowerPoint L9, répétition | — | 5-6 h |
| lun. 09/11 | rendu et présentation | | |

Si une ligne du flux A glisse : le GRU minimal (MOD-04 et EF-11, P1) et l'ablation (INC-03, P1) ne sont PAS sacrifiables (D-46, 27/10) ; on sacrifie en premier les P2/P3 (carte US40, wolof US41, RAGAS US46, dérive US47), puis les bonus.

## Avancement réel et plan restant (proposition du 27/10/2026) — À VALIDER PAR SALIOU

Le tableau ci-dessus est conservé pour la traçabilité. L'avancement réel a pris de l'avance sur le flux A.

| Date | Flux A (modèles) | Flux B (application et IA) | Saliou (manuel) |
|---|---|---|---|
| dim. 25/10 – lun. 26/10 | consignes 01 à 05 (nettoyage, variables d7, jeux, protocoles) ; **US13 faite le 26/10** (références + Ridge, MLflow) | — | Jira importé (clés relevées le 27/10) |
| mar. 27/10 | **US14 faite** (LightGBM quantiles, D-45) ; consigne 08 : US15 GRU minimal (S et D), préenregistrement de la calibration (US17), MET-06 partiel (US16), matrice mise à jour ; consigne 09 : référence département × culture, **US16 tableau comparatif fait** (T exclu), MET-02, VAL-05 (Ridge et LightGBM) | — | — |
| mer. 28/10 | ~~US16 tableau comparatif~~ (fait le 27/10) ; US17 calibration conforme commencée | **US20 corpus RAG avancé dès que possible** (30 documents + 20 questions) | valider ce tableau |
| jeu. 29/10 | US17 calibration conforme (selon le préenregistrement) | US20 suite ; intégration de Gemini, mesure du temps de réponse (médiane, premier jeton, total) ; mesure mémoire et latence du petit modèle local (ENF-04) | — |
| ven. 30/10 | ~~US18 SHAP (3 facteurs) ; US19 ablation + sensibilité sans pratiques (D-43)~~ (faits le 27-28/10, consigne 11) | US23 index vectoriel | **revue et rétrospective du sprint 1 (15 min)** ; clôture du sprint 1, ouverture du sprint 2 dans Jira |
| sam. 31/10 | US09 PostgreSQL | US24 RAG avec citations et refus | — |
| dim. 01/11 | ~~US21 API FastAPI + JWT~~ (faite le 28/10, consigne 13) ; ~~essai à blanc de la chaîne~~ (fait le 28/10, consigne 12) | US25 agent à 2 outils | note de cadrage L1 |
| lun. 02/11 | **évaluation finale unique sur 2025 (T), une seule fois**, après US17, US18 et l'essai à blanc ; US22 tableau de bord Streamlit | US26 interface ; US28 garde-fous | — |
| mar. 03/11 – mer. 04/11 | intégration, `docker compose up` complet | US27 évaluation du LLM (20 questions) | — |
| jeu. 05/11 | marge, défauts, matrice de conformité | idem | — |
| ven. 06/11 | **gel du code** | **gel du code** | — |
| sam. 07/11 – mar. 10/11 | rapport L4, PowerPoint L9, répétition, rendu le 10/11 | fiche LLM L6 | 5-6 h par jour |

~~**Point ouvert (flux B, non tranché)** : choix du LLM.~~ **Tranché par Saliou le 27/10** (D-02, mise à jour du 27/10) : API Gemini en principal ; petit modèle local (≈ 3 B, quantifié) facultatif, désactivé par défaut, pour ENF-04 et le repli. Confirmation écrite de l'enseignant en attente. Quotas, prix et conditions de Gemini : à vérifier avant l'intégration.

**Priorité du flux B** : le corpus RAG (US20 : 30 documents publics + 20 questions de référence) démarre **dès que US16 et US17 sont faits** ; c'est la prochaine priorité. Tout le flux B (US23 à US28) en dépend.

### Rituels Scrum (SCR, P1, 10 % de la note) — proposition du 27/10, à valider par Saliou

> **29/10 (D-63)** : les dates de sprint du CdC (16/11 → 04/12) ne s'appliquent pas ; sprints réels : **sprint 1 du 26/10 au 30/10, sprint 2 du 31/10 au 03/11, sprint 3 du 04/11 au 06/11** (gel du code). Confirmation écrite de l'enseignant attendue (SCR-01). Brouillons : `docs/scrum/`.

Les dates de sprint ci-dessous sont une proposition ; les dates réelles des sprints dans Jira sont à vérifier par Saliou.

| Quand | Rituel | Durée | Trace attendue |
|---|---|---|---|
| chaque jour de travail | note de *daily* (fait hier, prévu aujourd'hui, blocages) ; mise à jour des tickets Jira, donc du *burndown* | 5 min | notes datées ; capture du *burndown* en fin de sprint |
| ven. 30/10 | **fin du sprint 1** : revue (démonstration US13 à US16) et rétrospective | 15 min | compte rendu (revue + rétro) ; sprint 1 clôturé dans Jira |
| ven. 30/10 | ouverture du sprint 2 (US17 à US25 selon le tableau ci-dessus) : objectif et engagement | 5 min | sprint 2 démarré dans Jira |
| mar. 03/11 | **fin du sprint 2** : revue et rétrospective ; ouverture du sprint 3 (intégration, US26 à US28, gel) | 15 min | compte rendu ; sprint 2 clôturé |
| ven. 06/11 | **fin du sprint 3** (gel du code) : revue et rétrospective finales | 15 min | compte rendu ; *burndown* final |

**Rappel à chaque fin de sprint** : revue, rétrospective, clôture dans Jira et capture du *burndown*, avant de commencer le sprint suivant.

### Suivi du seuil P1 (CdC §13.3 : au moins 70 % des P1 couvertes)

Recalculé depuis `docs/matrice_conformite.csv` (144 exigences P1) ; seuil 70 % ≈ **101** P1.

| Date | Conformes / 144 | Partiellement conformes | Source |
|---|---|---|---|
| 27/10 (avant la consigne 09) | 21 / 144 (14,6 %) | 20 | matrice, commit `aab56dd` |
| 27/10 (après la consigne 09) | 22 / 144 (15,3 %) | 20 | matrice régénérée (MET-02 conforme) ; il manque 79 P1 conformes pour le seuil |
| 27/10 (après la consigne 10) | 22 / 144 (15,3 %) | 21 | INC-01 passe en partiel (CQR faite, 2025 non mesurée) ; aucune nouvelle P1 conforme ; il en manque 79 |
| 28/10 (après la consigne 11) | 24 / 144 (16,7 %) | 22 | INC-02 (SHAP sur le modèle d'arbres) et INC-03 (ablation) conformes ; EF-14 partiel (pas encore servi par l'API) ; il en manque 77 |
| 28/10 (après la consigne 12) | 25 / 144 (17,4 %) | 24 | REP-01 conforme (deux entraînements identiques) ; ENF-09, ENF-10 partiels ; chaîne de prévision et essai à blanc (2022-2023 → 2024) faits ; il en manque 76 |
| 28/10 (après la consigne 13) | 29 / 144 (20,1 %) | 33 | EF-20, ENF-06, TST-05 et STK-10 conformes (API FastAPI + JWT, tests rôle × point d'accès) ; ROL-01 à 05, ENF-01, TST-07, COR-01 et COR-02 partiels ; corpus de 7 documents sur 12 prévus ; il en manque 72 ; plan dans `docs/plan_p1_restant.md` (seuil non atteignable avant le 06/11 par le seul code) |
| 29/10 (après la consigne 14) | 36 / 144 (25,0 %) | 34 | lot A vérifié (ENF-12, TST-02, TST-04, STK-01, STK-12, STK-13 conformes) ; RAG-02 conforme (index e5 + Chroma, 81 passages) ; RAG-01, STK-07, SCR-12 partiels ; producteur sur ses parcelles (D-59) ; il en manque 65 |
| 30/10 (après la consigne 15) | 38 / 144 (26,4 %) | 44 | TST-04 repasse en partiel (D-64) ; RAG-03, AGT-02 et TST-07 conformes ; chaîne RAG et agent écrits et testés SANS appel réel (AGT-01, LLM-00, GF-02, GF-03, ENF-08 partiels) ; corpus de 11 documents ; il en manque 63 ; restent bloqués par l'appel réel : EF-30 à EF-33, EVA-01 à 05, LLM-01/02, ENF-02 |
| 31/10 (après la consigne 16) | 38 / 144 (26,4 %) | 44 | rattrapage sans changement de statut : D-66 à D-71 validées ; gabarit systématique pour les chiffres (D-70) ; numéros et e-mails refusés avant l'envoi (D-71) ; format Gemini aligné sur la documentation ; il en manque 63 ; l'assistant attend toujours la clé, l'ordre du premier appel, la confirmation D-02 et les 20 questions |
| 31/10 (après la consigne 17) | 38 / 144 (26,4 %) | 44 | essai de fumée Gemini réel autorisé : 1 appel, aucune réponse de Google en 30 s (ReadTimeout), arrêt sans relance ; rien de prouvé côté Google ; il en manque 63 ; prochain pas : décision de Saliou sur le délai du transport et un nouvel essai |
| 01/11 (après la consigne 18) | 38 / 144 (26,4 %) | 44 | diagnostic réel (2 appels sur 12) : appel minimal réussi en 5,6 s (clé, réseau et format acceptés) ; question F1 complète sans réponse en 90 s ; cause non établie ; **lot G (23 P1) toujours bloqué**, sa fin prévue au 02/11 n'est plus tenable sans une vraie question qui aboutisse ; délai et niveau de réflexion configurables ; il en manque 63 |
| 01/11 (après la consigne 19) | 38 / 144 (26,4 %) | 44 | température retirée de la requête Gemini (D-74, proposée), réflexion low par défaut ; césures invisibles retirées du corpus (11 passages modifiés) ; série 2 du diagnostic (1 appel sur 12) : Google répond **503 « high demand » en 3,9 s**, arrêt sans relance ; essai de fumée non lancé ; **aucune réponse réelle d'un LLM à une question du corpus à ce jour** ; **lot G (23 P1) toujours bloqué** ; il en manque 63 ; prochain pas : décision de Saliou sur une série 3 (nouvelle tentative à une autre heure, ou requête depuis l'hôte) |
| 02/11 (après la consigne 20, J-4 du gel) | 38 / 144 (26,4 %) | 44 | D-72 à D-75 validées et appliquées : articles « un/une » (D-72), refus des suites de 9 chiffres (D-73), plus de température (D-74), **relance unique de 8 s puis mode de secours affiché sans LLM** (D-75, chaîne et agent) ; pages des passages annoncées en entier au LLM ; série 3 (8 appels sur 12) : **gemini-3.8-flash toujours sans réponse en 90 s** ; **gemini-3.6-flash répond en 0,9 à 1,4 s** : première réponse réelle d'un LLM (F1, F2, F3 réussis), puis 429 (quota gratuit de 5 requêtes par minute) ; **lot G (23 P1) encore non conforme** : il faut un modèle choisi par Saliou, un quota suffisant et les 20 questions de référence ; il en manque 63 |
| 02/11 (après la consigne 21, J-4 du gel) | 38 / 144 (26,4 %) | 45 | modèle `gemini-3.6-flash` (D-76), quota (D-77 : limiteur de 4 appels par minute, 25 s de lecture), coupure réseau = mode de secours (D-78), poursuite sans confirmation écrite (D-79) ; 20 questions de référence importées et vérifiées sur les PDF (20 sur 20 conformes) ; script d'évaluation écrit et testé, **pas encore lancé** ; S12 : 8 passages illisibles exclus (140 → 132) ; série 4 (2 appels) : F4 réussie, F5 refusée par le seuil ; COR-03 passe en partiel ; **lot G (23 P1) toujours non conforme** : il manque l'évaluation des 20 questions, le jugement de Saliou et le réglage unique du seuil ; il en manque 63 |
| 02/11 (après la consigne 22, J-4 du gel) | 38 / 144 (26,4 %) | 45 | D-80 (évaluation figée « v1 »), D-81 (S12, 10 %), D-82 (D-70 conservée) ; série `eval-v1` réelle : 18 questions répondues sur 20, **arrêt sur quota PAR JOUR du palier gratuit (20 requêtes par jour pour gemini-3.6-flash)** à Q19, Q20 non posée ; 11 réponses, 6 refus ; document attendu dans le top 3 : 12 sur 15 ; temps sans limiteur : médiane 3,8 s ; seuil calculé : 0,83, **non appliqué** (série non finie) ; fiche de relecture prête ; **lot G (23 P1) : mesure réalisée, relecture et fin de série en attente** ; il en manque 63 |
| 04/11 (après la consigne 23, J-2 du gel) | 38 / 144 (26,4 %) | 45 | D-83 (seuil gardé à 0,80), D-84 (cache), D-85 (relais), D-86 (quota par jour) codés et testés ; plan de démonstration sous quota ; **reprise de eval-v1 et essai du relais non faits** (réseau sortant des conteneurs coupé après un redémarrage de Docker Desktop, aucun appel) ; relecture de Saliou en cours ; **lot G (23 P1) : 18 questions sur 20 mesurées, relecture en attente** ; il en manque 63 |
| 04/11 soir (après la consigne 24, J-2 du gel) | 41 / 144 (28,5 %) | 48 | Interface Streamlit : pages Assistant (états d'honnêteté), Parcelles, Courbe NDVI, Performance ; points d'accès D-88 ; service `interface` dans docker compose (essai réel réussi) ; EF-21, EF-22, ENF-14 conformes ; EF-23, EF-34, ENF-13 partiels ; eval-v1 complète (consigne 23), relecture Q19-Q20 de Saliou en cours ; il en manque 60 |
| 05/11 nuit (après la consigne 25, J-1 du gel) | 42 / 144 (29,2 %) | 48 | Relecture de eval-v1 intégrée (13 exactes, 2 partielles, 5 non) ; recherche v2 hors ligne (D-91, 15 sur 16, mesure optimiste) ; agent corrigé (format d'identifiant, droits, sources citées) et contrôlé sur Q15 et Q19 (2 appels) ; expiration du cache (D-92) ; EF-33 conforme ; propositions de verdict EVA/EF-30 à 32 à trancher par Saliou ; il en manque 59 |
| 05/11 midi (après la consigne 26, J-1 du gel) | 42 / 144 (29,2 %) | 48 | Série eval-v2 (20 appels, Q12 en erreur 503) et comparaison avec eval-v1 ; fiche de relecture eval-v2 à remplir par Saliou ; mesure de la v2 corrigée (14 sur 16, Q20 perdue) ; fiche des paquets T refaite : tout conforme, identique au 29/10 ; `pret_pour_T.md` ; liste de contrôle avant la démonstration (`.env` incomplet) ; matrice inchangée ; il en manque 59 |
| 05/11 après-midi (après la consigne 27, J-1 du gel) | 42 / 144 (29,2 %) | 48 | Option A de Saliou : retour à la recherche v1 (index reconstruit identique, empreinte 249a3389…22e, 132 passages) ; D-91 rejetée, D-92 validée ; relecture eval-v2 commitée ; matrice inchangée sur la base de eval-v1 ; il en manque 59 |
| 06/11 (après la consigne 32, J-1 du gel) | 59 / 144 (41,0 %) | 32 | T évaluée une seule fois (consigne 30) ; contrôles réels (consigne 31) ; décisions de Saliou appliquées (D-93 : 7 conformes de plus, EVA-03 déjà conforme) ; petites actions (9 conformes de plus) ; les 7 exigences qui attendaient T restent des propositions (`docs/resultats/matrice_T_propositions.md`) ; audit des 48 lignes « à réaliser » (`docs/resultats/audit_a_realiser_P1.md`) |

**Plan chiffré des jours restants (proposition au 02/11, à valider par Saliou)** :

| Jour | Tâche | Durée estimée | Condition |
|---|---|---|---|
| 03/11 matin | Évaluation réelle des 20 questions (`scripts/evaluer_questions_reference.py`, environ 25 à 30 appels, 8 à 10 minutes avec le limiteur) | 0,5 h avec la relecture des sorties | ordre écrit de Saliou ; `.env` passé à `gemini-3.6-flash` |
| 03/11 | Jugement de l'exactitude et du ton par Saliou (colonnes vides du CSV) | 1 à 2 h | — |
| 03/11 soir | Réglage UNIQUE du seuil (`docs/rag/procedure_reglage_seuil.md`), puis matrice EVA | 0,5 h | après le jugement |
| 04/11 | Tableau de bord (US22) et interface de l'assistant avec le bandeau de secours visible (US26) | 1 jour | — |
| 05/11 | Évaluation T unique (2025), une seule fois | 0,5 jour | ordre écrit de Saliou ; paquets *-8334c7d vérifiés |
| 06/11 | Gel : contrôle complet, README, installation sur machine vierge (ENV-01) | 1 jour | — |

**Plan chiffré mis à jour après la consigne 22 (proposition au 02/11, à valider par Saliou)** :

| Jour | Tâche | Durée estimée | Condition |
|---|---|---|---|
| 03/11 après 08:00Z | Reprise de `eval-v1` (`--reprendre`) : Q19 et Q20, environ 4 appels | 5 min | ordre de Saliou ; quota du jour renouvelé |
| 03/11 | Application du seuil de 0,83, puis tests | 0,5 h | après la fin de `eval-v1` et l'accord de Saliou |
| 03/11 | Relecture de la fiche par Saliou (20 réponses) | 1 h à 1 h 30 | — |
| 03/11 soir | Matrice EVA selon la relecture ; fiche LLM (LLM-02) | 1 h | après la relecture |
| 04/11 | Tableau de bord (US22) et interface de l'assistant avec le bandeau de secours (US26) | 1 jour | — |
| 05/11 | Évaluation T unique (2025) | 0,5 jour | ordre écrit de Saliou |
| 05/11 soir et 06/11 | Rapport, README, contrôle complet, installation sur machine vierge (ENV-01), gel | 1 jour | — |

**Plan chiffré au 04/11 (J-2 du gel), à valider par Saliou** :

| Jour | Tâche | Durée estimée | Condition |
|---|---|---|---|
| 04/11 soir | Redémarrage de Docker Desktop (réseau des conteneurs), puis reprise de `eval-v1` (Q19, Q20 : 5 appels au plus) et essai du relais (3 appels au plus) | 0,5 h | accord de Saliou (redémarrage : arrête aussi les conteneurs de `project_hospital`) |
| 04/11 soir | Fin de la relecture de la fiche par Saliou ; matrice EVA et fiche LLM (LLM-02) | 1 à 2 h | — |
| 05/11 matin | Version « v2 » de la recherche (Q08, Q13, Q17), présentée comme optimiste (D-80) | 0,5 jour au plus | ordre de Saliou |
| 05/11 après-midi | Tableau de bord (US22) et interface de l'assistant (US26 : bandeau de secours, « réponse mémorisée », mention du relais) | 0,5 jour | — |
| 05/11 soir | Évaluation T unique (2025) | 2 h | ordre écrit de Saliou |
| 06/11 | Rapport, README, contrôle complet, gel | 1 jour | — |
| 07/11 et 08/11 | Présentation PowerPoint et répétition de la démonstration (préchargement du cache la veille, D-84) | 1 à 2 jours | après le gel : aucun code modifié |

Budget Gemini : 20 requêtes par jour et par modèle au palier gratuit (lu dans l'erreur 429 du 02/11). La démonstration du jour du rendu (10/11) et toute nouvelle série doivent tenir dans ce quota, ou passer au palier payant.

**Reste au 04/11 soir (J-2 du gel), à valider par Saliou** :

| Jour | Tâche | Condition |
|---|---|---|
| 05/11 matin | Version « v2 » de la recherche (Q08, Q13, Q17), présentée comme optimiste (D-80) ; consigne 25 | ordre de Saliou |
| 05/11 | Captures L8 (une par écran et par état, 6 à 8 appels Gemini) ; statuts Jira AGRO-36 et AGRO-39 | Saliou |
| 05/11 soir | Évaluation T unique (2025) | ordre écrit de Saliou |
| 06/11 | Rapport, README, contrôle complet, **gel** | — |
| 07/11 – 09/11 | Rapport L4, PowerPoint L9, répétition de la démonstration (test TCP la veille, préchargement du cache) | après le gel : aucun code modifié |
| 10/11 | **Rendu** | — |

**Plan chiffré au 05/11 (J-1 du gel), à valider par Saliou** :

| Jour | Tâche | Durée estimée | Condition |
|---|---|---|---|
| 05/11 matin | Saliou : trancher les propositions de `docs/resultats/matrice_propositions_eval.md` (EVA-01, EVA-03, EF-31), valider les 6 questions de contrôle et D-88 à D-92 ; relire Q15 et Q19 de `eval-v1b-correction` | 1 h | — |
| 05/11 | Captures L8 (6 à 8 appels Gemini) ; statuts Jira | 1 à 2 h | Saliou |
| 05/11 après-midi | Relancer `scripts/verifier_paquets_T.py` (fiche du 29/10 à rafraîchir), puis **évaluation T unique** (2025) | 2 h | **ordre écrit de Saliou** |
| 06/11 | Rapport, README, contrôle complet, **gel du code** | 1 jour | — |
| 07/11 – 09/11 | Rapport L4, fiche LLM (LLM-02), PowerPoint L9, répétition de la démonstration (test TCP la veille, préchargement du cache) | 3 jours | après le gel : aucun code modifié |
| 10/11 | **Rendu** | — | — |

Statuts Jira à changer par Saliou : AGRO-33 (US23, recherche v2) → « En revue » ; AGRO-37 (US24, cache) et AGRO-38 (US25, évaluation) → « En revue » ; AGRO-36 et AGRO-39 → « En revue » (consigne 24).

**Plan chiffré au 05/11 midi (J-1 du gel, 06/11), à valider par Saliou** :

| Jour | Tâche | Durée estimée | Condition |
|---|---|---|---|
| 05/11 après-midi | Saliou : relire eval-v2 (11 questions prioritaires), reconfirmer D-91 après la correction, compléter `.env` et créer les comptes de démonstration | 1 à 2 h | — |
| 05/11 soir | Évaluation T unique, sur la commande de `docs/resultats/pret_pour_T.md` (fiche à refaire si un commit a eu lieu entre-temps) | 1 h | **ordre écrit de Saliou (consigne 27)** |
| 06/11 | Matrice selon les relectures, rapport, README, contrôle complet, **gel du code** | 1 jour | — |
| 07/11 | Captures L8 (6 à 8 appels, quota du jour neuf), fiche LLM (LLM-02) | 0,5 jour | — |
| 08/11 – 09/11 | Rapport L4, PowerPoint L9, répétition de la démonstration (test TCP, préchargement du cache la veille) | 2 jours | aucun code modifié |
| 10/11 | **Rendu** | — | — |

Quota : le 05/11, la série eval-v2 a consommé 20 appels (le quota gratuit lu est de 20 par jour) : ni captures ni répétition avec appels réels ce jour-là.

**Plan chiffré au 05/11 après-midi (J-1 du gel), à valider par Saliou** :

| Jour | Tâche | Durée estimée | Condition |
|---|---|---|---|
| 05/11 soir | Trancher EVA-01 (fidélité = exactitude ?) et EVA-03 (Q10, Q11, Q12, Q15, Q19 = les 5 hors corpus ?) ; compléter `.env` et les comptes de démonstration | 1 h | Saliou |
| 05/11 soir ou 06/11 matin | Évaluation T unique (`docs/resultats/pret_pour_T.md`, fiche des paquets à refaire après les commits du jour) | 1 h | **ordre écrit de Saliou** |
| 06/11 | Matrice selon ces décisions, rapport, README, contrôle complet, **gel du code** | 1 jour | — |
| 07/11 | Captures L8 sur le système v1 (6 à 8 appels, cache vidé avant), fiche LLM (LLM-02) | 0,5 jour | — |
| 08/11 – 09/11 | Rapport L4, PowerPoint L9, répétition (test TCP, cache vidé puis préchargé la veille) | 2 jours | aucun code modifié |
| 10/11 | **Rendu** | — | — |

