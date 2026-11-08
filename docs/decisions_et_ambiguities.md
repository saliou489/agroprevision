# Décisions, ambiguïtés et risques — AgroPrévision

> Audit initial du 24 octobre 2026. Chaque point cite ses références exactes, puis donne les interprétations possibles, la solution recommandée et la décision attendue.
> Références : **CdC** = cahier des charges AO-ASA-2026-02 ; **BKL** = backlog (PDF ou CSV) ; **DATA** = constat vérifié sur les fichiers réels (voir `audit_donnees.md`).
> Mis à jour le 24/10/2026 avec les décisions de l'étudiant (§0).
> Statut d'une décision : **DÉCIDÉE**, **OUVERTE** (votre accord est nécessaire), **PROPOSÉE** (je l'applique par défaut sauf objection) ou **INFO** (point à connaître, sans décision).

## Vue d'ensemble

| ID | Sujet | Type | Urgence | Statut |
|---|---|---|---|---|
| D-01 | Variables climatiques de saison et prévision à date partielle (fuite) | contradiction / risque | levé | **DÉCIDÉE 24/10** (§0) |
| D-02 | Choix du LLM : ENF-02 (< 8 s) contre ENF-04 (local) sur le matériel réel | contradiction | levé (mesures à faire) | **DÉCIDÉE 24/10** (§0), **REMPLACÉE 27/10** par Saliou : API Gemini en principal (voir « D-02 — mise à jour du 27/10 ») ; confirmation écrite de l'enseignant en attente |
| D-03 | Articulation des protocoles de validation (2023, spatial, aléatoire, calibration, recouvrement des parcelles) | ambiguïté | levé | **DÉCIDÉE 24/10** (§0) |
| D-04 | Référence naïve en validation spatiale (département inconnu) | omission | important | PROPOSÉE |
| D-05 | Interprétation de la cible OS3 (« erreur relative inférieure de 25 % ») | ambiguïté | important | VALIDÉE (Saliou, 07/11/2026) |
| D-06 | Critères d'acceptation qui dépendent d'un résultat (US17, §12.2, objectif du sprint 2) | critère non garanti | important | PROPOSÉE |
| D-07 | Dictionnaire de données absent | omission | important | PROPOSÉE (question au PO) |
| D-08 | Nom du fichier NDVI (`_1`) | point à vérifier | secondaire | PROPOSÉE |
| D-09 | Version du CdC : 1.3 dans l'historique, 1.0 en pied de page | incohérence | secondaire | INFO |
| D-10 | Numérotation EF discontinue (27 EF, pas 37) | point à vérifier | secondaire | INFO |
| D-11 | Priorités de l'annexe B incohérentes avec les sections 5 et 8 | contradiction | secondaire | PROPOSÉE |
| D-12 | « Tableau de bord cartographique » (§3.3) alors que la carte est P2 | contradiction | important | PROPOSÉE |
| D-13 | Journalisation : EF-36 en P2 contre §8.5 (obligatoire) | contradiction | important | PROPOSÉE |
| D-14 | Rôles : aucune affectation producteur, technicien ou coopérative dans les données | omission | important | PROPOSÉE |
| D-15 | Wolof attendu par les producteurs (§4), mais EF-35 en P2 | ambiguïté | secondaire | INFO |
| D-16 | Base vectorielle : Chroma/Qdrant (§8.1, US23) ou aussi pgvector (§10.2) | contradiction | secondaire | PROPOSÉE |
| D-17 | GeoPandas « imposé » et PostGIS « recommandé », alors que la carte est P2 | ambiguïté | secondaire | PROPOSÉE |
| D-18 | Version de Python (venv 3.14) et compatibilité des bibliothèques imposées | risque | important | **DÉCIDÉE 24/10** (§0) |
| D-19 | Sens du paramètre « date » de l'API de prévision | ambiguïté | important | PROPOSÉE |
| D-20 | Région incohérente avec le département (10 lignes) dans la sortie existante | défaut de données / code | important | PROPOSÉE |
| D-21 | 10 NDVI = −0,5 dans le domaine [−1 ; 1] mais aberrants | point à vérifier | important | PROPOSÉE |
| D-22 | Un rendement égal à 0 (Mil 2024, pluie normale) | point à vérifier | secondaire | PROPOSÉE |
| D-23 | Rendements manquants ou invalides (32 lignes) : traitement pour la modélisation | règle métier | important | PROPOSÉE |
| D-24 | Imputation de date_semis, engrais et variété : où et comment | ambiguïté | important | PROPOSÉE |
| D-25 | Données à diffusion restreinte publiées sur GitHub | risque de conformité | **bloquant pour toute publication distante** | **DÉCIDÉE 24/10**, vérification par l'étudiant en cours (§0) |
| D-26 | Clés Jira fictives dans le dépôt existant (« AGRO-xx », « AGRO-12 ») | non-conformité | important | PROPOSÉE |
| D-27 | Trois emplacements du projet | risque | important | PROPOSÉE |
| D-28 | Définition de la « première réponse » dans ENF-02 | ambiguïté | important | **APPLIQUÉE 27/10** : définition la plus stricte (réponse complète) ; premier jeton et temps total rapportés |
| D-29 | Modèle servi en production et explication SHAP | ambiguïté | important | PROPOSÉE |
| D-30 | Modèles disponibles à la recette (registre MLflow sur une machine vierge) | risque | important | PROPOSÉE |
| D-31 | Travaux réalisés avant le sprint 1 (calendrier Scrum) | risque | secondaire | PROPOSÉE |
| D-32 | Constitution du corpus de 30 documents publics réels | risque / dépendance | important | PROPOSÉE |
| D-33 | Les 5 questions de parcelle font-elles partie des 20 questions de référence ? | ambiguïté | important | PROPOSÉE (question au PO) |
| D-34 | Livrables PDF (L1, L4, L6, L10) : outil de production | dépendance technique | secondaire | PROPOSÉE |
| D-35 | ENF-05 (pages < 1,5 Mo) difficile à tenir avec Streamlit | risque | secondaire | INFO |
| D-36 | Les titres des stories ne respectent pas la DoR (« en tant que… je veux… ») | incohérence | secondaire | PROPOSÉE |
| D-37 | 59 coopératives dans les données, 48 annoncées | incohérence | secondaire | INFO |
| D-38 | Scénario §4.1 incompatible avec les données | incohérence | secondaire | INFO |
| D-39 | Exemples d'anomalies du §6.3 différents des anomalies réelles | point à vérifier | secondaire | INFO |
| D-40 | Schéma d'architecture du §10.1 non lisible par extraction | limite d'audit | secondaire | INFO |
| D-41 | À la décade 7, le « pic » NDVI est souvent tronqué | risque scientifique | important | INFO |
| D-42 | Agent : framework (§10.2) ou boucle écrite à la main (§8.2) | ambiguïté | secondaire | PROPOSÉE |
| D-43 | Pratiques culturales (engrais, irrigation, appui, semence) connues à la décade 7 ? | ambiguïté (issue de D-01) | important | **CONFIRMÉE ORALEMENT 27/10** par l'enseignant ; analyse de sensibilité maintenue |
| D-44 | Réglage d'alpha (US13) : plis internes, imputation, stockage MLflow | méthode | important | **VALIDÉE 27/10** par Saliou |
| D-45 | `decade_max_d7` : critère préenregistré appliqué (US14) | décision préenregistrée | important | **APPLIQUÉE 27/10** : retirée, pour tous les modèles |
| D-46 | GRU minimal et ablation non sacrifiables | contradiction calendrier / P1 | grave | **DÉCIDÉE 27/10** par Saliou |
| D-47 | R11 complète des attributs de sol à partir de campagnes 2025 | limite (fuite formelle) | secondaire | **ACCEPTÉE ET DOCUMENTÉE 27/10** |

---

## 0. Décisions de l'étudiant du 24/10/2026, avec critères, tests et preuves attendues

Ces décisions remplacent les recommandations initiales des points D-01, D-02, D-03, D-18 et D-25 détaillés plus bas. Les exigences d'origine, leurs priorités et leurs références au CdC sont **inchangées**. Dans la matrice, seuls les critères, les tests, les statuts et les commentaires des exigences concernées ont évolué (famille « Décisions du 24/10/2026 » : DEC-D01, DEC-D02, DEC-D03, DEC-D18, DEC-D25 et VAL-06).

### D-25 — Confidentialité : aucune publication distante

**Décision** : la confidentialité bloque **toute** nouvelle publication distante (push, *release*, partage d'artefact). L'étudiant vérifie la visibilité depuis son compte GitHub. Il rend le dépôt privé s'il est public et conserve, ou rétablit explicitement, l'accès en lecture de l'enseignant. Pendant cette vérification, seules des tâches locales et non destructives sont réalisées. Je n'affirme rien sur la visibilité sans une preuve fournie par l'étudiant.

| Critère d'acceptation | Test / contrôle | Preuve attendue |
|---|---|---|
| Aucun `git push` possible tant que l'autorisation n'est pas donnée | Hook local `.git/hooks/pre-push` qui refuse si `docs/PUBLICATION_AUTORISEE` est absent (copie versionnée : `scripts/hooks/pre-push`) ; `tests/test_garde_publication.py` | Sortie du hook ; `git log origin/main..HEAD` montre des commits locaux non poussés |
| Aucun nouvel artefact de données publié | Contrôle `git log origin/main` inchangé (`58a0d23`) | Empreinte du commit distant consignée |
| Visibilité et accès de l'enseignant vérifiés | Contrôle **manuel par l'étudiant** (non automatisable sans accès au compte) | Capture ou déclaration de l'étudiant, datée, consignée dans L10 |

Levée du blocage : l'étudiant confirme, puis crée le fichier `docs/PUBLICATION_AUTORISEE` (date et visibilité constatée). USG-01 passe de « bloqué » à « conforme » seulement avec cette preuve.

### D-01 — Prévision à la décade 7 : uniquement l'information disponible

**Décision** : le modèle principal (opérationnel) n'utilise que les informations disponibles à la date de prévision. Les cumuls de saison complète sont exclus. Des cumuls jusqu'à la décade 7 sont calculés quand les données source le permettent. Les variables de saison complète servent uniquement à une **analyse rétrospective distincte**, étiquetée comme utilisant des informations futures, qui n'est jamais présentée comme une prévision opérationnelle.

Ce que permettent les données source (vérifié) :

| Variable | Résolution dans les sources | À la décade 7 |
|---|---|---|
| `pluie_cumul_mm`, `nb_jours_pluie`, `pause_pluvio_max_j`, `temp_max_moy_c` | une valeur par campagne, sans date | **exclues** : aucun cumul partiel n'est calculable, faute de données infra-saisonnières. Aucune valeur ne sera reconstituée ou inventée. |
| NDVI, EVI | décadaire (12 décades) | cumuls et statistiques **sur d1–d7 seulement** : aire sous la courbe, maximum observé et sa décade, pente d1→d7 et d5→d7, valeur en d7 |
| `couverture_nuageuse_pct` | décadaire | cumul d1–d7 : nombre de décades nuageuses (≥ 55 %), couverture moyenne. C'est une information **observée** à d7 et un indicateur indirect de la pluviosité, à documenter comme tel. |
| sol, pH, matière organique, surface, coordonnées, département, culture, variété, date de semis | constantes ou connues au semis | utilisées |
| `engrais_kg_ha`, `irrigation`, `appui_technique`, `semence_certifiee` | une valeur par campagne | **supposées connues à d7, sous réserve** (D-43) |

| Critère d'acceptation | Test | Preuve attendue |
|---|---|---|
| La liste des variables autorisées par date est versionnée | revue de `config/variables_par_date.yaml` | fichier versionné |
| 0 variable de saison et 0 décade 8–12 dans le jeu d1–7 | `tests/test_fuite.py::test_aucune_variable_de_saison_a_d7` | test vert |
| Perturber les décades 8–12 et les 4 variables de saison ne change pas le jeu d1–7 | `tests/test_fuite.py::test_invariance_au_futur` | test vert |
| Les cumuls d1–7 sont calculés sur la série **tronquée avant comblement** | `tests/test_features.py::test_cumuls_d7_causaux` | test vert |
| 100 % des résultats qui utilisent la saison complète portent l'étiquette `RÉTROSPECTIF — informations futures` et figurent dans des tableaux séparés | `tests/test_etiquetage_retrospectif.py` | tableaux L4 séparés |
| Analyse de sensibilité sans les pratiques (D-43) | exécution comparée | ligne dédiée dans L4 |

### D-02 — LLM local : mesurer avant de conclure

**Décision** : commencer par un LLM local quantifié et tester des modèles plus légers avant de conclure. Mesurer, sur le jeu de référence, le délai avant le premier token et le temps de réponse complète, à froid et à chaud, puis en calculer les médianes. Mesurer aussi la fidélité, les hallucinations, les refus corrects et la précision des appels d'outils. Aucune API payante sans autorisation explicite. Si aucune configuration locale n'atteint les seuils, la non-conformité est documentée objectivement, avec les options possibles.

**Définition opérationnelle proposée pour ENF-02** : le CdC dit « première réponse en moins de 8 s (médiane) », ce qui reste ambigu (D-28). Les deux grandeurs sont mesurées et rapportées :
- **TTFT** : temps entre l'envoi de la question et le premier token affiché, appels d'outils inclus ;
- **temps total** : temps jusqu'à la réponse complète.

Tant que le PO n'a pas confirmé la définition, **la conformité est jugée sur la lecture la plus stricte (temps total)** et le TTFT est rapporté en complément. Je ne revendiquerai pas la conformité sur la lecture la plus favorable.

**Protocole de mesure préenregistré** :
- Questions : les 20 questions de référence et les 5 questions de parcelle (D-33).
- **À froid** : modèle déchargé (`keep_alive: 0`, puis vérification avec `ollama ps`) avant la question. **À chaud** : modèle déjà chargé, une question d'échauffement exclue des mesures.
- Paramètres fixes : `temperature = 0`, `num_ctx` fixé, au plus 3 passages, nombre maximal de tokens générés fixé. La machine et les autres charges sont consignées.
- Candidats, de 1,5 à 8 B, quantifiés, avec appel d'outils dans Ollama : `qwen2.5:1.5b`, `qwen2.5:3b` (présent), `llama3.2:3b`, `qwen2.5:7b`, `llama3.1:8b` (présent). Les téléchargements sont locaux et gratuits, autour de 1 à 5 Go par modèle.
- **Règle de choix (fixée avant les mesures)** : parmi les candidats qui atteignent fidélité ≥ 85 %, hallucinations < 10 %, refus ≥ 4/5 et appels d'outils ≥ 4/5, on retient celui dont la **médiane du temps total à chaud** est la plus faible. Si aucun n'atteint les seuils de qualité, on retient celui qui en atteint le plus et on déclare la non-conformité. ENF-02 est déclarée conforme seulement si la médiane mesurée est < 8 s selon la définition retenue.

| Critère d'acceptation | Test | Preuve attendue |
|---|---|---|
| 4 médianes (TTFT et total × froid et chaud) par candidat | `scripts/bench_llm.py` | `evaluation/latences.csv` (mesures brutes et médianes) |
| Qualité mesurée par candidat | rejeu, puis annotation manuelle versionnée | `evaluation/qualite_par_modele.csv` ; grille d'annotation |
| Mémoire maximale < 16 Go (ENF-04) | `docker stats` pendant le rejeu | relevé dans la fiche LLM |
| Choix conforme à la règle préenregistrée | relecture | fiche LLM (L6) |
| Aucune clé d'API payante utilisée | `.env.example` sans clé ; aucune dépendance d'API payante | revue |

La mesure préliminaire du 24/10 (prompt synthétique, temps total à froid : 52 s en 3 B, 135 s en 8 B) **n'est pas une preuve ENF-02**. Elle sert seulement à motiver le banc de mesure.

### D-03 — Protocoles de validation (préenregistrés)

**Décision** : le protocole temporel principal du CdC est conservé (2022–2024 → 2025) et aucun résultat de 2025 ne sert à ajuster les modèles. Les cinq protocoles sont distingués comme suit :

| # | Protocole | Apprentissage | Test | Ce qu'il mesure | Limites déclarées |
|---|---|---|---|---|---|
| T | Temporel principal | 2022–2024, tous départements | 2025 (une seule exécution) | Prévision d'une campagne future, pour des parcelles potentiellement déjà connues | 377/377 parcelles de 2025 déjà vues : ne mesure pas la généralisation à de nouvelles parcelles |
| D | Année sèche (rétrospectif) | 2022 + 2024 | 2023 | Robustesse à une année sèche jamais vue | **Pas une simulation chronologique** : 2024 est postérieure à 2023. Parcelles de 2023 toutes vues en 2022 ou 2024 |
| S | Spatial | GroupKFold par département, **k = 6** (2 départements par pli), sur 2022–2024 | départements du pli | Généralisation à des zones non vues | Mélange des années ; ensemble de développement de taille limitée |
| R | Aléatoire naïf | KFold mélangé, k = 6, graine 2026, sur **exactement les mêmes observations que S** | — | L'optimisme d'un découpage aléatoire (comparé à S) | Fuite intentionnelle (même parcelle, même département) : c'est l'objet de la comparaison |
| ST | Spatio-temporel complémentaire | 2022–2023, hors départements du pli | 2024, départements du pli (mêmes 6 plis que S) | Temps et espace ensemble, sans toucher à 2025 | Moins de données d'apprentissage (2 années) |

Règles communes :
- Les observations sans rendement exploitable sont exclues de l'apprentissage, du réglage, de la calibration et de l'évaluation, mais **figurent dans le manifeste** avec leur indicateur.
- Le réglage des hyperparamètres et la calibration conforme utilisent les plis de S (2022–2024) ; 2025 n'est jamais utilisé.
- Chaque protocole est exécuté en version d1–7 (opérationnelle) et en version complète.
- Répartition des départements dans les plis : affectation déterministe, sans hasard, par taille décroissante vers le pli le moins rempli (même principe que `GroupKFold` de scikit-learn). La table département → pli est publiée dans le préenregistrement.

**Préenregistrement** : `docs/protocoles/partitions.csv` contient une ligne par observation × protocole × pli, avec le rôle (apprentissage / test / exclu), les années, le département et la parcelle. Ses empreintes SHA-256 et celles des données propres sont consignées dans `docs/protocoles/preenregistrement.md` **avant tout entraînement**. Elles sont revérifiées au moment de l'évaluation finale.

| Critère d'acceptation | Test (`tests/test_partitions.py`) | Preuve attendue |
|---|---|---|
| Aucune ligne 2025 dans un apprentissage, quel que soit le protocole | `test_2025_jamais_en_apprentissage` | test vert |
| D : apprentissage = {2022, 2024}, test = {2023} | `test_protocole_annee_seche` | test vert |
| S et ST : 0 département et 0 parcelle de test dans l'apprentissage du même pli | `test_spatial_sans_fuite`, `test_spatiotemporel_sans_fuite` | tests verts |
| ST : apprentissage ⊂ {2022, 2023}, test ⊂ {2024} | `test_spatiotemporel_annees` | test vert |
| R et S portent sur le même ensemble d'observations | `test_aleatoire_memes_observations` | test vert |
| Chaque département est test dans exactement 1 pli | `test_couverture_des_plis` | test vert |
| Manifeste figé avant le premier entraînement | empreinte recalculée = empreinte consignée | `preenregistrement.md` (date, empreintes, commit local) |

### D-18 — Python 3.12 de référence dans Docker

**Décision** : Python 3.12 est l'environnement de référence reproductible, de préférence dans Docker Compose. Python 3.14 n'est ni désinstallé ni modifié, et l'installation Windows globale n'est pas touchée. Les versions compatibles sont vérifiées, les versions réellement installées sont figées, puis les tests d'import et de démarrage sont exécutés. Si une installation de Python 3.12 sur l'hôte devenait indispensable, les raisons et la commande seraient présentées avant toute action.

| Critère d'acceptation | Test | Preuve attendue |
|---|---|---|
| L'image `python:3.12-slim` (version exacte épinglée) se construit sans erreur | `docker compose build dev` | journal de construction |
| Chaque dépendance imposée s'importe et affiche sa version | `docker compose run --rm dev python scripts/verifier_imports.py` | sortie jointe |
| Les versions installées sont figées | `pip freeze` dans l'image → `requirements.lock` ; l'image est reconstruite depuis le fichier figé | `requirements.lock` |
| Les tests passent dans le conteneur | `docker compose run --rm dev pytest` | sortie pytest |
| Hôte non modifié | `py -0p` inchangé avant/après | sortie consignée |

### D-43 — Pratiques culturales connues à la décade 7 (nouveau, issu de D-01)

1. **Références** : décision D-01 (« seules les informations disponibles à la date de prévision ») ; DATA : `engrais_kg_ha`, `irrigation`, `appui_technique` et `semence_certifiee` ont une valeur par campagne, sans date. 2. **Type** : ambiguïté. 3. **Impact** : l'engrais est la variable la plus corrélée au rendement (Spearman +0,34). L'exclure à tort dégraderait le modèle ; l'inclure à tort introduirait une fuite. 4. **Interprétations** : (a) dose et pratiques décidées et appliquées avant la décade 7 (semis + 61 jours ; les apports de couverture se font en général dans les 30 à 45 premiers jours) ; (b) dose totale de saison, éventuellement complétée après d7. 5. **Recommandation** : (a) comme hypothèse **explicite**, avec une **analyse de sensibilité sans ces variables** rapportée dans L4. 6. **Urgence** : important (US11). 7. **Décision attendue** : confirmation du PO (question 8).

**Mise à jour du 27/10/2026** : l'enseignant a confirmé **oralement** (27/10) que les pratiques (engrais, irrigation, appui technique, semence certifiée) sont connues à la décade 7. L'hypothèse (a) est donc retenue. L'**analyse de sensibilité sans ces variables est maintenue** et sera rapportée dans L4 : une confirmation orale ne remplace pas une trace écrite.

---

## Points bloquants ou importants (détail)

### D-01 — Variables climatiques de saison et prévision à date partielle

> **Remplacé par la décision du 24/10/2026 (§0).** Le texte ci-dessous est l'analyse initiale, conservée pour la traçabilité.

1. **Références** : EF-12 (§5.2, P1) ; §7.2.4 (« chaque modèle évalué avec les décades 1 à 7 seulement ») ; critère US11 (« aucune variable connue après la date de prévision ») ; H2 (§2.4) ; §4.1 (le scénario du 25 août utilise la pause pluviométrique) ; EF-16 (« pluie restante ») ; INC-03 (ablation « climat et pratiques seuls »). DATA : `pluie_cumul_mm`, `nb_jours_pluie`, `pause_pluvio_max_j` et `temp_max_moy_c` sont des **valeurs uniques par campagne**, sans date. Ce sont des agrégats de la saison. Les dates NDVI montrent que la décade 1 tombe au semis + 1 jour (1 480 cas sur 1 480) et la décade 12 au semis + 111 jours. La décade 7 correspond donc à environ 61 à 70 jours après le semis.
2. **Type** : contradiction et risque de fuite d'information.
3. **Impact** : si ces variables entrent dans le modèle « décades 1 à 7 », il utilise des informations postérieures à la date de prévision. Les performances seraient surestimées, ce qui touche directement le critère « Rigueur de la modélisation et du protocole de validation » (25 % de la note). À l'inverse, les exclure empêche de tester H2 à date partielle et rend EF-16 inapplicable.
4. **Interprétations possibles** :
   - (a) **Stricte** : à date partielle, on exclut les 4 variables de saison. Le modèle utilise NDVI d1–7, sol, pratiques, culture, variété et date de semis.
   - (b) **Hypothèse documentée** : on considère que ces agrégats sont connus à la date de prévision. On les utilise, mais le résultat est présenté comme un **scénario « climat connu »**, c'est-à-dire une borne optimiste.
   - (c) **Reconstitution** : on approche la pluie partielle à partir d'une autre source. C'est impossible sans données journalières ; ce serait une donnée inventée, donc à exclure.
5. **Recommandation** : (a) comme **résultat principal** pour EF-12 et VAL-05. (b) est rapporté **à part et clairement étiqueté** pour mesurer l'apport potentiel du climat (H2) et préparer EF-16. Sur la série complète (12 décades), les 4 variables sont utilisées normalement. Justification : c'est la seule option qui respecte littéralement le critère US11 ; l'option (b) reste visible et chiffrée.
6. **Urgence** : bloquant pour US11, US12 et US16 (sprint 2).
7. **Décision attendue** : valider (a) + (b) étiqueté, ou indiquer que le PO considère ces variables comme connues à la date de prévision. La réponse peut être demandée au PO en revue du sprint 1 (question au client US02).

### D-02 — Choix du LLM face au matériel réel

> **Remplacé par la décision du 24/10/2026 (§0).** Le texte ci-dessous est l'analyse initiale, conservée pour la traçabilité.

1. **Références** : §8.3 (« un seul LLM, local ou par API ») ; §10.2 (« Imposé ») ; ENF-02 (P1 : première réponse < 8 s en médiane) ; ENF-04 (P1 : LLM **local** sur 16 Go, ≤ 7–8 B quantifié) ; ENF-08 et §6.5 (aucune donnée nominative vers un tiers) ; §11.7 (en cas de panne de l'API, « repli sur le modèle local ») ; US45 (comparaison local/API en bonus P3). DATA et mesure : poste i7-8565U (4 cœurs, 2018), 32 Go de RAM, sans GPU CUDA. Mesure Ollama du 24/10 avec un contexte d'environ 1 600 tokens et 60 tokens générés : **llama3.1 8B : 135 s** (lecture du contexte 14,6 tokens/s, génération 2,1 tokens/s) ; **qwen2.5 3B : 52 s** (53,6 et 5,4 tokens/s).
2. **Type** : contradiction entre deux P1 sur le matériel cible.
3. **Impact** : un LLM local de 7–8 B respecte ENF-04 et ENF-08 mais **ne peut pas** respecter ENF-02 sur ce poste. Le rejeu des 20 questions prendrait aussi 40 à 60 minutes à chaque modification de prompt (TST-06). Un LLM par API respecte ENF-02, mais ENF-04 reste non démontrée et il faut une clé payante. Le choix touche 20 % de la note (assistant IA).
4. **Interprétations possibles** :
   - (a) **Local 7–8 B** (Qwen2.5-7B-Instruct ou Llama 3.1 8B, Q4) : ENF-04 et ENF-08 conformes ; ENF-02 déclarée non conforme avec la mesure. La machine de recette peut être plus rapide.
   - (b) **Local 3 B** (Qwen2.5-3B) avec un contexte réduit (3 passages courts) et l'affichage progressif de la réponse (*streaming*) : ENF-04 conforme ; ENF-02 incertaine (autour de 10 à 20 s, à mesurer) ; qualité et appels d'outils moins bons.
   - (c) **API** (par exemple un modèle Claude, Mistral ou autre) comme LLM principal unique : ENF-02 conforme ; ENF-08 conforme seulement avec des identifiants pseudonymes, ce qui est le cas des données (aucun nom de producteur) ; ENF-04 non démontrée ; coût réel et clé nécessaires.
   - (d) **Local en principal, API pour la comparaison bonus US45** : (a) ou (b), plus la mesure ENF-02 sur l'API présentée comme comparaison.
5. **Recommandation** : (b) ou (a) **local** comme LLM unique principal (Ollama, dans Docker Compose), avec un contexte court, le *streaming* et un modèle d'embedding léger. La raison : ENF-04 ne peut être satisfaite que par un modèle local, alors qu'ENF-02 dépend du matériel de recette. Je propose de **mesurer qwen2.5:7b et qwen2.5:3b** sur le jeu de référence dès qu'il existera, puis de figer le choix avec ces chiffres dans la fiche LLM. Une API ne serait ajoutée qu'avec votre accord explicite, puisqu'elle implique une dépense, en bonus US45.
6. **Urgence** : bloquant pour US24 à US28. À trancher avant le sprint 3, idéalement dès le sprint 1 (note de cadrage L1).
7. **Décision attendue** : local ou API ; si local, 3 B ou 7–8 B ; autorisation ou non d'une API payante. Une question au PO est aussi utile : la machine de recette a-t-elle un GPU ?

### D-03 — Articulation des protocoles de validation

> **Remplacé par la décision du 24/10/2026 (§0).** Le texte ci-dessous est l'analyse initiale, conservée pour la traçabilité.

1. **Références** : §7.2.1 à §7.2.4 ; critères US12 (« test final sur 2025 », « GroupKFold par département », « test séparé sur l'année sèche 2023 », « aucune parcelle en apprentissage et en test ») ; US14 (« hyperparamètres choisis en validation croisée par groupes ») ; §12.2 (« aucune parcelle de test ne figure dans l'apprentissage ») ; §7.4 (calibration conforme). DATA : chaque parcelle a exactement 3 campagnes sur 4 ans. **Les 377 parcelles de 2025 ont toutes au moins 2 campagnes en 2022–2024**, et les 386 parcelles de 2023 apparaissent toutes en 2022 ou 2024. Chaque parcelle n'a qu'un seul département (0 conflit). Effectifs à cible exploitable : 2022 = 362, 2023 = 378, 2024 = 361, 2025 = 367.
2. **Type** : ambiguïté, avec une contradiction littérale.
3. **Impact** : appliquée au test temporel, la règle « aucune parcelle de test en apprentissage » est **impossible**, car il resterait 0 ligne en 2025. Rien n'indique non plus avec quelles années entraîner le test de 2023, sur quelles années faire le GroupKFold, ni où calibrer. Un mauvais choix ferait fuiter 2025 dans le réglage du modèle.
4. **Interprétations et recommandation** (plan proposé) :

   | Protocole | Apprentissage | Test | Remarques |
   |---|---|---|---|
   | **T – temporel (principal)** | 2022–2024 | 2025, scellé et utilisé une seule fois | Recouvrement de parcelles **assumé et documenté** : c'est le cas opérationnel (prévoir une nouvelle campagne de parcelles connues). Pas de variable décalée de rendement de la parcelle. |
   | **D – année sèche** | 2022 + 2024 | 2023 | 2025 n'est pas utilisée, pour qu'elle reste scellée. Variante « laisser une année de côté » avec 2025 : rapportée uniquement en analyse de sensibilité. |
   | **S – spatial** | GroupKFold par département (k = 6, deux départements par fold) sur 2022–2024 | départements tenus à l'écart | Sert aussi au réglage des hyperparamètres (US14). Le test « aucune parcelle partagée » s'applique ici. |
   | **R – aléatoire naïf** | KFold mélangé (k = 6) sur **les mêmes lignes** que S | — | Montre l'optimisme (US16) ; même modèle, même données, seule la découpe change. |
   | **ST – spatio-temporel (complément)** | 2022–2024 des départements d'apprentissage | 2025 des départements tenus à l'écart | Seul protocole qui respecte à la fois le temps et l'absence de parcelle partagée (§12.2). |
   | Calibration conforme | scores hors-fold de S sur 2022–2024 (CQR) | appliquée à T, D, ST | 2025 n'est jamais utilisée pour calibrer. |

   Chaque protocole est exécuté en version **d1–7** et en version **complète**.
5. **Justification** : 2025 n'intervient dans aucun choix ; R et S portent sur les mêmes données, ce qui rend l'écart d'optimisme interprétable ; ST répond littéralement au §12.2 sans rendre T impossible.
6. **Urgence** : bloquant pour US12 (sprint 2).
7. **Décision attendue** : valider le plan, en particulier D sur 2022 + 2024 seulement, S sur 2022–2024 avec k = 6, et l'ajout de ST.

### D-04 — Référence naïve en validation spatiale

1. **Réf.** : §7.1 (« moyenne historique par département × culture ») ; VAL-03. 2. **Type** : omission. 3. **Impact** : en GroupKFold par département, le département testé est absent de l'apprentissage, donc la référence n'est pas définie. 4. **Interprétations** : repli sur la moyenne de la culture ; département voisin ; exclusion de la référence du protocole S. 5. **Recommandation** : en S et ST, repli sur la **moyenne de la culture calculée sur l'apprentissage**, signalé dans les tableaux. En T et D, moyenne département × culture sur l'apprentissage (0 cellule vide en 2022–2024 ; effectif minimal 5). 6. **Urgence** : important. 7. **Décision** : aucune, sauf objection.

### D-05 — Interprétation de la cible OS3 (VALIDÉE par Saliou le 07/11/2026)

1. **Réf.** : §3.2 OS3 : « Erreur relative inférieure de 25 % à la moyenne historique par département et culture ». 2. **Type** : ambiguïté. 3. **Impact** : la définition décide si la cible est atteinte. 4. **Interprétations** : (a) RMSE (ou MAE) du modèle ≤ 0,75 × celle de la référence naïve sur 2025 ; (b) erreur relative du modèle (MAPE) < 25 %. 5. **Recommandation** : (a), qui est la lecture grammaticale « inférieure de 25 % à », avec rapport des deux. 6. **Urgence** : important (rapport L4). 7. **Décision** : **VALIDÉE par Saliou le 07/11/2026** (consigne 35) : lecture (a), « RMSE_modèle <= 0,75 x RMSE_référence sur 2025 », référence département x culture. Mesure sur T (`docs/resultats/T_resultats.md`) : GRU 0,2063 contre 0,75 x 0,3471 = 0,2603 ; gain 40,6 % [35,5 ; 45,5]. OS3 conforme, limite écrite : une seule année de test.

### D-06 — Critères d'acceptation dépendant d'un résultat

1. **Réf.** : US17 (« couverture entre 76 % et 84 % sur 2025 ») ; §12.2 (« le modèle final doit battre la référence naïve ») ; objectif du sprint 2 (« un modèle validé sans fuite qui bat la référence ») ; H1 à H4 ; OS3 ; OS4. 2. **Type** : critère non garanti. 3. **Impact** : la tentation d'ajuster le modèle sur 2025 pour atteindre la cible produirait des résultats invalides. 4. **Interprétations** : test bloquant (CI rouge) ; ou évaluation rapportée. 5. **Recommandation** : ces critères deviennent des **tests d'évaluation qui rapportent la valeur et un verdict (atteint / non atteint)**, exécutés une seule fois sur 2025. En cas d'échec : déclaration CP/NC dans la matrice et analyse dans L4. Aucun réglage sur 2025. 6. **Urgence** : important. 7. **Décision** : aucune ; principe imposé par la consigne de mission.

### D-07 — Dictionnaire de données absent

1. **Réf.** : §6 (« avec un dictionnaire de données ») ; la consigne de mission le cite comme source attendue. Aucun fichier de ce type dans les dossiers inspectés. 2. **Type** : omission. 3. **Impact** : les unités officielles et les domaines admissibles (pH, surface, pluie, température, NDVI) sont **déduits** des noms de colonnes et des distributions. Les seuils de détection (rendement > 10 t/ha → kg/ha, surface > 20 ha → m², température > 45 → °F, pluie < 100 → cm) sont donc des hypothèses. 4. **Interprétations** : le dictionnaire existe mais n'a pas été transmis ; ou le CdC (§6.2 et §6.3) en tient lieu. 5. **Recommandation** : continuer avec les seuils actuels, documentés et testés, en vérifiant que chaque seuil tombe dans un « trou » de la distribution (c'est le cas, voir `audit_donnees.md` §5). Demander le dictionnaire au PO. 6. **Urgence** : important. 7. **Décision** : pouvez-vous fournir ce dictionnaire ou le demander ?

### D-12 — Carte : périmètre inclus contre priorité P2

1. **Réf.** : §3.3 (« tableau de bord cartographique ») ; EF-24 (P2) ; ENF-03 (P2) ; ENF-05 (« mode dégradé sans carte ») ; US40 (bonus). 2. **Type** : contradiction. 3. **Impact** : une carte développée en P1 consommerait du temps pris aux P1 réelles. 4. **Interprétations** : la carte est attendue en P1 ; ou la carte est un bonus. 5. **Recommandation** : appliquer la priorité détaillée, plus précise que le périmètre général : **carte = P2**, et la liste filtrable EF-21 couvre le besoin P1. Les coordonnées propres et un export GeoJSON (GeoPandas, D-17) sont préparés pour faciliter le bonus. 6. **Urgence** : important. 7. **Décision** : aucune, sauf objection.

### D-13 — Journalisation des réponses

1. **Réf.** : EF-36 (P2 : « journaliser questions, réponses, sources et notes d'utilité ») ; US42 (P2) ; §8.5 (« chaque réponse journalisée avec sources et outils appelés »), section 8 en P1 selon l'annexe B. 2. **Type** : contradiction de priorité. 3. **Impact** : une omission ferait perdre un garde-fou P1 ; ce journal sert aussi de preuve pour EVA-04 et ENF-08. 4. **Interprétations** : tout en P2 ; ou journal minimal en P1 et le reste en P2. 5. **Recommandation** : **journal minimal en P1** (question, réponse, sources, outils appelés, versions de prompt et de modèle) au titre du §8.5. Les **notes d'utilité** et la **consultation du journal dans l'interface** (EF-36, US42) restent en bonus P2. 6. **Urgence** : important. 7. **Décision** : aucune, sauf objection.

### D-14 — Rôles sans affectation dans les données

1. **Réf.** : §4 (5 rôles et leurs droits) ; ENF-06 ; §8.5. DATA : la colonne `cooperative` existe (59 valeurs), mais il n'y a ni producteur, ni technicien, ni affectation technicien ↔ coopérative ou producteur ↔ parcelle. 2. **Type** : omission. 3. **Impact** : les tests de contrôle d'accès exigent des affectations. 4. **Interprétations** : comptes de démonstration ; ou rôle producteur sans aucune donnée de parcelle. 5. **Recommandation** : un fichier `config/comptes_demo.yaml` **explicitement marqué « comptes fictifs de démonstration »** : 1 compte par rôle et quelques affectations (par exemple un technicien → 2 coopératives, un responsable → COOP-KAO-02, un producteur → 2 parcelles). Mots de passe générés au premier lancement et jamais versionnés. Producteur : assistant uniquement ; l'outil `prevoir_rendement` est limité à ses parcelles, et tout autre identifiant est refusé. 6. **Urgence** : important (US21). 7. **Décision** : aucune, sauf objection.

### D-18 — Version de Python

> **Remplacé par la décision du 24/10/2026 (§0).** Le texte ci-dessous est l'analyse initiale, conservée pour la traçabilité.

1. **Réf.** : §10.2 (Python ≥ 3.11, imposé) ; §7.5 (environnement figé). DATA : le venv du projet est en Python 3.14.3 ; Python 3.13 est aussi installé ; `requirements.txt` est en `>=` (non figé). 2. **Type** : risque. 3. **Impact** : LightGBM, PyTorch, SHAP, MAPIE et MLflow peuvent ne pas avoir de roues binaires pour 3.14 sous Windows. Des versions différentes entre le poste et Docker cassent la reproductibilité du notebook (REC-02). 4. **Interprétations** : rester en 3.14 ; passer en 3.12 ou 3.11 partout. 5. **Recommandation** : **Python 3.12** sur le poste et dans l'image Docker (`python:3.12-slim`), avec des dépendances épinglées en `==` dans un fichier figé. Cela demande d'installer Python 3.12 sur le poste : c'est une installation logicielle, que je ne fais pas sans votre accord. Variante sans installation : tout exécuter dans Docker, y compris le notebook. 6. **Urgence** : important ; à trancher avant l'ajout des bibliothèques de modélisation. 7. **Décision attendue** : installation de Python 3.12 en local, ou travail « tout Docker ».

### D-19 — Sens du paramètre « date » de l'API

1. **Réf.** : EF-20 (« prévision pour une parcelle et une date ») ; §8.2 `prevoir_rendement(parcelle_id, date)` ; §4.1 (« le 25 août »). DATA : campagnes 2022 à 2025 seulement ; NDVI décadaire depuis le semis. 2. **Type** : ambiguïté. 3. **Impact** : contrat d'API, agent et tests. 4. **Interprétations** : (a) la date fixe la campagne (année) et le nombre de décades observées, n = nombre de décades dont la date est ≤ date ; (b) la date n'est qu'une étiquette. 5. **Recommandation** : (a). Si n < 7, réponse 422 « trop tôt : au moins 7 décades nécessaires (à partir du JJ/MM) ». Si 7 ≤ n < 12, modèle d1–7. Si n = 12, modèle complet. La réponse indique le modèle et la date de données utilisés. Les campagnes hors 2022–2025 sont refusées. Pas de prévision sur une année future, faute de données d'entrée. 6. **Urgence** : important (US21). 7. **Décision** : aucune, sauf objection.

### D-20 — Région incohérente avec le département

1. **Réf.** : EF-02 ; §6.3 (« libellés de région mal saisis »). DATA : dans le brut, 15 lignes ont un libellé de région mal orthographié. **10 d'entre elles désignent la mauvaise région** (par exemple « Fatik » pour Bambey, qui appartient à la région de Diourbel). Le pipeline existant corrige l'orthographe mais **conserve la mauvaise région** : 10 lignes de `data/clean/parcelles_clean.csv` sont incohérentes, et 10 parcelles ont 2 régions. 2. **Type** : défaut du code existant. 3. **Impact** : variable « région » fausse, et rapport de qualité incomplet (OS1 : 100 % des anomalies traitées). 4. **Interprétations** : la région saisie fait foi ; ou le département fait foi (constant par parcelle, 0 faute dans les données). 5. **Recommandation** : **déduire la région du département** à l'aide d'une table de référence. Ce découpage administratif est un fait vérifiable : Bambey, Diourbel et Mbacké → Diourbel ; Fatick, Foundiougne et Gossas → Fatick ; Birkelane, Kaffrine et Koungheul → Kaffrine ; Guinguinéo, Kaolack et Nioro du Rip → Kaolack. La règle est tracée et testée. 6. **Urgence** : important (sprint 1). 7. **Décision** : aucune, sauf objection.

### D-21 — NDVI égaux à −0,5

1. **Réf.** : EF-04 ; US07 (« valeurs hors [−1, 1] invalidées »). DATA : exactement 10 valeurs NDVI = −0,500, alors que la couverture nuageuse est faible (4 à 28 %) et l'EVI normal (0,07 à 0,36). Aucune autre valeur négative. 2. **Type** : point à vérifier (anomalie probablement volontaire). 3. **Impact** : faux creux dans la série, qui fausse l'aire sous la courbe et la pente. 4. **Interprétations** : valeur réelle possible (eau, sol nu) ; ou erreur de saisie. 5. **Recommandation** : invalider comme **valeur implausible pour une parcelle cultivée** (NDVI < 0 avec EVI > 0 et ciel dégagé), puis la combler comme une lacune nuageuse. Règle distincte, tracée et testée. 6. **Urgence** : important (sprint 1). 7. **Décision** : aucune, sauf objection.

### D-23 — Rendements manquants ou invalides

1. **Réf.** : §6.1 (cible) ; §6.3 (manquants) ; consigne de mission (ne pas imputer la cible). DATA : après dédoublonnage, 25 rendements vides et 7 négatifs (−1,0 ou −0,5), soit 32 lignes non exploitables (8 en 2022, 8 en 2023, 6 en 2024, 10 en 2025). 2. **Type** : règle métier. 3. **Impact** : taille des jeux d'apprentissage et de test. 4. **Interprétations** : imputer la cible (rejeté) ; ou exclure ces lignes de l'apprentissage et de l'évaluation. 5. **Recommandation** : **exclusion** de l'apprentissage, du réglage, de la calibration et de l'évaluation, déjà marquée par `rendement_exploitable`. Les lignes restent en base et **peuvent recevoir une prévision** dans l'application, puisque leurs variables d'entrée existent. Effectifs rapportés dans L4. 6. **Urgence** : important. 7. **Décision** : aucune.

### D-24 — Imputation de date_semis, engrais et variété

1. **Réf.** : US06 (« imputer engrais, variété et date de semis », « stratégie justifiée pour chaque colonne restante ») ; EF-02 ; risque de fuite (§11.7). DATA : après nettoyage, 20 date_semis manquantes, 50 engrais (282 zéros légitimes par ailleurs) et 45 variétés (35 vides + 10 incompatibles). La date de la décade 1 du NDVI = date de semis + 1 jour dans **100 % des 1 480 cas observés**. 2. **Type** : ambiguïté sur l'étape de traitement. 3. **Impact** : une imputation par une statistique calculée sur tout le jeu fait fuiter des informations du test vers l'apprentissage. 4. **Interprétations** : imputer pendant le nettoyage ; ou dans le pipeline de modèle. 5. **Recommandation** : **date_semis** : imputation déterministe pendant le nettoyage (date NDVI décade 1 − 1 jour), justifiée par une relation exacte vérifiée et non par une statistique. **Engrais** : laissé manquant dans le jeu propre avec un indicateur, puis imputé dans le pipeline sklearn par la médiane culture × année calculée sur l'apprentissage seulement (LightGBM gère nativement les manquants). **Variété** : catégorie « Inconnue » plus un indicateur. Tout est documenté dans le rapport L2. 6. **Urgence** : important (sprint 1). 7. **Décision** : aucune, sauf objection.

### D-25 — Données à diffusion restreinte publiées sur GitHub

> **Remplacé par la décision du 24/10/2026 (§0).** Le texte ci-dessous est l'analyse initiale, conservée pour la traçabilité.

1. **Réf.** : fiche d'identification (« Confidentialité : diffusion restreinte aux étudiants de L3 ISD ») ; §6.5 (« données fictives et réservées au projet »). DATA : `origin/main` (`github.com/saliou489/agroprevision`) contient `data/raw/*.csv` et `data/clean/*.csv`. **Je n'ai pas vérifié la visibilité du dépôt** (aucune requête réseau). 2. **Type** : risque de conformité. 3. **Impact** : si le dépôt est public, il y a diffusion hors du périmètre autorisé. De plus, le §11.6 interdit les échanges de résultats entre étudiants, et un dépôt public les exposerait. 4. **Interprétations** : dépôt privé partagé avec l'enseignant (acceptable) ; ou dépôt public (non acceptable). 5. **Recommandation** : rendre ou garder le dépôt **privé** et donner l'accès à l'enseignant. **Vous** devez faire ce réglage sur GitHub. Je ne réécris pas l'historique Git sans votre accord. 6. **Urgence** : **bloquant, action immédiate**. 7. **Décision attendue** : confirmer la visibilité du dépôt et, s'il est public, le passer en privé.

### D-26 — Clés Jira fictives dans le dépôt

1. **Réf.** : §11.4.5 (« nommer chaque branche et chaque commit avec la clé du ticket ») ; DoD (« ticket lié au commit »). DATA : commit `58a0d23` « AGRO-xx Pipeline de nettoyage des données » ; branche `AGRO-12-nettoyage-unites`. Le projet Jira n'existe pas encore et les clés seront attribuées à l'import, sans garantie qu'AGRO-12 corresponde aux unités. Dans le CSV, l'Issue ID 12 est la sous-tâche « Créer le dépôt Git ». 2. **Type** : non-conformité. 3. **Impact** : la liaison Git ↔ Jira (10 % de la note pour le Scrum) est fausse pour ce commit. 4. **Interprétations** : réécrire l'historique ; ou le laisser et documenter. 5. **Recommandation** : **ne pas réécrire** l'historique déjà poussé. Créer le projet Jira et importer le backlog, relever la table « US → clé Jira », puis nommer toutes les branches et commits suivants avec les vraies clés. Le commit initial est mentionné dans le dossier Scrum (L10). 6. **Urgence** : important. 7. **Décision** : aucune ; action de votre côté dans Jira.

### D-27 — Trois emplacements du projet

1. **Réf.** : inspection du 24/10. `Semestre 5/agroprevision/` est le dépôt Git (référence). `Projet-2/Projet-2/agroprevision/` est une copie sans Git : même code, mais **sorties `data/clean` différentes et plus anciennes**. `Semestre 5/AgroPrévision/` est vide, créé à 22 h 16. 2. **Type** : risque. 3. **Impact** : confusion sur la version rendue. 4. **Interprétations** : le dossier vide est la cible voulue ; ou c'est le dépôt Git. 5. **Recommandation** : **`Semestre 5/agroprevision/` est la seule source de vérité**. Les documents d'audit y sont créés. Les documents officiels restent en lecture seule dans `Projet-2/Projet-2/`. Je ne supprime aucun des deux autres dossiers sans votre accord. 6. **Urgence** : important. 7. **Décision** : confirmer, et dire si le dossier vide `AgroPrévision/` avait un rôle.

### D-28 — « Première réponse » dans ENF-02

1. **Réf.** : ENF-02. 2. **Type** : ambiguïté. 3. **Impact** : conformité d'ENF-02 (D-02). 4. **Interprétations** : premier mot affiché (*streaming*) ; ou réponse complète. 5. **Recommandation** : mesurer et rapporter **les deux** (délai avant le premier mot et durée totale, en médiane). 6. **Urgence** : important. 7. **Décision** : question au PO. **Appliqué le 27/10** : conformité jugée sur la définition la plus stricte (réponse complète ≤ 8 s en médiane, « si possible ») ; voir « D-02 — mise à jour du 27/10 ».

### D-29 — Modèle servi en production

1. **Réf.** : EF-13 et EF-14 (médiane, intervalle et SHAP pour chaque prévision) ; §7.4 (« SHAP explique le modèle d'arbres ; l'explication du modèle séquentiel est un bonus ») ; ENF-01 (300 ms) ; H3. 2. **Type** : ambiguïté. 3. **Impact** : si le LSTM ou le GRU est le meilleur modèle, servir un modèle d'arbres doit être justifié. 4. **Interprétations** : servir le meilleur modèle quel qu'il soit ; ou servir LightGBM. 5. **Recommandation** : servir **LightGBM quantile calibré**, le seul qui remplit à lui seul EF-13, EF-14 et ENF-01, et déclarer l'écart de performance avec le séquentiel dans L4. Le choix sera revu sur les résultats réels. 6. **Urgence** : important (sprint 3). 7. **Décision** : à confirmer après les résultats du sprint 2.

### D-30 — Modèles disponibles à la recette

1. **Réf.** : US21 (« charger le modèle depuis le registre MLflow ») ; REC-01 (installation sur machine vierge) ; ENF-13. 2. **Type** : risque. 3. **Impact** : avec un registre vide, l'API ne démarre pas. 4. **Interprétations** : entraîner au démarrage ; ou livrer des artefacts. 5. **Recommandation** : un service d'initialisation `docker compose` qui exécute le pipeline (nettoyage → chargement → entraînement du modèle de production → enregistrement MLflow) s'il ne trouve aucun modèle. Durée cible inférieure à 10 minutes sur CPU ; le LSTM n'est pas nécessaire à l'API. 6. **Urgence** : important (sprint 3). 7. **Décision** : aucune, sauf objection.

### D-32 — Corpus de 30 documents publics réels

1. **Réf.** : §6.4 ; US20 ; L5 (revue du sprint 1). 2. **Type** : dépendance et risque. 3. **Impact** : sans corpus, ni RAG ni évaluation. Une fausse URL ou une citation inventée serait très pénalisante. 4. **Interprétations** : collecte manuelle ; ou recherche web assistée. 5. **Recommandation** : je recherche et propose des documents réels (FAO, ISRA, ANACIM, CILSS/AGRHYMET, CORAF, ICRISAT, IITA…), avec une URL **vérifiée par téléchargement effectif**. Vous validez la liste, car je ne dois pas affirmer l'existence d'un document que je n'ai pas récupéré. Le document piégé (GF-03) est **hors** des 30 et marqué comme fictif de test. 6. **Urgence** : important (sprint 1). 7. **Décision** : aucune ; un accès réseau sera nécessaire.

### D-33 — Questions de parcelle et jeu de référence

1. **Réf.** : §6.4 (20 questions, dont 5 hors corpus, avec réponse attendue et document source) ; §8.4 (« 5 questions de parcelle ») ; US25 (« tester les appels d'outils sur 5 questions »). 2. **Type** : ambiguïté. 3. **Impact** : composition et taille du jeu d'évaluation. 4. **Interprétations** : (a) 20 = 15 documentaires + 5 hors corpus, plus 5 questions de parcelle à part ; (b) 20 = 10 documentaires + 5 hors corpus + 5 de parcelle. 5. **Recommandation** : (a), qui garde intact le jeu « avec document source » du §6.4. 6. **Urgence** : important (sprint 1). 7. **Décision** : question au PO.

---

## Points secondaires

| ID | Références | Type | Impact | Interprétations | Recommandation | Urgence | Décision |
|---|---|---|---|---|---|---|---|
| D-08 | §6 (`series_ndvi_agrosahel.csv`) ; fichier réel `series_ndvi_agrosahel_1.csv` ; `run_cleaning.py` code le nom en dur | point à vérifier | Échec d'import si le PO fournit le nom officiel | Suffixe ajouté au téléchargement ; ou fichier différent | Même MD5 dans les deux copies ; accepter les deux noms (configuration) ; ne jamais renommer l'original | secondaire | aucune |
| D-09 | Historique v0.9 à 1.3 ; pied de page « version 1.0 » | incohérence | Référence citée dans les livrables | Pied de page non mis à jour | Citer « AO-ASA-2026-02 v1.3 (15/10/2026) » | secondaire | INFO |
| D-10 | §5 : EF-01–06, 10–16, 20–25, 30–37 | point à vérifier | Matrice | — | 27 EF inventoriées ; ne pas créer d'EF-07, 08, etc. | secondaire | INFO |
| D-11 | Annexe B : « EF-20 à EF-25 P1/P2 » (EF-25 est P3) ; « Section 8 P1 » (RAGAS, BM25 et cross-encoder sont des bonus) ; « Section 10 P1 » (satellite au choix) | contradiction | Classement C/CP/NC | Annexe simplifiée | La priorité de l'exigence détaillée prime sur la priorité de section | secondaire | aucune |
| D-15 | §4 (producteur : « français ou wolof ») ; EF-33 (français, P1) ; EF-35 (wolof, P2) | ambiguïté | Utilisabilité réelle | — | Français en P1 ; essai wolof documenté en bonus | secondaire | INFO |
| D-16 | §8.1 (Chroma ou Qdrant) ; US23 (idem) ; §10.2 (+ pgvector) | contradiction | Conformité US23 | — | **Chroma** (embarqué, simple) : satisfait §8.1, §10.2 et US23 | secondaire | aucune |
| D-17 | §10.2 (GeoPandas imposé ; PostGIS recommandé) ; carte P2 | ambiguïté | Une technologie imposée inutilisée = non-conformité de la pile | — | GeoPandas pour le contrôle des coordonnées (points dans l'emprise du Sénégal ; cohérence parcelle ↔ département) et un export GeoJSON ; PostGIS : image `postgis/postgis:15` (colonne `geom`), faible coût | secondaire | aucune |
| D-22 | DATA : 1 rendement = 0,000 (OBS00968, PAR0292, Mil 2024, 479 mm, pause 8 j) | point à vérifier | Valeur extrême dans l'apprentissage ; MAPE infinie | Échec de culture réel ; ou erreur de saisie | Conserver, signaler (`rendement_suspect`), tester la sensibilité ; erreur relative agrégée plutôt que MAPE | secondaire | question au PO |
| D-31 | §11.2 (sprint 1 le 16/11) ; aujourd'hui 24/10 ; dépôt déjà commencé | risque | Le burndown et l'historique ne refléteraient pas les sprints | — | Travail d'audit seulement avant le 16/11 ; implémentation tracée dans Jira dès sa création ; antériorité déclarée dans L10 | secondaire | aucune |
| D-34 | L1, L4, L6 et L10 en PDF ; L2 en HTML ou PDF | dépendance | Outil de conversion | pandoc, Quarto, LaTeX ou export depuis un traitement de texte | Rédaction en Markdown versionné, puis conversion (pandoc ou Quarto si installés, sinon export manuel) ; L2 en HTML généré par Python | secondaire | aucune |
| D-35 | ENF-05 (P2) | risque | Streamlit charge déjà environ 1 à 2 Mo de JS | — | Mesurer ; déclarer CP si dépassement | secondaire | INFO |
| D-36 | §11.5 DoR (« en tant que… je veux… ») ; titres du CSV (« US04 — Corriger… ») | incohérence | DoR non respectée telle quelle | — | Reformuler la description de chaque story dans Jira au sprint planning ; ne pas modifier le CSV fourni | secondaire | aucune |
| D-37 | §1 (48 coopératives) ; DATA (59, dont COOP-KAO-04 absente) | incohérence | Agrégats et comptes de démonstration | Données fictives | Utiliser les 59 des données ; signaler l'écart | secondaire | INFO |
| D-38 | §4.1 (PAR0042, COOP-KAO-02, arachide) ; DATA (PAR0042 dans COOP-KAF-04, arachide en 2022 seulement ; COOP-KAO-02 = 4 parcelles) | incohérence | Démonstration et tests | Scénario illustratif | Démonstration rejouée sur une vraie parcelle d'arachide de COOP-KAO-02 | secondaire | INFO |
| D-39 | §6.3 (« pH de 65, pluie de 9 999 mm, NDVI de −9 999, année 20244 ») ; DATA (pH 65, 14,5, 0 et −1 ; pluie 9 999, −50 et 0 ; années 2032 et 1925 ; pas de 20244) | point à vérifier | Règles trop spécifiques aux exemples | — | Règles génériques par domaine, comme dans le code existant | secondaire | INFO |
| D-40 | §10.1 (figure à 12 composants) | limite d'audit | Composants peut-être non listés | — | Vous lisez la figure ; architecture proposée dans `plan_de_developpement.md`, à comparer | secondaire | vérification de votre part |
| D-41 | EF-10, EF-12, H1 ; DATA : maximum NDVI brut en décade 7 pour 1 127 séries sur 1 500, en décade 8 pour 257 | risque scientifique | À d7, « pic » et « date du pic » deviennent « maximum observé jusqu'ici » ; H1 est plus difficile à tester à date partielle | — | Définir explicitement les variables à date partielle ; ajouter « NDVI en d7 » et « pente d5–d7 » ; tester H1 sur les deux versions | important | INFO |
| D-42 | §8.2 (« LangGraph, LlamaIndex ou une boucle écrite à la main, au choix justifié ») ; §10.2 (« LangChain, LangGraph ou LlamaIndex », au choix, à justifier) | ambiguïté | Le §10.2 pourrait être lu comme imposant un framework | Framework obligatoire ; ou boucle à la main autorisée | Boucle écrite à la main, explicitement autorisée par le §8.2 : moins de dépendances et chaque étape reste explicable en soutenance. Justification dans L1 | secondaire | aucune, sauf objection |

## Questions à poser au client (US02, revue du sprint 1)

1. Les agrégats climatiques de saison sont-ils réputés connus à la date de prévision (D-01) ?
2. Peut-on obtenir le dictionnaire de données (D-07) ?
3. Comment lire la cible OS3 : réduction de 25 % de l'erreur de la référence, ou MAPE < 25 % (D-05) ? (D-05 validée par Saliou le 07/11/2026 : lecture (a).)
4. ENF-02 vise-t-elle le premier mot affiché ou la réponse complète (D-28) ? La machine de recette a-t-elle un GPU (D-02) ?
5. Les 5 questions de parcelle font-elles partie des 20 questions de référence (D-33) ?
6. Le rendement nul de PAR0292 en 2024 est-il réel (D-22) ?
7. ~~Composition des protocoles (D-03)~~ : tranchée par l'étudiant le 24/10 (§0).
8. ~~Les doses d'engrais, l'irrigation, l'appui technique et la semence certifiée sont-elles connues à la décade 7 (D-43) ?~~ Confirmé oralement par l'enseignant le 27/10.

---

## D-44 — Réglage des hyperparamètres en US13 (décision de la session de code, 26/10/2026, à valider par Saliou)

1. **Références** : consigne 06 §3.2 (« alpha choisi sur les ensembles de `ensembles_de_reglage`, jamais sur la fin de test du protocole évalué ») ; D-03 ; D-24.
2. **Type** : méthode, la consigne ne fixant pas le schéma exact.
3. **Décision prise (option la plus prudente)** : pour chaque pli évalué, alpha est choisi par **validation croisée interne**. Les plis internes sont ceux de `ensembles_de_reglage(manifeste, P_reglage, j, protocole_evalue)`, avec P_reglage = R pour le protocole R et S pour les autres, **intersectés avec l'apprentissage du pli évalué**. Conséquences :
   - le test évalué n'entre jamais dans le choix d'alpha ;
   - pour D, 2023 est exclue du réglage ;
   - pour ST, le réglage n'utilise que 2022-2023 hors départements testés ;
   - 2025 n'apparaît nulle part (garde-fou `verifier_sans_2025`).
4. **Imputation** : médiane globale de l'apprentissage pour les numériques (engrais), catégorie « inconnu » pour la variété, indicateurs `*_manquant` gardés comme variables. D-24 prévoyait une médiane par culture × année ; la médiane globale est retenue en US13 par simplicité (pipeline scikit-learn standard). À réexaminer si l'engrais pèse lourd dans SHAP (US18).
5. **MLflow** : MLflow 3.17 refuse le stockage par simples fichiers. Les runs vont dans une base SQLite `mlruns/mlflow.db`, avec les artefacts dans `mlruns/artefacts` ; le tout est ignoré par Git.
6. **Preuves** : `src/agroprevision/models/evaluation.py` ; `tests/test_modeles.py::test_reglage_dans_l_apprentissage_jamais_dans_le_test` ; `docs/resultats/US13_reference_ridge.md`.

---

## D-45 — Critère préenregistré pour `decade_max_d7` : variable retirée des modèles (27/10/2026)

1. **Références** : critère préenregistré le 25/10 dans `docs/plan_calendrier_09-11.md` (ligne US14, commit `1900bf4`) ; consigne 07 §4.3.
2. **Règle** : « retirée des modèles si, sur les plis S, son importance SHAP moyenne est inférieure à 2 % du total ET que sa suppression ne dégrade pas le RMSE sur S de plus de 1 % ; sinon conservée. La décision n'utilise jamais 2025. »
3. **Calcul (une seule fois)** : `python scripts/run_lightgbm_quantiles.py --critere`, au commit `076ea97`, avec le manifeste `a01ff80a…2058`. Les 6 plis S sont pris **sans les lignes de 2023** (723 lignes de test au total). Le modèle est LightGBM q50 en configuration « tout », avec hyperparamètres réglés par pli sur des plis internes eux aussi sans 2023. La part SHAP est mesurée sur les lignes test de chaque pli. Résultat complet : `docs/resultats/US14_critere_decade_max.json`.
4. **Les deux nombres** : part SHAP moyenne = **0,0204 %** (seuil 2 % ; nulle dans 5 plis sur 6, 0,12 % dans le pli 6). RMSE avec = 0,28252, RMSE sans = 0,28202, soit une dégradation relative de **−0,18 %** : la suppression améliore légèrement le RMSE (seuil + 1 %).
5. **Décision** : les deux conditions sont remplies, donc **`decade_max_d7` est retirée des modèles pour tous les protocoles**. Elle est déplacée dans `documentaire_hors_modele` de `config/variables_par_date.yaml` : elle reste dans `jeu_d7.csv` (D-01) mais n'entre plus dans aucune configuration. Le test (c) de la consigne 04 est mis à jour en conséquence (`test_ndvi_d7_dans_tout_et_decade_max_d7_retiree_par_d45`).
6. **Conséquence** : US13 (Ridge, 26/10) a été évalué avec `decade_max_d7`. Le Ridge relancé en US14 ne l'a plus, comme LightGBM. La comparaison US14 se fait donc à armes égales.

---

## D-46 — GRU minimal et ablation : non sacrifiables (décision de Saliou, 27/10/2026)

1. **Constat** : `docs/plan_calendrier_09-11.md` disait que le GRU (US15) et l'ablation (US19) étaient « les premières à sacrifier », alors que le modèle séquentiel est P1 et « Obligatoire » (MOD-04, EF-11 : au moins trois familles de modèles) et que l'ablation est P1 (INC-03). Les sacrifier pouvait faire passer la couverture des P1 sous 70 % (CdC §13.3).
2. **Décision** : le GRU minimal (≤ 2 couches, protocoles S et D, sur CPU) et l'ablation ne sont **pas** sacrifiables. On sacrifie en premier les P2/P3 (carte US40, wolof US41, RAGAS US46, dérive US47), puis les bonus. Le calendrier est corrigé en conséquence.

## D-47 — Règle R11 et campagnes 2025 : limite acceptée et documentée (décision de Saliou, 27/10/2026)

1. **Constat (mesure de la session, 27/10)** : la règle de nettoyage R11 complète les attributs constants de parcelle (type de sol, pH, matière organique) à partir d'**une autre campagne de la même parcelle, 2025 comprise**. **55 lignes de 2022-2024** ont un attribut de sol comblé alors que leur parcelle a une campagne en 2025.
2. **Analyse** : c'est formellement de l'information de l'année de test qui entre dans des lignes d'apprentissage. Mais ce sont des constantes de parcelle par construction (0 conflit entre campagnes), sans lien avec le rendement de 2025 : l'effet sur les scores est très probablement nul.
3. **Décision** : acceptée et documentée (limites du rapport L4 et `docs/technique.md`). Le nettoyage n'est **pas** modifié. À revoir seulement s'il reste du temps (option : limiter R11 aux campagnes antérieures ou de la même année).

## D-02 — mise à jour du 27/10/2026 : LLM par API (Gemini) en principal (décision de Saliou)

1. **Décision de Saliou (27/10)** : le LLM principal de l'assistant est un **LLM par API (Gemini)**. Un **petit modèle local** (environ 3 B paramètres, quantifié) est **facultatif et désactivé par défaut** ; il est conservé pour ENF-04 (fonctionnement local sur 16 Go) et comme repli en cas de panne de l'API (§11.7). Elle remplace la décision du 24/10 (« LLM local en principal », §0), dont le texte est conservé pour la traçabilité.
2. **Statut** : **confirmation écrite de l'enseignant en attente**. Elle n'est pas encore reçue ; rien dans ce dépôt ne doit dire le contraire.
3. **ENF-02 (D-28)** : la conformité est jugée sur la **définition la plus stricte** : réponse **complète** en 8 s au plus en médiane (« si possible »). On rapporte honnêtement la **médiane**, le **délai du premier jeton** et le **temps total**. Aucune mesure n'existe encore pour Gemini : aucune conformité n'est déclarée. Les seules mesures existantes sont celles du modèle local sur ce poste (24/10 : qwen2.5 3B ≈ 52 s, llama3.1 8B ≈ 135 s, contexte ≈ 1 600 tokens).
4. **ENF-04** : à mesurer sur le petit modèle local (mémoire maximale et latence) ; tant que ce n'est pas fait, ENF-04 reste non démontrée.
5. **Gemini — à vérifier avant l'intégration** : quotas, prix, conditions d'utilisation et traitement des données envoyées (ENF-08 : aucune donnée nominative vers un tiers). Rien n'est noté ici de mémoire.
6. **Clés (ENF-07)** : aucune clé dans le dépôt. La clé sera lue depuis `.env`, ignoré par Git (`git check-ignore -v .env` → `.gitignore:3:.env`) ; `.env.example` ne contiendra qu'un nom de variable vide.
7. **Conséquences** : le protocole de mesure du §0 (froid/chaud, `scripts/bench_llm.py`) s'applique au modèle local facultatif ; pour l'API, on mesure le premier jeton et le temps total sur le jeu de référence. La règle de choix entre modèles locaux du §0 ne s'applique plus au modèle principal.

## D-48 — Modèle retenu : le GRU, sous condition de SHAP (décision de Saliou, 27/10/2026)

1. **Fait** : la règle préenregistrée (`docs/protocoles/preenregistrement_choix_modele.md`, SHA `fdefa309…fa77`), appliquée mécaniquement en US17, désigne le **GRU**. Son rang moyen du RMSE regroupé sur S, D et ST est de 1,33, contre 1,67 pour LightGBM (`docs/resultats/US17_choix_modele.json`).
2. **Décision** : Saliou confirme le GRU **sous condition** que SHAP soit faisable sur le GRU (US18, consigne 11, étape C). Si le verdict de faisabilité est (b) « hors ligne seulement » ou (c) « infaisable », le modèle retenu **ne change pas automatiquement** : la question revient à Saliou.
3. **Limites écrites** (à reprendre dans le rapport final) :
   - sur S, la marge n'est que de **0,0014 t/ha** (0,2554 contre 0,2568), bien plus petite que l'incertitude ;
   - sous D (année sèche), **LightGBM est nettement meilleur** (0,194 contre 0,220 t/ha) ;
   - le rang moyen **ignore l'ampleur des écarts** ;
   - **Ridge** est exclu faute d'intervalle, alors qu'il est le meilleur sur ST (0,3355) ;
   - les RMSE de Ridge et de LightGBM étaient **connus** quand la règle a été rédigée (seul le RMSE du GRU sur ST ne l'était pas).

## D-49 — Périmètre du GRU : S, D et ST (décision de Saliou, 27/10/2026)

Le GRU est évalué sur **S, D et ST**. ST a été ajouté par la consigne 10 pour la règle de choix. R n'entre pas dans la règle et n'est pas exécuté pour le GRU. Cette décision remplace « GRU sur S et D seulement » (D-46).

## D-50 — Colonne `date_publication` du registre RAG validée (décision de Saliou, 27/10/2026)

La colonne `date_publication` de `docs/rag/registre_sources.csv` est **validée** : COR-02 exige « titre, éditeur, date, URL ». Elle reste vide si le document ne porte aucune date ; `date_acces` est toujours renseignée.

## D-51 — Conception du RAG (propositions de la session de vérification, validées par Saliou, 27/10/2026)

Le détail est dans `docs/rag/conception.md`. **Chaque point est à valider par mesure** : aucun chiffre n'y est établi.
- embedding **local** `multilingual-e5-small` ;
- passages d'environ 300 à 500 mots, avec un petit recouvrement, découpés par section quand c'est possible ;
- citation : titre, page, URL, 3 passages au plus ;
- refus : seuil de similarité réglé sur les 20 questions de référence (jamais sur les 5 questions de la recette) **et** consigne « réponds uniquement avec les passages » ;
- mode hors ligne minimal : petit modèle local (D-02).

## D-52 — Configuration pour T : « tout » (décision de Saliou, 28/10/2026)

L'évaluation unique sur T utilise la configuration **« tout »**, comme le préenregistrement de la règle de choix et celui de l'ablation (§7.6 : aucune décision tirée de l'ablation). Les résultats d'US19, où retirer « parcelle » améliore D et ST, sont une limite écrite dans L4. Ils sont aussi suivis par la variante déclarée en D-55.

## D-53 — GRU confirmé définitivement comme modèle final (décision de Saliou, 28/10/2026)

1. La condition de D-48 est remplie : SHAP est faisable sur le GRU, verdict (a), 0,041 s par explication (`docs/resultats/US18_shap.md`).
2. **Réserves écrites** :
   - l'accord de rang avec LightGBM sur les 21 variables communes n'est que de **0,59** ;
   - l'explication du GRU est une estimation par permutations (stabilité 0,986) ;
   - l'explication **exacte** de LightGBM (TreeExplainer) reste la preuve d'INC-02.

## D-54 — Regroupements dans l'explication servie (décision de Saliou, 28/10/2026)

1. **Présentation seulement** : le modèle et ses entrées ne changent pas.
2. Deux joueurs regroupés dans les « 3 facteurs » servis :
   - **« culture et variété »** : `culture` + `variete` ;
   - **« NDVI de fin de période »** : `ndvi_d7` + `ndvi_seq_d7`.
3. La contribution regroupée est la **somme** des contributions de Shapley des joueurs regroupés. L'additivité est conservée : somme des contributions + base = sortie brute q50. Un test le vérifie.
4. Raison : dans US18, culture et variété ont des contributions corrélées à 0,91, et `ndvi_d7` et `ndvi_seq_d7` sont de signes opposés dans 50 % des prévisions. Les montrer séparés produit des facteurs contradictoires.

## D-55 — Variante « sans parcelle » déclarée avant T (décision de Saliou, 28/10/2026)

L'évaluation unique sur T produira, **dans la même exécution**, un résultat principal (GRU « tout », D-52 et D-53) et un résultat secondaire (GRU « sans parcelle »), avec les deux références. **Aucun choix ne se fait sur T.** La règle est dans `docs/protocoles/preenregistrement_variante_sans_parcelle.md`. Origine : US19, où retirer « parcelle » donne −7,5 % (D) et −8,6 % (ST) pour LightGBM, et −4,5 % (D) pour le GRU. D n'est qu'une seule année sèche (378 lignes) : ce n'est pas une preuve.

## D-56 — Variante « sans parcelle » : même procédure de réglage (décision de Saliou, 28/10/2026)

Réponse à la question 2 du rapport 12. La variante « sans parcelle » est réglée par la **même procédure** que « tout » (réglage interne sur les plis S restreints à l'apprentissage, même grille, même règle de sélection), et **non** avec les mêmes valeurs d'hyperparamètres. Elle a donc obtenu 8 neurones cachés et 1 couche, contre 16 et 1 pour « tout » (`docs/modeles/gru-sans_parcelle-2022-2024-8334c7d.json`).

## D-57 — Paquets désignés pour T (décision de Saliou, 28/10/2026)

Réponse à la question 3 du rapport 12. Paquets désignés pour l'évaluation unique :
- principal : `gru-tout-2022-2024-8334c7d` ;
- secondaire : `gru-sans_parcelle-2022-2024-8334c7d`.

Leurs métadonnées (`docs/modeles/*-8334c7d.json`) sont **à relire juste avant l'évaluation**. Le script les reçoit par `--principal` et `--secondaire`, jamais par un choix automatique.

## D-58 — Marqueur d'évaluation unique en deux temps (décision de Saliou, 28/10/2026)

Réponse à la question 1 du rapport 12. `scripts/evaluer_T_unique.py` écrit `docs/protocoles/T_deja_evalue.txt` à l'état **`commence`** (date, commit, paquets désignés) **avant toute lecture de 2025**, puis à l'état **`termine`** à la fin. Le script refuse de tourner si le fichier existe, quel que soit son état. Après un échec survenu après `commence`, aucune relance sans une décision écrite de Saliou, consignée ici avant la suppression du fichier.

## D-59 — Rôle producteur dans l'API (décision de Saliou, 28/10/2026)

Réponse à la question 1 du rapport 13. Le producteur est **autorisé sur `GET /previsions` pour SES parcelles seulement** et reste **refusé (403) sur la liste par coopérative**. Ses affectations sont **fictives** (comptes de test et de démonstration, D-14). **Limite** : le périmètre vient toujours du compte, relu à chaque requête, et jamais d'un paramètre de la requête ni du jeton. Un jeton ne peut donc pas élargir son périmètre.

## D-60 — Explication par défaut et vitesse (décision de Saliou, 28/10/2026)

Réponse à la question 2 du rapport 13. L'explication **reste dans la réponse par défaut** : EF-20 exige les 3 facteurs. On accélère son calcul **sans changer la méthode** : mêmes permutations, même nombre (`N_PERMUTATIONS`), même graine, mêmes contributions. ENF-01 ne change de statut que sur preuve mesurée.

## D-61 — Corpus RAG : S05 et licences « non trouvées » (décision de Saliou, 28/10/2026)

Réponse à la question 3 du rapport 13.
1. **S05** est gardé comme référence sur les **variétés de maïs**. Son thème est corrigé : il ne contient que le maïs et le riz.
2. Un document dont la licence est « non trouvée » est **admis** : le dépôt est privé et l'usage pédagogique. On note l'éditeur, la date, l'URL et la mention « licence non trouvée ». La question est **posée par écrit à l'enseignant ; réponse en attente**.
3. À contenu égal, on **préfère les documents à licence ouverte**.

## D-62 — Campagne 2025 dans l'API après l'évaluation unique (décision de Saliou, 28/10/2026)

Réponse à la question 4 du rapport 13. Tant que `docs/protocoles/T_deja_evalue.txt` n'est pas à l'état `termine`, l'API répond **422 « scellée »** pour 2025. Après, elle pourra servir 2025 **à titre rétrospectif**, avec la mention « rétrospective ». Ce n'est pas encore implémenté : T n'est pas évalué.

## D-63 — Scrum adapté aux dates réelles (décision de Saliou, 28/10/2026)

Les dates de sprint du CdC (16/11 → 04/12) **ne s'appliquent pas**, car le rendu est avancé au 09/11 (réponse orale de l'enseignant). Le Scrum est adapté aux dates réelles (`docs/plan_calendrier_09-11.md`). **SCR-01 reste à confirmer par écrit** par l'enseignant.

## D-64 — TST-04 repasse en « partiellement conforme » (décision de Saliou, 30/10/2026)

Réponse à la question 1 du rapport 14. Sur le protocole T, les 377 parcelles de 2025 ont toutes déjà des campagnes en apprentissage (D-03). La règle littérale du CdC (§12.2, « aucune parcelle de test ne figure dans l'apprentissage ») n'est donc prouvée que sur S et ST (`tests/test_partitions.py::test_spatial_sans_fuite_de_parcelle_ni_de_departement`). TST-04 est **partiellement conforme**, et la limite est écrite dans L4.

## D-65 — Métadonnée « culture » de chaque passage du corpus (autorisée par Saliou, 29/10/2026)

Chaque passage indexé porte une métadonnée `culture` : une seule valeur (`arachide`, `mil`, `maïs`, `sorgho`, `niébé`) ou `transversal`. **La source de vérité est la colonne `culture` du registre** (`docs/rag/registre_sources.csv`), jamais une déduction du code. Un document qui couvre plusieurs cultures est `transversal` tant que le registre ne dit rien de plus précis. Elle sert au filtre de RAG-03 : un passage `transversal` passe tous les filtres.

## D-66 — Pseudonymisation de la question avant un LLM externe (**VALIDÉE par Saliou le 30/10/2026**)

Avant tout envoi à un LLM externe, les identifiants `PAR\d{4}` de la question sont repérés localement et remplacés par un alias (`PARCELLE_1`, `PARCELLE_2`…). **La correspondance entre alias et identifiant ne quitte jamais le poste.** Le LLM ne voit que l'alias ; l'outil `prevoir_rendement` est exécuté localement avec le vrai identifiant.

## D-67 — Liste fermée des champs renvoyés au LLM après un appel d'outil (**VALIDÉE par Saliou le 30/10/2026**)

Seuls ces champs sont renvoyés au LLM :
- `culture`, `annee`, `date_prevision` ;
- `mediane`, `q10`, `q90` ;
- les trois facteurs : nom lisible, sens et valeur.

**Jamais** `parcelle_id`, `cooperative`, `departement`, latitude, longitude, ni aucun champ non listé. Un champ nouveau n'est pas envoyé tant que la liste n'a pas été modifiée. Liste tenue à jour dans `docs/rag/champs_envoyes.md`.

## D-68 — Le chiffre de rendement vient toujours de l'outil (**VALIDÉE par Saliou le 30/10/2026**)

Exigence LLM-00. La réponse finale est validée localement : **tout nombre présent dans le texte doit figurer dans la sortie de l'outil**, une fois formaté. Sinon, la réponse est remplacée par une **réponse gabarit** remplie localement à partir de la sortie de l'outil. Le LLM sert à comprendre la question et à rédiger autour des chiffres ; il ne produit jamais un chiffre. **Renforcée par D-70** (31/10/2026).

> Note du 31/10/2026 : le rapport 15 donnait encore D-66 à D-68 « proposées », parce que la consigne 15 a été corrigée après son lancement. Saliou les a validées le 30/10/2026.

## D-69 — Contenu récupéré traité comme des données, jamais comme des ordres (VALIDÉE par Saliou le 30/10/2026)

L'agent traite tout contenu récupéré (passages du corpus, sorties d'outils) comme des **données à lire, jamais comme des ordres**. Mise en œuvre :
- consignes système `CONSIGNE_SYSTEME` (`src/agroprevision/rag/chaine.py`) et `CONSIGNE_AGENT` (`src/agroprevision/rag/agent.py`) ;
- passages délimités, balises imitées neutralisées ;
- sorties d'outil annoncées « (DONNÉES) » ;
- outils inconnus et arguments invalides rejetés sans exécution.

**Limite** : la règle réduit le risque d'injection sans l'annuler. Elle est vérifiée par le test du passage piégé (`tests/test_agent.py::test_injection_document_et_question_pieges`), avec un LLM compromis simulé ; elle n'est **pas démontrée en général** pour un vrai LLM (GF-03).

## D-70 — Renforcement de D-68 : gabarit systématique pour les chiffres de rendement (VALIDÉE par Saliou le 31/10/2026)

1. Quand `prevoir_rendement` a été appelé avec succès, la partie chiffrée de la réponse est **toujours** le gabarit local (`gabarit_prevision`).
2. Le texte du LLM n'est conservé, à la suite du gabarit, que s'il ne contient **aucun nombre** : ni chiffre, ni nombre en lettres (un, deux, trois… vingt, trente… cent, mille, demi, quart, dizaine, douzaine…), ni fraction écrite.
3. Sinon, il est écarté et la réponse est le gabarit seul.

Motif : `agent.nombres` ne lit que les chiffres et laissait passer « deux tonnes » (observation 2 du rapport 15).

## D-71 — Données personnelles dans la question libre (VALIDÉE par Saliou le 31/10/2026)

La pseudonymisation par motifs (PAR, OBS, COOP) ne voit ni un nom, ni un village, ni un numéro.
- **En mode Gemini**, une question qui contient un **numéro de téléphone** ou une **adresse e-mail** est **refusée avant tout envoi**, avec un message en français qui explique pourquoi. Formats de numéro visés : sénégalais, +221 ou 00221, 9 chiffres commençant par 7, avec ou sans espaces, points ou tirets.
- Les **noms propres** ne sont pas détectables de façon fiable : l'interface avertira l'utilisateur (US26), et la limite est écrite dans `docs/limites_et_perspectives.md` (« un nom tapé dans une question libre part vers Gemini »).

## D-72 — Articles et quantités dans le commentaire du LLM (VALIDÉE par Saliou le 31/10/2026, appliquée le 01/11/2026, consigne 20)

Affinement de D-70 (la règle du gabarit systématique ne change pas) :
1. « un » et « une » ne comptent comme un nombre que **devant une unité ou une quantité** (tonne, kilo, kilogramme, kg, quintal, sac, hectare, ha, t/ha, pourcent…). Partout ailleurs, ce sont des articles : « une bonne récolte » ne fait plus écarter le commentaire.
2. Le commentaire est écarté s'il contient **une unité de rendement** (tonne, t/ha, kg, kilo, quintal, sac), y compris derrière « quelques », « plusieurs », « beaucoup de » ou « peu de » (« quelques tonnes »). « Plusieurs parcelles » reste admis.
3. Tout le reste de D-70 est inchangé : « deux tonnes », « une tonne et demie », « 1 200 kg », « environ 1,2 » font toujours écarter le commentaire.

Limite (écrite dans `docs/limites_et_perspectives.md`) : une quantité sans unité ni chiffre (« très élevé ») n'est pas détectable ; ce n'est pas un chiffre de rendement.

Motif : la consigne 16 comptait « un/une » comme des nombres, si bien que presque tous les commentaires du LLM étaient écartés (rapport 16).

## D-73 — Refus des suites de 9 chiffres ou plus (VALIDÉE par Saliou le 31/10/2026, appliquée le 01/11/2026, consigne 20)

Complément de D-71 : en mode Gemini, au même point d'entrée unique (avant pseudonymisation, journal et transport), une question est aussi refusée si elle contient **une suite de 9 chiffres ou plus** une fois retirés les espaces, points, tirets et parenthèses. Cela couvre les fixes sénégalais (33…) et les numéros étrangers, que le motif de D-71 ne voyait pas. Un identifiant `PAR`/`OBS` (4 ou 5 chiffres) et un rendement (« 1,2 t/ha ») ne déclenchent jamais le refus. Même message français que D-71 ; le texte refusé n'est jamais journalisé.

Limites : une suite de 9 chiffres qui n'est pas un numéro (référence de lot, par exemple) est refusée aussi ; des nombres séparés seulement par des espaces se collent (« campagnes 2022 2023 2024 » est refusé ; « 2022, 2023 et 2024 » passe). Les identifiants PAR/OBS/COOP et les dates AAAA-MM-JJ sont neutralisés avant le calcul. C'est le choix prudent.

## D-74 — Plus de température imposée au client Gemini (**VALIDÉE par Saliou le 01/11/2026**, proposée à la consigne 19)

- Le client Gemini (`ClientGemini.generer`) **n'envoie plus `temperature`** : le défaut de Google s'applique. Source : page « Gemini 3 developer guide » (lue le 01/11/2026 par la session « vérification »), qui recommande fortement de garder la température à sa valeur par défaut de 1.0 et dit qu'une valeur plus basse peut provoquer un comportement inattendu (boucles, performances dégradées).
- `generationConfig` ne porte plus que `thinkingConfig.thinkingLevel`, et seulement quand un niveau est configuré ; sans niveau, `generationConfig` n'est pas envoyé du tout.
- Niveau de réflexion par défaut : `low`, dans le service Docker `fumee` (`AGRO_GEMINI_REFLEXION`, valeur non secrète, modifiable dans `.env`).
- **Conséquence** : les réponses de Gemini ne sont plus rigoureusement reproductibles d'un appel à l'autre. La reproductibilité de l'**évaluation** repose donc sur l'**enregistrement** des réponses, des prompts envoyés et des jetons (journal et fichiers de résultats), pas sur une graine ni sur la température.
- Le protocole préenregistré des petits modèles locaux (Ollama, `temperature = 0`, plus haut dans ce document) n'est pas modifié : D-74 ne vise que Gemini.
- Ce n'est pas une explication prouvée du délai de la consigne 18 : c'est la piste n° 1 de la consigne 19, à confirmer ou non par la mesure (série 2 du diagnostic).
- **Cause du délai observé : NON prouvée** (état au 01/11/2026). La série 2 (consigne 19) a reçu une erreur HTTP 503 « high demand » de Google en 3,9 s, sans traiter la question. La surcharge du service, la température ou une autre cause restent possibles ; D-74 est validée pour suivre la recommandation de Google, pas parce qu'elle aurait résolu le délai.

## D-75 — Repli automatique vers le mode sans LLM (VALIDÉE par Saliou le 01/11/2026, consigne 20)

- En mode Gemini, une **erreur de disponibilité** (HTTP 503, 500, 504, 429) ou un **dépassement de délai** déclenche **une seule relance**, après une pause nommée (`PAUSE_RELANCE_S`, 8 s par défaut).
- Si la relance échoue aussi pour une raison de disponibilité, l'assistant **bascule vers le mode sans LLM** et **l'affiche** : champ `mode = "sans_llm"`, `raison = "indisponibilite_llm"`, et un bandeau français au début de la réponse (« Mode de secours : le service de génération est momentanément indisponible. Voici les passages trouvés dans les documents. »).
- Question de parcelle sans LLM : si la question contient exactement un identifiant de parcelle, la prévision est demandée directement à l'API avec le jeton de l'utilisateur (droits inchangés) et la réponse est le gabarit local seul, avec le même bandeau. Sinon, un message français dit que le service de génération est nécessaire pour comprendre la question.
- Les **erreurs de configuration** (HTTP 400, 401, 403, 404) ne déclenchent **ni relance ni repli** : elles sont rapportées telles quelles, sans la clé. Un repli silencieux masquerait une clé ou un nom de modèle faux.
- Les scripts de diagnostic et d'essai de fumée **désactivent** la relance et le repli : ils mesurent l'erreur brute.
- **Limite** : le mode de secours ne rend pas une réponse aussi riche ; il garde les passages, les citations et le gabarit chiffré, sans reformulation. La relance ajoute au moins 8 s au temps de réponse quand Google est indisponible.
- **Précisions validées par Saliou le 02/11/2026** (choix de la session de code, consigne 20) : en mode de secours, une question de parcelle doit contenir **un seul identifiant et une seule date au format AAAA-MM-JJ** ; sinon le message « il faut le service de génération » s'affiche. Pour une parcelle, la seconde phrase du bandeau est « Voici la prévision calculée localement, sans commentaire. ».

## D-76 — Modèle principal de l'assistant : `gemini-3.6-flash` (VALIDÉE par Saliou le 02/11/2026, consigne 21)

- Le modèle de l'assistant devient `gemini-3.6-flash` (au lieu de `gemini-3.8-flash`).
- **Motif mesuré** : 4 essais complets sur `gemini-3.8-flash` sans réponse utile (aucune réponse en 30 s le 31/10, aucune en 90 s le 01/11, un 503 « high demand » en 3,9 s le 01/11, aucune en 90 s le 02/11) contre 6 réponses de `gemini-3.6-flash` en 0,9 à 1,4 s au même prompt, avec la même clé, le même conteneur et le même client (`docs/resultats/diagnostic_gemini_serie3.md`). La cause des échecs de 3.8 n'est **pas prouvée**.
- **Conséquence** : l'évaluation des 20 questions de référence et la démonstration se font sur `gemini-3.6-flash`. Si le modèle change, l'évaluation est à refaire.
- Saliou modifie lui-même la ligne `AGRO_GEMINI_MODELE` de son `.env` (jamais lu par la session de code). Le nom figure dans `.env.example`, sans clé.

## D-77 — Stratégie de quota du palier gratuit (VALIDÉE par Saliou le 02/11/2026, consigne 21)

Limite lue dans l'erreur 429 de Google (02/11/2026) : **5 requêtes par minute et par modèle** sur le palier gratuit (`GenerateRequestsPerMinutePerProjectPerModel-FreeTier`).
- **(a)** Sur un 429, si le délai demandé par Google (`retryDelay` du corps, par exemple « 54s ») dépasse la pause de relance (8 s), **pas de relance** : repli immédiat vers le mode sans LLM. Si `retryDelay` est absent ou illisible, D-75 s'applique (une relance).
- **(b)** **Limiteur local** : au plus **4 appels par minute et par modèle** ; l'appel suivant attend la place libre (horloge et pause injectables pour les tests). Les scripts de mesure le respectent aussi.
- **(c)** Délai de lecture de l'assistant ramené à **25 s** (`DELAI_LECTURE_ASSISTANT_S`) ; une réponse normale prend 1 à 3 s. Les scripts de mesure gardent leurs propres délais (90 s).
- **Limite** : une question de parcelle coûte au moins 2 appels ; la démonstration doit donc rester sous environ **2 questions de parcelle par minute**, sinon l'utilisateur attend le limiteur (jusqu'à environ 60 s).

## D-78 — Erreur de connexion = indisponibilité (VALIDÉE par Saliou le 02/11/2026, consigne 21)

Une **erreur de connexion** (pas de réseau, résolution de nom impossible, connexion refusée ou coupée) est traitée comme une erreur de disponibilité : une relance après la pause, puis mode de secours, comme 503 et délai dépassé. Les erreurs de configuration (400, 401, 403, 404) restent ni relancées ni masquées.

## D-79 — Poursuite sans confirmation écrite de l'enseignant pour D-02 (décision de Saliou le 02/11/2026, consigne 21)

- L'enseignant n'a pas pu être joint ; Saliou décide de poursuivre avec l'API Gemini comme LLM principal, **sans confirmation écrite**, sur la base de LLM-01 (« un seul LLM, local ou par API »).
- **Risque accepté et écrit tel quel** : si l'enseignant attendait un LLM local, le choix devra être défendu à l'oral. ENF-04 (LLM local sur 16 Go) n'est **pas couvert**.

## D-80 — Évaluation de référence figée en « v1 » (VALIDÉE par Saliou le 02/11/2026, consigne 22)

- Entre le début et la fin de la série `eval-v1`, rien ne change dans la recherche ni dans la génération : modèle d'embedding, k, découpage, filtre de culture, index (132 passages, empreinte `249a3389…22e`) et prompts. Les 20 questions ne changent pas non plus (Q11 corrigée et commitée **avant** la série).
- Toute amélioration ultérieure est évaluée sur les mêmes 20 questions et présentée comme **optimiste** : les questions ont servi à la mesure.

## D-81 — Exclusion des passages de S12 illisibles à plus de 10 % (VALIDÉE par Saliou le 02/11/2026, consigne 22)

- Un passage est exclu de l'index si plus de 10 % de ses caractères sont dans des mots illisibles (`corpus.part_illisible`, `PART_ILLISIBLE_MAX = 0.10`, consigne 21) : 8 passages de S12, l'index passe de 140 à 132 passages.
- **Limite, écrite telle quelle** : le seuil a été choisi **après** avoir vu les mesures. Il conserve le passage de Q08 (S12-021, 9,1 % illisible). À 5 %, 17 passages seraient exclus, dont celui de Q08. 15 passages conservés contiennent encore des fragments illisibles (de 0,6 % à 9,7 %).

## D-82 — D-70 conservée pour la démonstration (VALIDÉE par Saliou le 02/11/2026, consigne 22)

- Le gabarit local reste systématique après une prévision ; le commentaire du LLM est écarté dès qu'il contient un nombre (D-70, affinée par D-72).
- **Conséquence** : l'assistant « parle » peu sur les parcelles. En série 4, le commentaire de F4 recopiait exactement les chiffres de l'outil et a été écarté.
- **Perspective, pas un choix actuel** : une règle moins stricte accepterait un commentaire dont tous les nombres figurent dans la sortie de l'outil.

## D-83 — Seuil de refus gardé à 0,80 (VALIDÉE par Saliou le 03/11/2026, consigne 23)

- `SEUIL_PROVISOIRE` reste à **0,80**.
- La procédure écrite d'avance (`docs/rag/procedure_reglage_seuil.md`), appliquée une fois sur `eval-v1`, donnait **0,83** (`docs/resultats/reglage_seuil_eval-v1.md`, règle n° 2). **Ce seuil n'est pas appliqué.** C'est un écart avec la procédure, écrit tel quel.
- **Motifs** :
  - marge de 0,0003 sur Q14, une question légitime : une variation minime de l'index le ferait refuser ;
  - le seuil ne sépare que Q11, que le LLM refuse déjà ;
  - un faux refus (une question légitime sans réponse) coûte plus qu'un refus par le LLM.
- **Règle d'or respectée** (« réglé une seule fois ») : le réglage a été **calculé une fois**, et sa non-application est une décision documentée de Saliou. Aucun autre calcul n'est fait.

## D-84 — Cache local des réponses (VALIDÉE par Saliou le 03/11/2026, consigne 23)

- **Clé** : empreinte SHA-256 de la question normalisée (casse, espaces), de la culture du filtre, des identifiants des passages retenus, de la version du prompt, du nom du modèle et de l'empreinte de l'index. Si l'un change, le cache ne répond pas.
- **Contenu** : réponse finale affichée, citations, modèle, date UTC ; rien d'autre. Stockage local `artefacts/cache_reponses/` (ignoré par Git).
- **N'entrent que** les réponses de la chaîne documentaire obtenues d'un vrai LLM sans erreur. **Jamais** : mode de secours, refus dû à une erreur (429, 503, délai), question refusée par D-71 ou D-73, réponse de l'agent sur une parcelle.
- **Confidentialité** : seules des questions déjà passées par D-71 et D-73 ; le texte stocké est la forme pseudonymisée (alias).
- **Honnêteté** : une réponse tirée du cache porte le mode `cache` ; l'interface (US26) devra afficher « réponse mémorisée ». Le texte n'est pas modifié.
- Les scripts de mesure n'utilisent jamais le cache.

## D-85 — Chaîne de modèles de relais (VALIDÉE par Saliou le 03/11/2026, consigne 23)

- Variable optionnelle `AGRO_GEMINI_MODELES_RELAIS` (liste séparée par des virgules ; vide par défaut : comportement inchangé).
- Après un 429 « par jour » (D-86), ou après l'échec de disponibilité du modèle principal (relance unique de D-75), la chaîne essaie **une fois** chaque modèle de la liste, dans l'ordre, puis le mode sans LLM. Les erreurs de configuration (400 à 404) d'un modèle de relais sont rapportées, jamais masquées. Le limiteur (D-77) compte par modèle.
- La réponse porte le nom du modèle qui a répondu et un champ « modèle de relais » à vrai.
- **Limite** : les réponses d'un modèle de relais **n'ont pas été évaluées** sur les 20 questions de référence. Le rapport et l'interface doivent le dire.

## D-86 — Quota par jour (VALIDÉE par Saliou le 03/11/2026, consigne 23)

Une erreur 429 dont le corps parle d'un quota « par jour » (« PerDay » ou « per day ») n'est **ni relancée ni attendue** : passage immédiat au modèle suivant de la chaîne de relais (D-85), puis au mode sans LLM.

## D-87 — Échec de connexion pendant une série (VALIDÉE par Saliou le 04/11/2026, consigne 23)

Une série réelle (évaluation des questions de référence, diagnostic, fumée) **s'arrête au premier échec de connexion** au LLM (`ConnectError` et autres erreurs de réseau de D-78) : pas d'autre question posée, reprise possible avec `--reprendre` après un nouvel ordre. Un **test TCP** vers `generativelanguage.googleapis.com:443`, sans requête HTTP, précède chaque série (`sortie_possible`). Les échecs de connexion sont **comptés à part** dans les mesures, jamais dans la médiane, le p95 ou le maximum des temps. Origine : reprise de `eval-v1` du 04/11, où le poste avait rebasculé sur une autre connexion pendant les appels (Q19 et Q20 en `ConnectError` après 80 s chacune, rien reçu par Google).

## D-88 — Tout chiffre du tableau de bord vient de l'API (PROPOSÉE le 04/11/2026, consigne 24, à valider par Saliou)

- Critère d'EF-21 (« pas de calcul local ») : l'interface ne calcule **aucun** chiffre. Elle ne fait que de la mise en forme : arrondi à l'affichage, unités, libellés français, tri et filtre des lignes reçues. Les réponses de l'assistant (chaîne RAG et agent, D-89) suivent leurs propres règles : un chiffre de parcelle vient de l'outil de prévision, qui appelle l'API avec le jeton de l'utilisateur (D-70).
- **Points d'accès ajoutés** (mêmes jetons JWT, mêmes rôles et même périmètre que `/previsions`, relus dans les comptes à chaque requête, D-59) :

| Point d'accès | Rôles | Périmètre | Contenu |
|---|---|---|---|
| `GET /cooperatives/{cooperative}/previsions?date=AAAA-MM-JJ` | technicien, responsable de coopérative, data scientist, administrateur (producteur : 403, comme les listes) | la coopérative doit être dans le périmètre du compte | pour **chaque** parcelle de la coopérative à la campagne de la date : culture, surface, q10/q50/q90 calibrés ; une parcelle sans prévision possible (« trop tôt », série inexploitable, entrée hors schéma) est listée avec sa raison, jamais omise |
| `GET /parcelles/{parcelle_id}/ndvi?date=AAAA-MM-JJ` | les rôles de `/previsions` | producteur : ses parcelles ; autres rôles : par coopérative | NDVI de la parcelle aux décades observées à la date, **jamais au-delà de la décade 7** ; courbe moyenne des parcelles de la même culture et de la même campagne, chacune tronquée de la même façon, avec le nombre de parcelles par décade |
| `GET /performance` | tout compte authentifié | aucune donnée de parcelle | métriques par modèle, protocole (S, D, R, ST) et culture, lues dans `docs/resultats/US16_comparaison.csv` ; T jamais servi (D-90) |

- Même règle de campagne que `/previsions` : 2025 refusée (422), campagne absente refusée, « trop tôt » avant la décade 7.
- **Courbe moyenne et confidentialité** : la moyenne porte sur toutes les coopératives, mais c'est un agrégat ; une décade n'a de moyenne que si **au moins 5 parcelles** y contribuent (`NDVI_MOYENNE_MIN_PARCELLES`), pour qu'aucune parcelle d'autrui ne se lise dans la moyenne. Option prudente appliquée en attendant la décision de Saliou.

## D-89 — Un seul service « interface » (PROPOSÉE le 04/11/2026, consigne 24, à valider par Saliou)

- Un seul service Streamlit, `interface` (profil Compose « interface »), à plusieurs pages : Assistant, Parcelles, Courbe NDVI, Performance.
- C'est **le seul service de l'interface qui reçoit la clé Gemini**, comme `fumee` pour les essais. Les pages de données n'en ont pas besoin et ne la lisent jamais : elles n'appellent que l'API, avec le jeton de l'utilisateur.
- **Limite écrite** : l'assistant et les pages de données tournent dans le **même processus**. Une page de données pourrait donc techniquement lire la variable d'environnement ; seul le code (et sa revue) l'empêche. Le service n'a ni la clé JWT ni le fichier des comptes : il s'authentifie auprès de l'API comme n'importe quel client.
- La chaîne RAG (recherche locale e5-small, index Chroma) tourne dans ce service ; l'outil de prévision de l'agent appelle l'API (D-70).

## D-90 — Page « Performance » : S, D, R, ST depuis les fichiers de résultats, jamais T (PROPOSÉE le 04/11/2026, consigne 24, à valider par Saliou)

- La page affiche les métriques déjà produites et versionnées : `docs/resultats/US16_comparaison.csv` (tableau comparatif US16, qui reprend US13 à US15). Les lignes T (statut « scellé jusqu'à l'évaluation finale ») et les lignes « non évalué » ne sont jamais servies.
- Chaque valeur est renvoyée avec sa source : fichier, empreinte SHA-256 du fichier, date de modification du fichier (UTC) et origine indiquée dans le fichier (« recalculé (US16) », « US15 (réutilisé) »).
- **Écart possible avec MLflow** : MLflow (`mlruns/mlflow.db`) garde les métriques de chaque exécution, y compris d'anciennes exécutions remplacées depuis ; le fichier de résultats ne garde que la dernière. Contrôle : `scripts/controle_performance_mlflow.py` compare chaque valeur affichée à la dernière exécution MLflow de même modèle, protocole et configuration, et écrit combien sont identiques, lesquelles diffèrent (arrondi ou vrai écart) et lesquelles n'ont pas d'équivalent dans MLflow (consigne 24, étape F).

## D-91 — Recherche « v2 » : passages de 150 à 250 mots (REJETÉE par Saliou le 05/11/2026 ; proposée en consigne 25, validée puis rejetée après la correction de la mesure et la relecture de eval-v2)

- **Rejet du 05/11/2026 (consigne 27)**, raisons : (1) la métrique corrigée donne **14 sur 16** et non 15 (règle de eval-v1 : tous les documents attendus) ; (2) dans la série réelle eval-v2 relue par Saliou, **Q01 et Q16, exactes en v1, deviennent des refus** ; (3) **Q20 recule** côté recherche (S11 sort des 3 premiers) ; (4) le gain net est modeste : 13 exactes, 2 partielles, 4 non en v2 (Q12 sans réponse) contre 13 / 2 / 5 en v1, avec Q08, Q13, Q14 (non → partielle) et Q19 en gain ; (5) sur les 6 questions de contrôle, 3 (C03, C04, C06) partagent un passage avec une question de référence. **Option A de Saliou** : la démonstration et le rapport reposent sur le système v1 (mesuré et relu) ; `AGRO_RECHERCHE_VERSION` vaut `v1` par défaut ; la v2 reste un essai documenté et testé, non retenu. Le **« nettoyage seul »** (option C : retirer les mots illisibles, 14 sur 16 hors ligne sans perdre Q20) **reste une piste non testée en réel**. Les corrections de l'agent (format d'identifiant, sources citées, droits) sont conservées : elles ne dépendent pas de l'index.

Historique de la proposition (conservé tel quel) :


- **Changement retenu** : découpage des documents en passages de **150 à 250 mots** (300 à 500 en v1), recouvrement inchangé (50 mots). Rien d'autre ne change : mêmes 20 questions, même seuil (0,80, D-83), même modèle d'embedding, même exclusion des passages illisibles à plus de 10 % (D-81), même k (3).
- **Pourquoi celui-là** : sur les 16 questions de corpus, il atteint seul le meilleur score mesuré (15 sur 16, contre 13 en v1) ; les trois changements ensemble (nettoyage des mots illisibles, passages courts, titre en tête) n'obtiennent pas mieux (15 sur 16). C'est le plus petit changement, et il ne touche pas D-81. Les deux autres restent codés (`sans_mots_illisibles`, `titre_en_tete`), désactivés.
- **Mesure optimiste** : les trois questions Q08, Q13 et Q17 ont servi à choisir. Sur 6 questions de contrôle nouvelles (validées par Saliou le 05/11/2026), le score passe de 4 à 5 sur 6.
- **CORRECTION du 05/11/2026 (consigne 26), après la validation** : la mesure qui a servi à choisir comptait une question réussie dès qu'UN document attendu était retrouvé, alors que eval-v1 exige TOUS les documents attendus. Avec la règle de eval-v1 : v1 13 sur 16 ; (a) nettoyage 14 ; **(b) passages courts 14 (gagne Q08 et Q13, PERD Q20)** ; (c) titre 13 ; a + b + c 14. (b) n'est donc plus « le meilleur score sans régression » : (a) atteint le même score sans régression. La série réelle eval-v2 confirme la perte de S11 pour Q20. **D-91 reste appliquée (décision de Saliou) ; le choix est à reconfirmer par Saliou** (question du rapport 26).
- **Contrôle moins indépendant qu'il n'y paraît** (consigne 26) : sur les 6 questions de contrôle, 3 (C03, C04, C06) partagent un passage avec une question de référence (Q13, Q13, Q18). Vérifié dans `docs/resultats/recherche_v2_mesures.json` : en v2, C04 et C06 retrouvent exactement les mêmes passages que Q13 et Q18 (S06 p. 3-4 ; S10 p. 1 à 3) ; C03 retrouve le passage voisin (S06 p. 4-5), qui recouvre le précédent de 50 mots. Le gain mesuré sur le contrôle (C04) ne compte donc pas comme une preuve indépendante.
- Index reconstruit : 284 passages (132 en v1), 22 exclus comme illisibles (8 en v1) ; empreinte `249a3389…22e` → `c0a9a30e…979a` : le cache ne répond plus aux questions déjà posées (voulu).
- `eval-v1` reste la mesure de la v1 (D-80) ; aucune série réelle n'a été refaite sur la v2.
- Détail : `docs/rag/recherche_v2_plan.md`, `docs/resultats/recherche_v2.md`, `docs/resultats/recherche_v2_mesures.md`.

## D-92 — Expiration du cache des réponses (VALIDÉE par Saliou le 05/11/2026, confirmée le même jour en consigne 27 ; proposée en consigne 25)

- Une réponse mémorisée (D-84) n'est plus servie au-delà d'une **durée de validité** : `AGRO_CACHE_DUREE_JOURS` jours, **7 par défaut** ; une valeur absente, illisible ou non positive vaut 7. Au-delà, le cache ne répond plus, la question est reposée au LLM et la nouvelle réponse remplace l'ancienne (avec sa nouvelle date). Une entrée sans date lisible n'est jamais servie.
- L'interface continue d'afficher la date de la réponse d'origine (« Réponse mémorisée : réponse d'origine du … »).
- **Limite écrite** : la durée est arbitraire ; 7 jours est un choix de prudence (une semaine de démonstration et de répétitions), pas une mesure. Une réponse sur « cette année » peut encore être servie jusqu'à 7 jours après sa date.

## D-93 — Décisions de Saliou du 06/11/2026 sur la matrice (VALIDÉES, consigne 32)

- **Conformes** : ENF-09, GF-04, ENF-07 ; ENF-01 avec réserves (poste cible = PC de Saliou, Docker, 8 cœurs, sans réseau ; p95 de 204 à 273 ms sur 3 tours de 500 requêtes ; marge faible, à remesurer sur la machine de l'école si possible) ; SCR-12 avec note (calendrier réel plus court) ; ENF-08 et GF-02 avec limite écrite (un nom propre tapé librement n'est pas détectable).
- **Non cochées** : EF-23 (pas de découpage par année), MOD-04 (GRU non évalué sur R, D-49), STK-04 (MAPIE absent du code), STK-02 (GeoPandas absent du code), TST-04 (règle littérale non tenue sous T, D-03), RAG-06, EF-30 et EVA-01 (« exacte » n'est pas « fidèle aux sources » ; EVA-01 et EF-30 : 65 % contre 85 % demandés).
- **MET-06** : estimateur retenu, la moyenne ((q10+q50+q90)/3 ou Ridge) ; somme des médianes en variante de sensibilité. Reste partiel (manque R, ST et T).
- **RAG-01** : date absente des PDF de S05, S08, S09, S10 : « non disponible dans le document » dans le registre.
- **Gel du code** : samedi 07/11 au soir ; rédaction dimanche 08/11 ; PowerPoint lundi matin ; répétition lundi après-midi ; rendu mardi 10/11.
