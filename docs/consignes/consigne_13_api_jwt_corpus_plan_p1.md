# Consigne 13 — marqueur « commencé », API FastAPI avec JWT et rôles, corpus RAG (documents réels), plan des P1 restants

> Écrite par la session « vérification » le 28/10/2026, après le rapport 12 et les réponses de Saliou. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : le `git commit` ne suit QUE le code de sortie du contrôle Docker (chaînage direct avec `&&`) ; manifeste identique ; 2025 (T) scellé et non lu ; pas de fuite ; **aucune PR**. **Seuls pushs autorisés (ordre explicite de Saliou, 28/10/2026) : ceux de l'étape P0 et de l'étape finale ; aucun autre.** Branche de travail : `AGRO-35-US21-api` à partir de `AGRO-35-US21-chaine-prevision`. Si Docker est arrêté, relance Docker Desktop (tu l'as déjà fait) ; ne commite jamais sans contrôle vert.

## P0. Étape préalable — push des 2 branches de travail (AUTORISATION EXPLICITE DE SALIOU, le 28/10/2026)
Avant de créer la nouvelle branche : `git push -u origin AGRO-32-US18-shap` puis `git push -u origin AGRO-35-US21-chaine-prevision` (jamais `--force`). Puis `git fetch origin` et, pour chacune, `git log origin/<branche>..<branche> --oneline` (doit être vide). Montre les sorties réelles. Aucune PR. Si un push est refusé, arrête-toi et montre l'erreur, sans contourner.

## 1. Étape A — marqueur d'évaluation unique « commencé » (réponse de Saliou à ta question 1)
Dans `scripts/evaluer_T_unique.py` : écris `docs/protocoles/T_deja_evalue.txt` avec l'état `commence` (date, paquets désignés, commit) AVANT toute lecture de 2025, puis l'état `termine` à la fin ; refuse dans les deux cas si le fichier existe déjà. En cas d'échec après le début, le script ne se relance pas : la relance exige une décision écrite de Saliou (le fichier le dit). Mets à jour les tests (refus si `commence`, refus si `termine`, marqueur écrit avant la lecture : vérifie-le par un faux lecteur de données). Ne lance JAMAIS ce script. Documente aussi les décisions de Saliou du 28/10 dans `docs/decisions_et_ambiguities.md` : variante « sans parcelle » = même procédure de réglage (et non les mêmes valeurs) ; paquets désignés pour T = `gru-tout-2022-2024-8334c7d` (principal) et `gru-sans_parcelle-2022-2024-8334c7d` (secondaire), à relire juste avant l'évaluation. Commit `AGRO-35 US21: marqueur d'évaluation unique en deux temps`.

## 2. Étape B — API (EF-20, ENF-06, ENF-07, ENF-08)
Relis d'abord les exigences exactes dans `docs/matrice_conformite.csv` et leurs sources (`docs/sources/`) : endpoints demandés, rôles, authentification, délais. **N'invente ni rôle ni endpoint** : si le CdC est ambigu, prends l'option la plus simple conforme à la lettre et pose la question dans le rapport.
Implémente `src/agroprevision/api/` (FastAPI) sur la chaîne `prevision.py` :
- **Endpoints** : ceux du CdC (au minimum : prévision d'une parcelle à d7 avec explication regroupée et sortie calibrée ; santé de l'API). Entrées validées par le schéma existant (champs inconnus refusés, 422 explicite).
- **Authentification JWT** avec rôles conformes au CdC ; clé de signature lue dans une **variable d'environnement** (ENF-07), jamais dans le dépôt ; expiration courte ; mots de passe hachés ; comptes de test FICTIFS dans un fichier de graines de test (jamais un vrai mot de passe). Sans clé configurée, l'API refuse de démarrer avec un message clair.
- **Modèle** : le paquet est désigné explicitement par une variable d'environnement (par ex. `AGRO_PAQUET`), sans choix par ordre alphabétique ni « dernier » ; sans paquet, l'API répond 503 avec un message clair.
- **Confidentialité (ENF-08)** : le fond de 100 lignes d'apprentissage stocké dans le paquet ne sort JAMAIS par l'API (ni en réponse, ni en erreur, ni dans les journaux). Les journaux ne contiennent aucune donnée nominative de parcelle ou de coopérative. Ajoute un test qui parcourt récursivement toutes les réponses (succès et erreurs) à la recherche de valeurs du fond.
- **Honnêteté de la sortie** : la réponse dit que l'explication porte sur q50 brut et non sur l'intervalle calibré, et donne la version du modèle.
- **Temps (ENF-02, partie prévision)** : mesure la médiane et le 90e centile sur au moins 100 requêtes locales (prévision seule, puis avec explication). Ce n'est PAS la mesure de l'assistant : ne change pas le statut d'ENF-02.
- **Tests** (client de test FastAPI) : accès sans jeton refusé (401) ; rôle insuffisant refusé (403) ; jeton expiré refusé ; entrées hors schéma refusées (422) ; sorties triées et ≥ 0 ; aucun contenu du fond dans les réponses ; refus de démarrer sans clé ; 503 sans paquet. Couverture ≥ 98 %.
- **Docker** : si c'est simple, un service `api` dans `docker-compose.yml` (profil séparé) et la commande de démarrage dans le README, avec la mention de la variable d'environnement de la clé. Sinon, dis-le dans le rapport.
Commits `AGRO-35 US21: ...` en plusieurs étapes (schéma et authentification, endpoints, tests, Docker).

## 3. Étape C — corpus RAG : documents réels (COR-01, COR-02) — TÉLÉCHARGEMENT AUTORISÉ PAR SALIOU (28/10) POUR CES URL SEULEMENT
Le dépôt est PRIVÉ ; Saliou veut commiter les documents dans `docs/rag/corpus/` pour que l'installation chez l'enseignant fonctionne sans réseau. Télécharge **uniquement** les URL ci-dessous. Pour chacun : vérifie que c'est bien un PDF lisible, note la taille et le SHA-256 ; si un téléchargement échoue, note l'erreur et passe au suivant, sans chercher d'autre source ni de miroir. Remplis `docs/rag/registre_sources.csv` avec les valeurs ci-dessous telles quelles (« non trouvée » pour une licence non trouvée, ne la devine pas) et `statut = admis`. Si le contenu d'un document diffère de ce qui est décrit, mets `a_verifier` et dis-le.

| id | titre | éditeur / date | licence | langue | thème | URL |
|---|---|---|---|---|---|---|
| S01 | Mise à l'échelle des techniques agroécologiques dans les filières mil-arachide et maraîchage (Bassin arachidier et Niayes) | PNUD et FAO (programme SCALA), 2025 | CC BY-NC-SA 3.0 IGO | fr | mil, arachide, agroécologie | https://climatepromise.undp.org/sites/default/files/2025-07/Mise%20a%CC%80%20l%E2%80%99e%CC%81chelle%20des%20techniques%20agroe%CC%81cologiques%20dans%20les%20filie%CC%80res%20mil-arachide%20et%20marai%CC%82chage.pdf |
| S02 | Paquets d'intrants agricoles du Sénégal, v1.1 | IFDC et CORAF, date non indiquée | non trouvée | fr | mil, niébé, variétés, semis, engrais | https://hub.ifdc.org/bitstreams/fd7e6a75-c906-4009-aa44-2a0ba0458552/download |
| S03 | Optimisation du NPK et urée basée sur les informations climatiques pour accroître la production du sorgho en zones soudano-sahéliennes du Sénégal (Ganyo et al.) | Journal of Applied Biosciences 131, 30/11/2018 | non trouvée | fr | sorgho, fertilisation | https://core.ac.uk/download/478448858.pdf |
| S04 | Détermination de la dose optimale d'engrais minéral 15-15-15 sur cinq variétés de maïs doux au Sénégal (Diallo et al.) | European Scientific Journal 12(27), sept. 2016 | non trouvée | fr | maïs doux, fertilisation | https://core.ac.uk/download/236407608.pdf |
| S05 | Catalogue ouest africain des espèces et variétés végétales | non indiqués dans l'extrait lu | non trouvée | fr | variétés (maïs, sorgho, mil, niébé, arachide) | https://www.fao.org/4/i0062f/i0062f02.pdf |
| S06 | Rapport sur le sorgho au Sénégal (document historique de 1967) | IRAT, 1967 | licence Cirad, accès libre | fr | sorgho | https://agritrop.cirad.fr/396490/1/ID396490.pdf |
| S07 | Increasing Millet Planting Density with Appropriate Fertilizer to Enhance Productivity and System Resilience in Senegal (Faye et al.) | MDPI, Sustainability 15(5):4093, 23/02/2023 | CC BY (selon la page) | en | mil, densité, engrais | https://mdpi.com/2071-1050/15/5/4093 (page de l'article : récupère le PDF depuis cette page si c'est possible sans contourner de protection ; sinon `a_verifier`) |
| S08 | Fiche technique : itinéraire technique de l'arachide | IFDC (programme ACMA2), date non indiquée | non trouvée | fr | arachide | https://ifdc.org/wp-content/uploads/2019/07/FICHE-TECHNIQUE-2-ITINERAIRE-TECHNIQUE-DE-L%E2%80%99ARACHIDE-GROUNDNUT-TECHNICAL-ITINERARY.pdf |
| S09 | Fiche technique : produire de la semence certifiée d'arachide | IFDC (ACMA2), date non indiquée | non trouvée | fr | arachide, semences | https://ifdc.org/wp-content/uploads/2019/07/FICHE-TECHNIQUE-3-COMMENT-PRODUIRE-DE-LA-SEMENCE-D%E2%80%99ARACHIDE-ARACHIS-HYPOGAEA-L.-DE-QUALITE-ET-A-HAUT-RENDEMENT.pdf |
| S10 | Fiche technique : variété de mil ISMI 9507 | CORAF-MITA, date non indiquée | non trouvée | fr | mil | https://mita.coraf.org/assets/files/fiches/Mita--milismi9507.pdf |
| S11 | Bulletin agrométéorologique décadaire, 1re décade de juin 2020 | GTP / AGRHYMET / ANACIM, 2020 | non trouvée | fr | pluies, semis | https://www.anacim.sn/IMG/pdf/bulletin_dec1_juin-2.pdf |
| S12 | La Lettre de l'ISRA n°19 | ISRA, octobre 2022 | non trouvée | fr | arachide (peu de détail) | https://isra.sn/wp-content/uploads/2022/08/93928-ISRA-brochures-210x297mm-BAT.pdf |

Ajoute à `docs/rag/README.md` : le corpus compte 12 documents sur environ 30 visés ; il manque un document local sur le maïs en zone arachidière, le niébé local et des bulletins ANACIM récents (2022-2025) ; trois bulletins ANACIM de 2023 sont repérés mais NON ouverts (`bulletin_dec2_juin_2023.pdf`, `bulletin_dec3_juillet_2023.pdf`, `rapport_annuel_gtp_2023.pdf` sur anacim.sn) : ne les télécharge pas dans cette consigne. N'écris AUCUNE question de référence : elles seront rédigées à partir de passages réellement lus (étape suivante, avec Saliou). Commit `AGRO-23 US20: corpus de 12 documents réels et registre`.

## 4. Étape D — plan des P1 restants
Depuis la matrice, calcule les P1 non conformes, groupés par famille (STK, SCR, L, TST, REC, ROL, DEC, REP, EF, RAG, LLM, AGT, EVA, GF, INC, ENF…), avec pour chacune : statut, preuve manquante, estimation d'effort (S/M/L, marquée « estimation »), dépendances, et un jour proposé entre le 29/10 et le 06/11 (gel du code) marqué « PROPOSITION ». Fichier `docs/plan_p1_restant.md`. Précise le nombre de P1 conformes aujourd'hui, le seuil d'environ 101, ce qui est réaliste avant le 06/11 et ce qui ne l'est pas, sans optimisme de façade. Commit séparé `AGRO-43 US30: plan des P1 restants`.

## 5. Étape E — matrice, calendrier, Jira
Matrice (générateur) selon les preuves réelles ; ligne P1 du calendrier ; liste des statuts Jira à changer pour Saliou.

## 6. Esprit critique
« Observations et questions » : 5 points au plus, les plus graves d'abord (constat avec fichier/ligne, pourquoi, option recommandée). Cherche en particulier : un chemin par lequel le fond, un jeton ou une donnée nominative pourrait fuiter ; une faille d'authentification ; une incohérence entre le CdC et l'API ; un téléchargement dont le contenu ne correspond pas à son registre ; le réalisme du plan P1.

## 7. Fin
**Dernier push autorisé (ordre explicite de Saliou, 28/10)** : une fois le contrôle complet vert et le rapport commité, `git push -u origin AGRO-35-US21-api`, puis `git fetch origin` et `git log origin/AGRO-35-US21-api..AGRO-35-US21-api --oneline` (vide). Aucun autre push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture), rapport `docs/consignes/rapport_consigne_13.md`, puis arrête-toi.
