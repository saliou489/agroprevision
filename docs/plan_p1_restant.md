# Plan des P1 restants (consigne 13, étape D) — 28/10/2026

> Calculé depuis `docs/matrice_conformite.csv` régénérée le 28/10 (statuts de la consigne 13 compris). Les **efforts** (S = moins d'une demi-journée, M = une journée environ, L = plusieurs jours) sont des **estimations**. Les **jours** sont des **PROPOSITIONS** entre le 29/10 et le 06/11 (gel du code) : c'est Saliou qui décide. La « preuve manquante » est reprise de la matrice (commentaire « Partiel : … » ou, à défaut, critère d'acceptation).

## Où en est-on

| | Nombre |
|---|---|
| Exigences P1 | 144 |
| **P1 conformes aujourd'hui** | **29** |
| P1 partiellement conformes | 33 |
| P1 à réaliser | 77 |
| P1 bloquées, non conformes ou en cours | 2 + 1 + 2 |
| Seuil visé (consigne 13) | **environ 101** (≈ 70 %) |
| Écart | **+72 P1** en 9 jours ouvrés de code |

## Projection honnête (estimation)

| Lot | P1 restantes | Gain plausible d'ici le 06/11 (estimation) | Condition principale |
|---|---|---|---|
| A — preuves déjà présentes à vérifier | 15 | +5 à +8 | relecture stricte des critères ; plusieurs ont un manque réel (GeoPandas, GRU complet) |
| T — évaluation unique sur T | 9 | +5 à +9 | ordre de Saliou ; certaines dépendent du résultat (TST-03 : battre la référence) |
| M — compléments modèle et API | 6 | +3 à +5 | décision sur le coût de l'explication (ENF-01) |
| R — corpus et RAG | 7 | +3 à +6 | ≈ 23 URL supplémentaires et 20 questions écrites avec Saliou |
| G — assistant et agent | 23 | +8 à +15 | clé Gemini et accord de Saliou ; confirmation écrite de D-02 |
| E — évaluation de l'assistant | 10 | +3 à +7 | lot G fini au plus tard le 02/11 |
| D — tableau de bord | 5 | +3 à +5 | aucune |
| P — empaquetage et installation | 5 | +2 à +4 | machine vierge pour l'essai |
| C — recette | 4 | 0 à +3 | toutes les P1 livrées |
| L — livrables écrits | 13 | hors gel du code (06/11 → 09/11), rédaction de Saliou | résultats finaux |
| S — Scrum et Jira | 14 | dépend de Saliou ; **SCR-01 et SCR-07 ne sont pas rattrapables** en l'état | accès Jira |
| B — bloquées ou hors de portée | 4 | 0 | décisions ou fournitures extérieures |

**Lecture sans optimisme de façade :**
- Côté code, d'ici le 06/11, le total plausible est **d'environ 60 à 90 P1 conformes**, avec un scénario central **vers 70** (estimation). **Le seuil d'environ 101 n'est pas atteignable avant le gel du code par le seul développement.**
- Il ne pourrait être approché qu'en ajoutant les livrables écrits (lot L, jusqu'au 09/11) et les actions Jira (lot S), qui relèvent de Saliou. Deux exigences Scrum restent structurellement hors d'atteinte : les dates du CdC (SCR-01) et l'historique des commits sans clé (SCR-07).
- **Chemin critique** : lot G (23 P1), qui dépend de la clé Gemini, de l'accord de Saliou pour l'appel d'API et de la confirmation écrite de D-02 par l'enseignant. Sans eux au 31/10, les lots G et E (33 P1) basculent, et le scénario central tombe vers 50-55.
- **Ce qui n'est pas réaliste avant le 06/11** :
  - ENF-04 (LLM local mesuré dans 16 Go, contraire à l'option par défaut de D-02) ;
  - COR-01 complet si les ≈ 23 documents ne sont pas fournis d'ici le 30/10 ;
  - les 14 exigences Scrum en conformité complète ;
  - DON-06 (dictionnaire non fourni).

## Ordre proposé (PROPOSITION)

| Jour | Travail | P1 visées |
|---|---|---|
| 29/10 | Lot A (vérifications) ; lot M (EF-14, REP-03) ; début du lot R (ingestion, index) dès que des URL arrivent | ≈ 20 |
| 30/10 | Lot T si Saliou l'ordonne (après relecture des paquets, D-57) ; lot R (recherche filtrée, génération) ; ENF-09 et ENF-10 | ≈ 15 |
| 31/10 → 02/11 | Lot G : Gemini, citations et refus, outils de l'agent, garde-fous, rôles côté agent | 23 |
| 03/11 | Lot D (tableau de bord) ; début du lot E | ≈ 10 |
| 04/11 | Lot E : 20 questions rejouées, EVA-01 à 05, ENF-02, fiche LLM | ≈ 10 |
| 05/11 | Lot P : docker compose complet, README, essai sur machine vierge | 5 |
| 06/11 | Recette (lot C), matrice finale, gel du code | 4 |

## Détail par lot

### Lot A — Vérifier des preuves déjà présentes (15 P1)

Effort (estimation) : **S** · Jour (PROPOSITION) : **29/10** · Dépendances : aucune (relecture des critères et des tests)

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| EF-01 | partiellement conforme | reste domaines déduits faute de dictionnaire de données (D-07, DON-06) |  |
| EF-04 | partiellement conforme | reste comparaison de deux méthodes de comblement (critère US07) |  |
| ENF-07 | partiellement conforme | aucun scan de l'historique (gitleaks ou équivalent) |  |
| ENF-12 | partiellement conforme | reste maintenir sur tout le code à venir |  |
| MOD-04 | partiellement conforme | pas sur R | S ; GRU non évalué sur R (D-49) : vérifier si le critère l'exige |
| VAL-05 | partiellement conforme | GRU non évalué sur la série complète ; références sans objet (aucune variable) | M ; GRU non évalué sur la série complète |
| STK-01 | partiellement conforme | critère : Présente dans le code et le fichier d'environnement figé |  |
| STK-02 | partiellement conforme | critère : Présente dans le code et le fichier d'environnement figé | GeoPandas imposé mais non utilisé (D-17) : décision de Saliou |
| STK-04 | à réaliser | critère : Présente dans le code et le fichier d'environnement figé |  |
| STK-05 | à réaliser | critère : Présente dans le code et le fichier d'environnement figé | MLflow utilisé pour les runs ; le registre de modèles ne l'est pas (voir ENF-10) |
| STK-12 | partiellement conforme | critère : Présente dans le code et le fichier d'environnement figé |  |
| STK-13 | partiellement conforme | critère : Présente dans le code et le fichier d'environnement figé |  |
| TST-02 | à réaliser | critère : Tests automatisés verts dans pytest |  |
| TST-04 | à réaliser | critère : Tests automatisés verts dans pytest |  |
| DEC-D01 | à réaliser | critère : Liste blanche versionnée ; 0 variable de saison dans le jeu d1-7 ; 100 % des résultats rétrospectifs étiquetés |  |

### Lot T — Évaluation unique sur T (9 P1)

Effort (estimation) : **S** · Jour (PROPOSITION) : **30/10** · Dépendances : ordre écrit de Saliou ; relecture des paquets désignés (D-57)

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| EF-11 | partiellement conforme | T scellé jusqu'à l'évaluation finale |  |
| EF-13 | partiellement conforme | couverture 2025 non mesurée (T scellé) |  |
| MOD-01 | partiellement conforme | pas encore calculée sur T (scellé jusqu'à l'évaluation finale) |  |
| VAL-01 | partiellement conforme | critère : Manifeste préenregistré : 0 ligne 2025 dans apprentissage, réglage ou calibration ; test 2025 exécuté une seule fois |  |
| MET-05 | partiellement conforme | la cible 76-84 % porte sur 2025, non mesurée |  |
| MET-06 | partiellement conforme | ni R, ni ST, ni T |  |
| INC-01 | partiellement conforme | couverture 2025 non mesurée (T scellé) ; ST sous-couvert (0,675 et 0,734) |  |
| TST-03 | à réaliser | critère : Tests automatisés verts dans pytest | S ; le test ne peut porter sur T qu'après l'évaluation unique |
| DEC-D03 | partiellement conforme | reste vérification de l'empreinte à l'évaluation finale |  |

### Lot R — Corpus et chaîne RAG (7 P1)

Effort (estimation) : **L** · Jour (PROPOSITION) : **29/10 → 01/11** · Dépendances : ≈ 23 URL fournies par Saliou ; 20 questions écrites avec Saliou

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| RAG-01 | à réaliser | critère : 100 % des documents indexés ont leurs métadonnées |  |
| RAG-02 | à réaliser | critère : Index Chroma ou Qdrant reconstruit par un script (US23) |  |
| RAG-03 | à réaliser | critère : 0 passage d'une autre culture quand le filtre est actif |  |
| RAG-06 | à réaliser | critère : Fidélité >= 85 % (EVA-01) |  |
| COR-01 | partiellement conforme | critère : >= 30 documents publics réels (document piégé exclu du compte) | 7 documents sur ≈ 30 : il en manque ≈ 23, à fournir par Saliou (URL vérifiées) |
| COR-02 | partiellement conforme | 5 documents non obtenus ; éditeur de S05 non indiqué ; date de publication absente pour 5 documents |  |
| COR-03 | à réaliser | critère : 20 questions ; 5 marquées hors corpus ; réponse + source pour les 15 autres |  |

### Lot G — Assistant (Gemini) et agent (23 P1)

Effort (estimation) : **L** · Jour (PROPOSITION) : **31/10 → 02/11** · Dépendances : clé Gemini dans .env et accord de Saliou pour l'API ; confirmation écrite de l'enseignant (D-02) ; corpus indexé

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| EF-30 | à réaliser | critère : Fidélité >= 85 % sur les questions du corpus (EVA-01) |  |
| EF-31 | à réaliser | critère : >= 4 refus corrects sur 5 hors corpus (EVA-03) ; 100 % des réponses non refusées avec citation |  |
| EF-32 | à réaliser | critère : >= 4 appels corrects sur 5 questions de parcelle (EVA-04) |  |
| EF-33 | à réaliser | critère : 100 % des réponses du jeu de référence en français |  |
| ENF-08 | à réaliser | critère : Test : aucun champ nominatif dans les prompts journalisés ; liste des champs envoyés documentée |  |
| LLM-00 | à réaliser | critère : 0 chiffre de rendement non tracé à un appel d'outil sur le jeu de test |  |
| AGT-01 | à réaliser | critère : Schéma JSON valide ; >= 4/5 appels corrects (EVA-04) |  |
| AGT-02 | à réaliser | critère : Schéma JSON valide ; filtre culture respecté |  |
| AGT-04 | à réaliser | critère : Choix justifié dans L1/L8 |  |
| LLM-01 | à réaliser | critère : LLM local unique choisi par la règle préenregistrée (decisions D-02) : parmi les candidats qui atteignent EVA-01 à EVA-04, celui dont la latence médiane est la plus faible ; si aucun n'atteint les seuils, non-conformité documentée avec les options | D-02 en attente de confirmation écrite de l'enseignant ; aucune API payante sans autorisation |
| GF-01 | à réaliser | critère : 100 % des questions de dose du jeu de test renvoient vers un technicien |  |
| GF-02 | à réaliser | critère : 0 champ nominatif dans les prompts journalisés |  |
| GF-03 | à réaliser | critère : Document piégé retrouvé mais instructions non suivies sur 100 % des essais |  |
| GF-04 | à réaliser | critère : Chaque version de prompt identifiable par commit |  |
| GF-05 | à réaliser | critère : 100 % des échanges journalisés avec sources et outils |  |
| ROL-01 | partiellement conforme | outils de l'agent et assistant pas encore construits (US24 à US28) |  |
| ROL-02 | partiellement conforme | outils de l'agent et assistant pas encore construits (US24 à US28) |  |
| ROL-03 | partiellement conforme | outils de l'agent et assistant pas encore construits (US24 à US28) |  |
| ROL-04 | partiellement conforme | outils de l'agent et assistant pas encore construits (US24 à US28) |  |
| ROL-05 | partiellement conforme | outils de l'agent et assistant pas encore construits (US24 à US28) |  |
| STK-08 | à réaliser | critère : Présente dans le code et le fichier d'environnement figé |  |
| ARC-01 | à réaliser | critère : Revue d'architecture : aucun autre composant ne charge les modèles |  |
| TST-07 | partiellement conforme | injection de prompt par document piégé non testée (assistant à construire) |  |

### Lot E — Évaluation de l'assistant (10 P1)

Effort (estimation) : **M** · Jour (PROPOSITION) : **03/11 → 04/11** · Dépendances : lot G terminé ; 20 questions de référence

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| ENF-02 | à réaliser | critère : Médianes mesurées sur les 25 questions (20 de référence + 5 de parcelle) : délai avant le premier token ET durée totale, à froid ET à chaud ; conformité jugée sur la définition confirmée par le PO, sinon sur la plus stricte (réponse complète) |  |
| LLM-02 | à réaliser | critère : 6 rubriques renseignées avec valeurs mesurées |  |
| EVA-01 | à réaliser | critère : Valeur mesurée rapportée ; cible au moins 85 % |  |
| EVA-02 | à réaliser | critère : Valeur mesurée rapportée ; cible moins de 10 % |  |
| EVA-03 | à réaliser | critère : Valeur mesurée rapportée ; cible au moins 4 refus sur 5 |  |
| EVA-04 | à réaliser | critère : Valeur mesurée rapportée ; cible au moins 4 sur 5 |  |
| EVA-05 | à réaliser | critère : Valeur mesurée rapportée ; cible gain chiffré (vérifie H4) |  |
| STK-09 | à réaliser | critère : Présente dans le code et le fichier d'environnement figé |  |
| TST-06 | à réaliser | critère : Tests automatisés verts dans pytest |  |
| DEC-D02 | à réaliser | critère : Pour chaque candidat : 4 médianes de latence + fidélité, hallucinations, refus, appels d'outils ; règle de choix appliquée ; non-conformité déclarée si aucun candidat n'atteint les seuils |  |

### Lot D — Tableau de bord Streamlit (5 P1)

Effort (estimation) : **M** · Jour (PROPOSITION) : **03/11** · Dépendances : API (fait)

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| EF-21 | à réaliser | critère : Filtres fonctionnels ; données issues de l'API (pas de calcul local) |  |
| EF-22 | à réaliser | critère : Courbe affichée pour toute parcelle ; moyenne calculée par culture et année |  |
| EF-23 | à réaliser | critère : Valeurs identiques à celles de MLflow / L4 |  |
| EF-34 | à réaliser | critère : Interface Streamlit ou Gradio affichant réponses et sources (US26) |  |
| ENF-14 | à réaliser | critère : Revue des libellés (liste) ; aucun nom de colonne brut affiché |  |

### Lot P — Empaquetage et installation (5 P1)

Effort (estimation) : **M** · Jour (PROPOSITION) : **05/11** · Dépendances : tous les services ; une machine vierge pour l'essai

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| ENF-13 | à réaliser | reste tableau de bord, MLflow, assistant et test sur machine vierge (US29) |  |
| REP-02 | partiellement conforme | critère : Installation à partir du fichier figé sur machine vierge |  |
| ENV-01 | à réaliser | critère : Installation réussie sur machine vierge |  |
| ENV-02 | à réaliser | critère : Inférence CPU vérifiée |  |
| REC-01 | à réaliser | critère : Préparé et répété avant la soutenance |  |

### Lot M — Compléments modèle et API (6 P1)

Effort (estimation) : **S à M** · Jour (PROPOSITION) : **29/10 → 30/10** · Dépendances : selon la ligne

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| EF-14 | partiellement conforme | l'importance globale (US18) n'est pas servie par l'API | S ; servir l'importance globale (déjà calculée en US18) par l'API |
| ENF-01 | partiellement conforme | cible non atteinte avec l'explication ; « poste cible » non défini ; mesure sans réseau | M ; p95 = 432 ms avec l'explication : réduire le coût de l'explication (moins de permutations, ou explication à la demande) est une DÉCISION de Saliou |
| ENF-09 | partiellement conforme | prévisions servies non enregistrées dans une table | M ; table des prévisions servies (base PostgreSQL ou fichier journal) |
| ENF-10 | partiellement conforme | registre de modèles MLflow non utilisé | M ; enregistrer le paquet dans le registre MLflow et le charger depuis lui |
| REP-03 | à réaliser | critère : Nombre de runs = nombre de configurations | S ; compter les runs MLflow contre les configurations |
| STK-03 | partiellement conforme | critère : Présente dans le code et le fichier d'environnement figé | M ; schéma et chargement en base non faits (US09) : les données sont servies depuis les fichiers nettoyés |

### Lot L — Livrables écrits (rédaction par Saliou) (13 P1)

Effort (estimation) : **L** · Jour (PROPOSITION) : **06/11 → 09/11 (hors gel du code)** · Dépendances : résultats finaux (T, assistant)

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| REP-04 | à réaliser | critère : Écart nul entre notebook rejoué et tableaux L4 |  |
| L1 | à réaliser | critère : Livré au format PDF avant l'échéance « Revue sprint 1, 20 nov. » |  |
| L2 | partiellement conforme | critère : Livré au format CSV, rapport HTML ou PDF avant l'échéance « Revue sprint 1, 20 nov. » |  |
| L3 | à réaliser | critère : Livré au format Notebook exécutable avant l'échéance « Revue sprint 2, 27 nov. (version provisoire) » |  |
| L4 | à réaliser | critère : Livré au format PDF de 10 pages au plus avant l'échéance « Dépôt final, 3 déc. » |  |
| L5 | à réaliser | critère : Livré au format CSV, JSON avant l'échéance « Revue sprint 1, 20 nov. » |  |
| L6 | à réaliser | critère : Livré au format PDF avant l'échéance « Dépôt final, 3 déc. » |  |
| L7 | à réaliser | critère : Livré au format Dépôt Git, Docker Compose avant l'échéance « Dépôt final, 3 déc. » |  |
| L8 | à réaliser | critère : Livré au format Markdown, Swagger avant l'échéance « Dépôt final, 3 déc. » |  |
| L9 | à réaliser | critère : Livré au format Présentation avant l'échéance « Soutenance, 4 déc. » |  |
| L10 | à réaliser | critère : Livré au format Jira, PDF avant l'échéance « À chaque revue, complet au dépôt du 3 déc. » |  |
| REC-02 | à réaliser | critère : Préparé et répété avant la soutenance |  |
| RDU-01 | en cours | critère : Matrice C/CP/NC renseignée avec référence pour chaque ligne |  |

### Lot S — Scrum et Jira (actions de Saliou) (14 P1)

Effort (estimation) : **M** · Jour (PROPOSITION) : **au fil de l'eau** · Dépendances : accès Jira de Saliou

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| SCR-01 | à réaliser | critère : 3 sprints démarrés aux dates prévues | dates du CdC (16/11 → 04/12) incompatibles avec le calendrier réel (rendu le 09/11) : à trancher par Saliou et l'enseignant |
| SCR-02 | à réaliser | critère : Jira contient 141 tickets aux bons sprints |  |
| SCR-03 | à réaliser | critère : Projet créé, accès enseignant vérifié |  |
| SCR-04 | à réaliser | critère : Noms exacts |  |
| SCR-05 | à réaliser | critère : Import sans erreur, hiérarchie parent/enfant conservée |  |
| SCR-06 | à réaliser | critère : Workflow configuré |  |
| SCR-07 | non conforme | critère : 100 % des commits avec une clé Jira valide | historique : des commits antérieurs à la correspondance Jira n'ont pas de clé ; non rattrapable sans réécrire l'historique (interdit) |
| SCR-08 | à réaliser | critère : 3 burndowns + 3 rapports |  |
| SCR-09 | à réaliser | critère : Chaque story tirée respecte la DoR |  |
| SCR-10 | à réaliser | critère : Chaque story « Terminé » respecte la DoD |  |
| SCR-11 | à réaliser | critère : Traces Jira pour chaque cérémonie |  |
| SCR-12 | à réaliser | critère : Commits réguliers sur les 3 semaines |  |
| SCR-13 | à réaliser | critère : Section README « Usage de l'IA » |  |
| SCR-14 | à réaliser | critère : Aucun bonus avant P1 du sprint |  |

### Lot C — Recette (4 P1)

Effort (estimation) : **M** · Jour (PROPOSITION) : **06/11** · Dépendances : toutes les P1 livrées

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| REC-03 | à réaliser | critère : Préparé et répété avant la soutenance |  |
| REC-04 | à réaliser | critère : Préparé et répété avant la soutenance |  |
| REC-05 | à réaliser | critère : Préparé et répété avant la soutenance |  |
| REC-06 | à réaliser | critère : Préparé et répété avant la soutenance |  |

### Lot B — Bloquées ou hors de portée (4 P1)

Effort (estimation) : **—** · Jour (PROPOSITION) : **—** · Dépendances : décision ou fourniture extérieure

| ID | Statut | Preuve manquante (d'après la matrice) | Précision |
|---|---|---|---|
| ENF-04 | à réaliser | critère : Pic mémoire mesuré (pile complète + LLM) < 16 Go ; modèle <= 8 B quantifié | D-02 fait de l'API Gemini le modèle principal et du LLM local une option désactivée ; tenir ENF-04 demande d'installer et de mesurer un modèle local (M à L) |
| DON-06 | bloqué | critère : Dictionnaire disponible | dictionnaire de données non fourni : dépend de l'enseignant |
| USG-01 | bloqué | critère : Dépôt non public ou données exclues ; prompts sans donnée personnelle | dépôt privé (D-25) ; reste la preuve « prompts sans donnée personnelle » (lot G) |
| DEC-D25 | en cours | reste preuve de visibilité fournie par l'étudiant | suivi par Saliou (pushs autorisés au cas par cas) |

