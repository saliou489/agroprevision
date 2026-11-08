# Consigne 17 — essai de fumée Gemini : premier appel réel sur 5 questions de test

> Écrite par la session « vérification » le 31/10/2026. **À lancer seulement APRÈS la fin de la consigne 16** (rapport 16 écrit et commité). Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : le `git commit` ne suit QUE le code de sortie du contrôle Docker (chaînage direct avec `&&`) ; manifeste identique ; 2025 (T) scellé et non lu ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR**.
Branche : `AGRO-38-US25-essai-gemini` à partir de la branche de la consigne 16 (vérifie son nom avec `git branch`, c'est celle de HEAD). Commits `AGRO-38 US25:` pour le script et les questions, `AGRO-37 US24:` pour la chaîne, `AGRO-35 US21:` pour la matrice.

**Le premier appel réel n'a lieu QUE si Saliou l'autorise explicitement dans le message de lancement de cette consigne** (il l'écrit lui-même dans la session, par exemple « Je t'autorise à lancer l'essai de fumée réel, une seule fois »). S'il ne l'a pas fait : écris le script et ses tests avec le faux transport, ne fais AUCUN appel réseau vers Google, dis-le dans le rapport, et arrête-toi.

**La clé (ENF-07)** : Saliou a mis `AGRO_GEMINI_CLE` et `AGRO_GEMINI_MODELE` dans son `.env` (ignoré par Git). Tu ne lis, n'affiches, ne copies et ne journalises JAMAIS la valeur de la clé. Tu peux seulement vérifier sa PRÉSENCE (par exemple « la variable est définie : oui/non », sans valeur). Le modèle choisi par Saliou est `gemini-3.8-flash` (nom public, tu peux l'écrire dans le rapport). Fais passer ces deux variables au conteneur par le mécanisme existant de Docker Compose, sans jamais les écrire dans un fichier suivi par Git ni dans une commande qui apparaîtrait dans l'historique de l'interpréteur. Si le conteneur ne peut pas sortir vers `generativelanguage.googleapis.com`, dis-le tel quel et arrête-toi : ne contourne pas.

## 1. Étape A — les 5 questions de TEST
Crée `docs/rag/questions_fumee.csv` (5 lignes, colonnes : id, type, question, attendu_court). **Ce ne sont PAS les 20 questions de référence** : ne les écris pas, ne règle RIEN sur le seuil de refus à partir de cet essai, et ne copie aucune question de `docs/rag/questions_reference.csv`.
- 2 questions agronomiques dont la réponse figure dans un passage du corpus ; ouvre le document correspondant, vérifie que le passage existe vraiment (document, page) avant d'écrire la question, et note la page attendue ;
- 2 questions sur une parcelle (type « Quel rendement prévoir pour la parcelle PARxxxx à la décade 7 ? »). Utilise des parcelles et des campagnes de **2022 à 2024 uniquement**, jamais 2025. Les identifiants réels restent LOCAUX : l'alias seul part vers Google (D-66) ;
- 1 question hors corpus (par exemple sur un sujet sans rapport) : l'assistant doit refuser.

## 2. Étape B — le script `scripts/essai_fumee_gemini.py`
1. **Garde-fous** : exige le drapeau `--appel-reel-confirme-par-saliou` ; sans lui, il s'arrête avant tout réseau avec un message. Vérifie la présence des deux variables sans les afficher.
2. **Budget d'appels** : au plus **12 appels HTTP au total** pour tout l'essai. **Aucune relance automatique en boucle.** À la première réponse non-200 (clé refusée, format refusé, limite de débit 429, modèle introuvable), il s'ARRÊTE, enregistre le code HTTP et le message d'erreur de Google (sans la clé, sans les en-têtes d'authentification) et rend la main.
3. **Une seule correction autorisée** : si l'échec est une erreur de FORMAT de requête dont le message nomme explicitement le champ fautif (par exemple `system_instruction` / `systemInstruction`), tu peux corriger le code selon la documentation officielle (pas de devinette), écrire la correction dans le rapport, et refaire l'essai UNE fois. Au deuxième échec : stop.
4. Il passe les 5 questions par le même chemin que l'assistant réel : chaîne RAG pour les questions de corpus, agent pour les questions de parcelle (avec le vrai jeton de l'utilisateur de test et le paquet désigné), pseudonymisation, liste fermée, gabarit et refus ; rien de contourné.
5. Il mesure, pour chaque question : le **temps total** (début de la requête → réponse complète) avec une horloge monotone ; les compteurs de jetons si Google les renvoie (`usageMetadata`) ; le nombre d'appels HTTP.
6. Il écrit le journal des prompts réellement envoyés dans `artefacts/essai_fumee/` (ignoré par Git), clé exclue.
7. Il vérifie AUTOMATIQUEMENT et écrit oui/non pour chaque question : réponse en français ; au plus 3 citations, chacune pointant un passage réellement retrouvé ; pour la question hors corpus : refus ; pour les questions de parcelle : le chiffre du rendement est celui du gabarit (D-70), aucun identifiant réel, aucun mot du type coopérative / département ne figure dans le prompt envoyé (relecture du journal), l'alias est restauré localement dans la réponse affichée ; aucune trace de la clé dans le journal, les erreurs et le rapport.
8. Tests (faux transport) : le drapeau est exigé ; l'arrêt à la première erreur ; le plafond de 12 appels ; la correction unique ; la clé absente des erreurs. Couverture du script ≥ 98 %.
Commits `AGRO-38 US25: questions de fumée` puis `AGRO-38 US25: script d'essai de fumée`.

## 3. Étape C — exécution réelle (seulement si Saliou l'a autorisée dans le message de lancement)
1. Après le contrôle Docker vert et le commit, lance le script UNE fois, dans le conteneur, avec le drapeau.
2. Mets les sorties réelles dans `docs/resultats/essai_fumee_gemini.md` : pour chaque question, la réponse affichée à l'utilisateur, les citations, le temps total, les jetons, le résultat des vérifications automatiques. Les identifiants de parcelle apparaissent sous leur alias dans ce fichier commité.
3. Si Google a renvoyé une limite de débit (429), recopie les valeurs que Google donne dans le message ; ne cherche aucun chiffre ailleurs.
4. Note HONNÊTEMENT ce qui n'est pas mesuré : le délai du premier jeton (il faut l'envoi progressif, non implémenté), la mesure « à froid » et « à chaud » (un seul passage ici), le jugement de qualité des réponses (réservé à Saliou et aux 20 questions).
Commit `AGRO-38 US25: résultats de l'essai de fumée`.

## 4. Étape D — matrice, calendrier, Jira
Matrice selon les preuves réelles. **Ne coche conforme aucune exigence EF-30 à EF-33, EVA-01 à EVA-05, LLM-01, LLM-02, ENF-02, ENF-08** sur la seule foi de cet essai (5 questions) : écris ce qu'il prouve (le format est accepté, le circuit fonctionne) et ce qu'il ne prouve pas. Calendrier mis à jour. Liste des statuts Jira à changer pour Saliou.

## 5. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : ce que Google a effectivement reçu (relis le journal et dis s'il y a quoi que ce soit de nominatif) ; une réponse qui contredit son passage cité ; un chiffre qui n'est pas celui du gabarit ; une réponse non française ; la limite de débit réelle et ce qu'elle implique pour les 20 questions et pour la démonstration devant le jury ; le coût en temps de la pseudonymisation et du journal.

## 6. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -10`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_17.md`, puis arrête-toi.
