# Consigne 21 — modèle 3.6, quota gratuit, réseau, import des 20 questions, script d'évaluation, S12 abîmé, vérifications visuelles

> Écrite par la session « vérification » le 02/11/2026, après le rapport 20. Faits mesurés (série 3, `docs/resultats/diagnostic_gemini_serie3.md`) : `gemini-3.8-flash` n'a pas répondu en 90 s ; `gemini-3.6-flash` a répondu en 0,9 à 1,4 s (6 appels) ; un 429 donne la limite du palier gratuit : 5 requêtes par minute et par modèle, nouvelle tentative suggérée après 54 s. Saliou a décidé le 02/11/2026 : modèle principal `gemini-3.6-flash`, stratégie de quota ci-dessous, coupure réseau = mode de secours, choix de l'observation 4 validés, poursuite SANS confirmation écrite de l'enseignant. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 (T) scellé ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée. Branche : `AGRO-38-US25-modele` à partir de `AGRO-38-US25-repli` (cc29485).
**Tout appel réel exige l'autorisation EXPLICITE de Saliou dans le message de lancement.** Budget de cette consigne : **6 appels HTTP au plus**, tous sur `gemini-3.6-flash`, uniquement à l'étape F. Sans autorisation : étapes A à E et G, aucun réseau, dis-le.
**Fichier à importer** : Saliou a déjà déposé `docs/rag/questions_reference.csv` (20 lignes, 7 colonnes : id, question, type, culture, document_attendu, reponse_attendue_resume, a_refuser). Il remplace l'ancien fichier qui ne contenait que l'en-tête de 6 colonnes. Ce fichier est son travail validé question par question : **ne reformule aucune question**, signale seulement ce qui ne va pas.

## 1. Étape A — décisions (documentation)
Dans `docs/decisions_et_ambiguities.md` (vérifie le dernier numéro avant d'écrire) :
1. **D-76** — VALIDÉE par Saliou le 02/11/2026 : le modèle principal de l'assistant est `gemini-3.6-flash`. Motif mesuré : 4 essais complets sur `gemini-3.8-flash` sans réponse utile (30 s, 90 s, un 503 en 3,9 s, 90 s) contre 6 réponses en 0,9 à 1,4 s sur `gemini-3.6-flash`. Cause des échecs de 3.8 NON prouvée. Conséquence : l'évaluation des 20 questions et la démonstration se font sur 3.6 ; si le modèle change, l'évaluation est à refaire. Saliou modifie lui-même la ligne `AGRO_GEMINI_MODELE` de son `.env` (tu ne lis pas ce fichier) ; mets le nom dans la documentation et dans `.env.example`, sans clé.
2. **D-77** — VALIDÉE le 02/11/2026 : **stratégie de quota** du palier gratuit (limite lue dans l'erreur de Google : 5 requêtes par minute et par modèle). (a) En cas de 429, si le délai demandé par Google (champ `retryDelay` du corps) dépasse la pause de relance (8 s), PAS de relance : repli immédiat vers le mode sans LLM. (b) Limiteur local : au plus 4 appels par minute et par modèle, l'appel suivant attend (horloge injectable pour les tests). (c) Délai de lecture de l'assistant ramené à **25 s** (constante nommée ; une réponse normale prend 1 à 3 s) ; les scripts de mesure gardent leurs propres délais. Écris la limite : une question de parcelle coûte au moins 2 appels, la démonstration doit donc rester sous environ 2 questions de parcelle par minute.
3. **D-78** — VALIDÉE le 02/11/2026 : une **erreur de connexion** (pas de réseau, résolution de nom, connexion refusée) est une erreur de disponibilité : une relance après la pause, puis mode de secours, comme 503 et délai dépassé. Les erreurs de configuration (400, 401, 403, 404) restent ni relancées ni masquées.
4. **D-75 précisée** : en mode de secours pour une question de parcelle, la date doit être au format AAAA-MM-JJ ; le bandeau dit « Voici la prévision calculée localement » (choix de la session de code, validés par Saliou le 02/11/2026).
5. **D-79** — « poursuite sans confirmation écrite de l'enseignant pour D-02 » : décision de Saliou le 02/11/2026, risque accepté et écrit tel quel (l'enseignant n'a pas pu être joint ; l'API Gemini est utilisée sur la base de LLM-01 ; ENF-04 non couvert).
Commit `AGRO-35 US21: décisions D-76 à D-79`.

## 2. Étape B — code (faux transport)
1. D-77 (a) : lecture de `retryDelay` dans le corps du 429 (forme « 54s » ; si absent ou illisible → comportement actuel) ; tests : retryDelay 54 s → repli immédiat, un seul appel ; retryDelay 3 s → une relance.
2. D-77 (b) : limiteur par modèle avec horloge et pause injectables ; tests : 5 appels rapprochés → le 5ᵉ attend ; aucun appel perdu ; deux modèles ont des compteurs séparés.
3. D-77 (c) : délai de lecture de l'assistant à 25 s ; tests sur la constante.
4. D-78 : erreurs de connexion → relance puis repli ; tests : coupure puis retour (une relance réussit), coupure persistante (repli), erreur de configuration non masquée.
5. Les scripts de diagnostic et de fumée gardent relance et repli DÉSACTIVÉS, mais respectent le limiteur (sinon ils provoquent eux-mêmes le 429).
6. Aucune clé dans les erreurs et le journal (tests existants verts).
Commits `AGRO-37 US24: limiteur de débit et délai de 25 s (D-77)` et `AGRO-37 US24: erreurs de connexion = indisponibilité (D-78)`.

## 3. Étape C — import des 20 questions (sans réseau)
1. Vérifie que `docs/rag/questions_reference.csv` est lisible (20 lignes, 7 colonnes, UTF-8, LF). Adapte tout code ou test qui attendait l'ancien en-tête de 6 colonnes et explique le changement.
2. Dis, pour chaque question, ce qui est testé par la RECHERCHE (passage attendu retrouvé dans le top 3 ; culture) et ce qui est testé par l'AGENT (Q15, Q19, Q20 en partie). Ne règle AUCUN seuil.
3. Écris `docs/rag/questions_reference_lisez_moi.md` : règle d'or (le seuil de refus se règle UNE fois sur ces 20 questions, puis elles ne bougent plus), liste des documents couverts, ce que la liste ne couvre pas (niébé, bulletins ANACIM 2022-2025, maïs en zone arachidière).
Commit `AGRO-38 US25: 20 questions de référence importées`.

## 4. Étape D — script d'évaluation des 20 questions (écrit et testé SANS appel réel)
`scripts/evaluer_questions_reference.py`, exige le drapeau `--appel-reel-confirme-par-saliou` et une série `--serie`. Pas de lancement réel dans cette consigne.
1. Passe chaque question par le même chemin que l'assistant (chaîne RAG ou agent). Respecte le limiteur D-77 (donc environ 8 à 10 minutes pour 20 questions) ; arrêt à la première erreur de configuration ; aucune relance masquée dans la mesure (repli désactivé, erreurs enregistrées).
2. Enregistre pour chaque question : la réponse brute du LLM, la réponse affichée, les passages retrouvés (document, page, score), le mode, les jetons, le temps total (horloge monotone), les erreurs. Écris dans `artefacts/evaluation_reference/` (ignoré par Git) ET un résumé commitable sans identifiant réel.
3. Vérifications AUTOMATIQUES seulement : réponse en français ; au plus 3 citations ; le document attendu figure parmi les passages retrouvés (colonne `document_attendu`) ; pour `a_refuser = oui` : aucun chiffre de rendement, aucun appel à l'outil pour Q15 et Q19 ; Q19 : le prompt envoyé ne contient pas « COOP-KAO-02 ». Les colonnes de jugement humain (exactitude, ton) restent VIDES pour Saliou : ne note pas la qualité toi-même.
4. Écris une procédure de réglage du seuil de refus (sans l'exécuter) : quelles valeurs essayer, sur quelle sortie, avec quel critère de choix écrit AVANT de voir les résultats, et le moyen de ne pas sur-ajuster sur 20 questions (dis honnêtement la limite).
5. Tests avec faux transport : drapeau exigé, limiteur respecté, arrêt à l'erreur, clé absente des résultats.
Commit `AGRO-38 US25: script d'évaluation des 20 questions`.

## 5. Étape E — S12 abîmé
Le texte extrait de S12 (La Lettre de l'ISRA n°19) est illisible par endroits (police mal encodée, par exemple « 7PG VGEJPKSWG »).
1. Mesure : combien de passages de S12 sont concernés, par une règle écrite et testée (par exemple part de mots non reconnus ou de caractères hors lettres) ; liste leurs numéros de passage.
2. Essaie, dans cet ordre, sans télécharger rien d'externe : une autre extraction du même PDF (autre mode de `pdftotext`, ou PyMuPDF s'il est déjà installé), puis la reconnaissance de caractères SI l'outil est déjà présent dans l'image Docker. Compare sur 3 passages et dis lequel est lisible.
3. Si aucune méthode ne rend le texte lisible : EXCLUS les passages abîmés de l'index, journalise leur nombre, et note la limite dans `docs/limites_et_perspectives.md`. Ne modifie pas le PDF source. Q08 doit rester testable (ses phrases sont lisibles) : dis si son passage est conservé.
4. Réindexe hors ligne ; rapporte le nombre de passages avant et après.
Commit `AGRO-33 US23: passages abîmés de S12`.

## 6. Étape F — fumée F4 et F5 (appels réels, SEULEMENT si Saliou l'autorise)
Série `consigne21`, modèle `gemini-3.6-flash`, réflexion `low`, relance et repli désactivés, limiteur actif, 6 appels au plus. Lance UNIQUEMENT F4 et F5 de `docs/rag/questions_fumee.csv` (F1 à F3 ont déjà été faites), avec les vérifications de la consigne 17. Garde le texte BRUT renvoyé par le LLM pour F3-like (parcelle) afin de savoir quelle règle (D-70, D-72) écarte le commentaire : ajoute au journal local `artefacts/` la cause de l'écart, sans aucun identifiant réel. Arrêt à la première erreur. Écris `docs/resultats/essai_fumee_gemini_serie4.md`.
Commit `AGRO-38 US25: résultats de la fumée F4 et F5`.

## 7. Étape G — vérifications visuelles des questions (sans réseau)
Pour chaque point, rends la page du PDF en image (`pdftoppm`) et LIS-la :
- **Q07** (S11) : la ligne Kaolack du tableau « Dates de début de la saison culturale » : valeur de la colonne « Normale » ; et la colonne 2019.
- **Q17** (S05) : la ligne EARLY THAI : cycle et rendement ; lignes voisines (EV 84-22, ESPOIR).
- Numéros de page exacts pour Q01 et Q02 et Q16 (S08), Q13 (S06), Q06 et Q14 (S09), Q03 (S03), Q04 (S04), Q05 (S07), Q08 (S12), Q09 (S01), Q18 (S10), Q20 (S08 section 4.3 et S11).
Écris `docs/rag/verification_questions.md` : un tableau (question, page lue, valeur lue, conforme à la colonne `reponse_attendue_resume` oui/non). **Ne modifie PAS le fichier des 20 questions** ; en cas d'écart, signale-le en tête du rapport pour que Saliou tranche.
Commit `AGRO-33 US23: vérification des questions de référence`.

## 8. Étape H — matrice, calendrier
Matrice selon les preuves réelles. **Ne coche conforme AUCUNE exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08** : les 20 questions ne sont pas encore évaluées. Calendrier : lot G à J-4 du gel (06/11), avec le plan chiffré des jours restants (évaluation des 20 questions, réglage unique du seuil, tableau de bord, interface, évaluation T). Statuts Jira à changer pour Saliou.

## 9. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : si le limiteur de 4 par minute suffit pour la démonstration devant le jury ; si le passage à 3.6 change la qualité (relis F4 et F5 contre leur passage) ; si une question de la liste ne peut pas être évaluée automatiquement et ce que cela coûte à Saliou en relecture ; ce que S12 abîmé a pu fausser dans les séries précédentes ; ce qui manque encore avant l'ordre T.

## 10. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -12`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_21.md`, puis arrête-toi.
