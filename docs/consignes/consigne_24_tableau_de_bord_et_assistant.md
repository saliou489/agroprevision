# Consigne 24 — tableau de bord (US22) et interface de l'assistant (US26)

> Écrite par la session « vérification » le 04/11/2026, après le rapport 23. À lancer SEULEMENT quand la consigne 23 (reprise des appels réels D et E) est terminée et son rapport relu. Gel du développement : **06/11**. Rendu : **10/11** (CLAUDE.md dit encore 09/11 : corrige-le, voir étape A). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.
> Exigences visées (P1) : EF-21, EF-22, EF-23, EF-34, ENF-14 ; en appui : ENF-13 (service dans `docker compose`), ARC-01, STK-11. Hors périmètre sauf temps de reste : carte (EF-24), export CSV (EF-25), scénario (EF-16), voix (EF-37).

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé (aucun écran ne l'affiche, aucune campagne 2025 proposée) ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé Gemini n'est jamais lue ni affichée.
Branche : `AGRO-36-US22-tableau-de-bord` à partir de `AGRO-38-US25-cache` (vérifie le dernier commit avec `git log`).
**Aucun appel réel à Gemini dans cette consigne** (tout est testé avec faux LLM et faux transport). Si Saliou l'autorise dans le message de lancement : au plus 3 appels pour contrôler à la main l'écran de l'assistant, sur `gemini-3.6-flash`, dits dans le rapport.
**Tests sans réseau.** Docker a déjà perdu le réseau une fois (voir rapport 23) ; aucun test ne doit en dépendre.
**Ports.** L'ancien projet `project_hospital` de Saliou occupe les ports hôte 8000 et 8501 (`docker ps`). Les ports de nos services viennent de variables avec des valeurs par défaut qui n'entrent PAS en collision (API : garde la variable existante `AGRO_API_PORT` ; tableau de bord : `AGRO_INTERFACE_PORT`, défaut 8511). Écris-le dans le README.

## 1. Étape A — décisions et fichiers permanents (documentation)
Dans `docs/decisions_et_ambiguities.md` (vérifie le dernier numéro ; D-87 sera pris par la consigne 23, arrêt sur échec de connexion) :
1. **D-88** — PROPOSÉE : tout chiffre affiché par le tableau de bord vient de l'API (critère d'EF-21 : « pas de calcul local »). Écris les points d'accès ajoutés (étape B) et leurs droits : un compte ne voit que sa coopérative.
2. **D-89** — PROPOSÉE : un seul service « interface » (Streamlit, plusieurs pages : parcelles, courbe NDVI, performance, assistant). Il est LE SEUL service de l'interface à recevoir la clé Gemini (comme `fumee`) ; le tableau de bord ne la reçoit jamais pour ses pages de données. Limite écrite : l'assistant et les pages de données tournent dans le même processus.
3. **D-90** — PROPOSÉE : la page « performance des modèles » affiche les protocoles S, D, R, ST depuis les fichiers de résultats déjà produits (`docs/resultats/US1x_*.csv`), jamais T. Écris l'écart possible avec MLflow et comment il est contrôlé (étape F).
Mets `CLAUDE.md` et `docs/plan_calendrier_09-11.md` à jour : rendu **10/11/2026**, gel 06/11. Commit `AGRO-35 US21: décisions D-88 à D-90 et date de rendu`.

## 2. Étape B — points d'accès de l'API (sans réseau, faux transport)
Dans `src/agroprevision/api/` (mêmes jetons, mêmes droits que `/previsions`), documentés dans OpenAPI, testés (200/401/403/404/422) :
1. `GET /cooperatives/{cooperative}/previsions?date=AAAA-MM-JJ` : pour toutes les parcelles de la coopérative, q10/q50/q90 calibrés et culture. Même règle de campagne que `/previsions` (2025 refusée, « trop tôt » avant d7). Une parcelle sans prévision possible est listée avec une raison, pas omise en silence.
2. `GET /parcelles/{parcelle_id}/ndvi?date=` : la courbe NDVI de la parcelle ARRÊTÉE à la date (jamais de point après d7 pour la campagne : pas de fuite) ET la courbe moyenne des parcelles de la même culture pour la même campagne, tronquée à la même date ; le nombre de parcelles de la moyenne est renvoyé. Test : aucun point au-delà de la date.
3. `GET /performance` : métriques par culture et par protocole (S, D, R, ST) lues dans les fichiers de résultats ; T absent ; la source (fichier, date) est renvoyée avec chaque valeur.
Commit `AGRO-35 US21: points d'accès parcelles, NDVI et performance`.

## 3. Étape C — socle de l'interface (sans réseau)
1. Logique testable dans `src/agroprevision/interface/` (client de l'API avec jeton, formatage des libellés français, états : chargement, erreur, vide) ; pages minces dans `dashboard/` (Streamlit). Couverture ≥ 98 % sur `src/` ; pages testées avec `streamlit.testing.v1.AppTest` (au moins un test par page).
2. Connexion : formulaire identifiant / mot de passe vers `/auth/jeton` ; comptes de démonstration du fichier existant ; **aucun mot de passe ni jeton dans le dépôt, le journal, un message d'erreur ou une capture** ; jeton gardé en mémoire de session seulement.
3. Dépendances : vérifie si `streamlit` (et la bibliothèque de graphiques choisie) figurent dans `requirements.lock` ; sinon ajoute-les selon la procédure du projet, dis la taille de l'image avant/après. Choisis UNE bibliothèque de graphiques et dis pourquoi.
4. Toute erreur de l'API s'affiche en français, sans trace technique ; l'interface ne plante pas quand l'API est arrêtée (message + bouton « réessayer »).
Commit `AGRO-36 US22: socle de l'interface et connexion`.

## 4. Étape D — page « Assistant » (EF-34, US26) — À FAIRE EN PREMIER, c'est le cœur de la démonstration
1. Zone de question, historique de la session, réponses avec **sources** (document, pages) sous chaque réponse. Appelle la chaîne et l'agent existants (`repondre`, agent), le jeton de l'utilisateur pour l'outil de prévision (droits inchangés).
2. **Honnêteté visible**, jamais par la seule couleur (texte explicite) :
   - mode de secours : bandeau en tête « Mode de secours : … » (texte de D-75) ;
   - réponse du cache : « Réponse mémorisée » + date de la réponse d'origine ;
   - modèle de relais : « Réponse d'un modèle de relais (nom du modèle), non évalué sur les 20 questions » (D-85) ;
   - refus (D-71, D-73, refus du LLM, refus de forme) : message distinct d'une panne ;
   - chiffre de parcelle : « calculé par le modèle de prévision (gabarit) », avec l'intervalle q10-q90.
3. Compteur discret « appels réels cette session » (faits / permis par le limiteur) pour que Saliou voie le quota pendant la démonstration. Interrupteur « Forcer le mode de secours (répétition) » : affiche le bandeau, n'envoie rien à Google.
4. Le texte de la question n'est jamais écrit dans le journal en clair ; l'empreinte de l'index est fournie au cache (obligatoire depuis la consigne 23).
5. Tests (faux LLM) : un test par état d'honnêteté ci-dessus ; secours après deux 503 ; cache à la seconde question identique sans appel ; relais ; refus D-73 ; question de parcelle d'un autre producteur refusée ; clé absente des pages et des erreurs.
Commit `AGRO-39 US26: page assistant avec états d'honnêteté`.

## 5. Étape E — page « Parcelles » (EF-21)
Liste filtrable (coopérative selon les droits, culture, campagne, date) avec prévision médiane et intervalle q10-q90, depuis `/cooperatives/{c}/previsions`. Colonnes en français (« Rendement prévu (t/ha) », « Intervalle probable »), jamais `q10`, `q50`, `parcelle_id`. Tri. Aucune campagne 2025. Tests : filtres, droits, parcelle sans prévision. Commit `AGRO-36 US22: page parcelles`.

## 6. Étape F — pages « Courbe NDVI » (EF-22) et « Performance » (EF-23)
1. NDVI : courbe de la parcelle choisie et courbe moyenne de sa culture sur la même campagne, arrêtées à la date ; légende française ; nombre de parcelles de la moyenne affiché ; test sur une parcelle réelle des données propres.
2. Performance : tableau par culture et protocole, avec la source de chaque valeur. **Contrôle D-90** : compare les valeurs affichées à celles de MLflow (dossier `mlruns`) pour les modèles qui y figurent ; écris dans le rapport combien de valeurs sont identiques et lesquelles diffèrent (arrondi ou vrai écart). Si MLflow n'a pas ces valeurs, dis-le, ne l'invente pas.
Commits `AGRO-36 US22: courbe NDVI` et `AGRO-36 US22: page performance`.

## 7. Étape G — empaquetage, libellés, démonstration (sans réseau)
1. `docker-compose.yml` : service `interface` (profil « interface »), la clé Gemini passée à lui seul (comme `fumee`), healthcheck, ports par variables (étape 0). Essai : `docker compose --profile api --profile interface up -d`, la page d'accueil répond (test local sans Google), puis arrêt propre. README : commande, ports, « reste sur une connexion où Docker sort vers Internet » + le test TCP du rapport 23.
2. ENF-14 : écris `docs/livrables/revue_libelles.md` : liste de TOUS les libellés affichés, avec la colonne « nom brut évité ». Aucun nom de colonne brut visible.
3. `docs/demo/plan_demonstration.md` : ajoute le contrôle du réseau de Docker la veille et le jour J, le choix de la connexion, et le parcours de démonstration (ordre des écrans).
4. `docs/livrables/L8_captures_a_faire.md` : liste des captures que SALIOU prendra (une par écran et par état d'honnêteté), avec la question à poser ; demande-lui dans « Questions » si les identifiants de parcelle affichés peuvent apparaître tels quels dans un rapport.
Commits `AGRO-36 US22: service interface dans docker compose`, `AGRO-36 US22: revue des libellés`, `AGRO-38 US25: plan de démonstration mis à jour`.

## 8. Étape H — matrice, calendrier
Matrice selon les preuves réelles : EF-21, EF-22, EF-23, ENF-14 peuvent passer « conforme » si le test et la preuve existent ; EF-34 « partiellement conforme, captures en attente de Saliou ». **Ne coche conforme AUCUNE exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08** (la relecture de Saliou sera consignée par la session « vérification » dans une consigne séparée). Calendrier : état à J-2 du gel, reste (évaluation T, rapport, PowerPoint, v2 de la recherche). Statuts Jira à changer pour Saliou (AGRO-36, AGRO-39).
Si le temps manque : termine chaque page COMPLÈTE avant de commencer la suivante ; coupe d'abord dans l'ordre F2, F1, E ; dis dans le rapport ce qui n'est pas fait. Une page à moitié faite n'est pas commitée.

## 9. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : un écran qui afficherait un chiffre non issu de l'API ; un état d'honnêteté qu'un producteur pourrait ne pas voir ; ce que coûte au quota une démonstration de 10 minutes avec les pages ; la différence entre les valeurs de la page performance et MLflow ; ce qui, dans l'interface, laisserait voir 2025 ou un identifiant réel.

## 10. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_24.md`, puis arrête-toi.
