# Consigne 18 — diagnostic du délai Gemini (réflexion, délai, appel minimal), puis reprise de l'essai de fumée

> Écrite par la session « vérification » le 01/11/2026, après le rapport 17. Le premier appel réel (question F1, environ 1 670 mots avec 3 passages) n'a reçu aucune réponse en 30,6 s ; la connexion TCP avait réussi. La cause est INCONNUE. Cette consigne la cherche par paliers, sans rien deviner. Lis `CLAUDE.md`, puis cette consigne. Sorties réelles dans le rapport. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : commit seulement sur le code de sortie du contrôle Docker ; manifeste identique ; 2025 scellé ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; la clé n'est jamais lue ni affichée (présence seulement). Branche : `AGRO-38-US25-diagnostic-gemini` à partir de `AGRO-38-US25-essai-gemini` (f0d9134).
**Tout appel réel exige l'autorisation EXPLICITE de Saliou dans le message de lancement** (par exemple « Je t'autorise le diagnostic réel de la consigne 18, 12 appels au plus »). Sans elle : écris le code et les tests avec le faux transport, ne fais aucun appel réseau vers Google, dis-le, et arrête-toi.
**Budget : 12 appels HTTP au total pour toute la consigne**, diagnostic compris. Arrêt à la première réponse non-200 ou au premier dépassement de délai, sauf indication contraire ci-dessous. Aucune relance automatique.

## 1. Hypothèse à tester (documentation officielle, lue par la session « vérification » le 01/11)
Page « Gemini thinking » : les modèles Gemini réfléchissent par défaut (« dynamic thinking ») ; pour `gemini-3.8-flash` la page indique un niveau par défaut `"medium"`, les valeurs `"low"`, `"medium"`, `"high"` sont acceptées et `"minimal"` renvoie une ERREUR sur ce modèle ; le champ REST est `generationConfig.thinkingConfig.thinkingLevel` ; `"low"` « minimise la latence et le coût » ; il ne faut pas réduire `max_output_tokens` pour gagner du temps (réponse tronquée ou vide, jetons de réflexion quand même facturés).
**Ce n'est qu'une HYPOTHÈSE** : un délai de 30 s avec un niveau de réflexion moyen est plausible, mais rien ne le prouve. Elle se teste, elle ne s'affirme pas.

## 2. Étape A — le client (sans réseau)
1. Rends le **délai de lecture configurable** (constante nommée, défaut 90 s pour la lecture, 10 s pour la connexion), au lieu des 30 s codés en dur ; garde la structure du faux transport.
2. Ajoute au corps de la requête `generationConfig.thinkingConfig.thinkingLevel`, lu dans `AGRO_GEMINI_REFLEXION` (valeurs acceptées par le code : `low`, `medium`, `high` ; **refuse `minimal`** avec un message clair, d'après la documentation ; pas de valeur par défaut cachée : si la variable est absente, le champ n'est pas envoyé et le comportement est celui de Google). Pour le diagnostic, Saliou n'a PAS à modifier son `.env` : le script reçoit le niveau par argument de ligne de commande.
3. Lis dans la réponse `usageMetadata` : jetons d'entrée, de sortie ET de réflexion s'ils sont fournis (nomme exactement les champs renvoyés par Google, sans les supposer) ; enregistre-les.
4. Tests (faux transport) : le corps contient `thinkingLevel` quand demandé et ne le contient pas sinon ; `minimal` refusé ; le délai configuré est transmis ; les compteurs sont lus ; toujours aucune clé dans les erreurs et le journal.
Commit `AGRO-37 US24: délai et niveau de réflexion configurables`.

## 3. Étape B — le diagnostic par paliers (`scripts/diagnostic_gemini.py`)
Exige un drapeau d'autorisation comme le script de fumée. **Chaque palier n'a lieu que si le précédent a réussi.**
- **Palier 1 — appel minimal.** Aucune question du jeu, aucun passage, aucune donnée : l'instruction fixe seule et une demande triviale de réponse en un mot. Niveau de réflexion `low`, délai de lecture 60 s. Enregistre : code HTTP, temps total, jetons. *Si ce palier dépasse 60 s ou échoue : STOP.* Le problème ne vient alors ni du prompt ni de F1 : note les trois pistes sans en privilégier une (réseau de l'hôte ou du conteneur, clé ou projet, modèle ou quota) et propose à Saliou de tester la clé et le modèle dans Google AI Studio.
- **Palier 2 — question F1 complète**, même chemin que l'assistant (3 passages, alias, journal), niveau `low`, délai 90 s. Enregistre les mêmes mesures.
- **Palier 3 — même question, niveau `medium`** (le défaut supposé), délai 90 s, SEULEMENT si le palier 2 a réussi. Cela mesure la différence de temps entre `low` et `medium` sur la même question. Un seul appel par niveau : une mesure isolée n'est pas une médiane ; dis-le.
- **Palier 4 — reprise de l'essai de fumée** (les 5 questions de `docs/rag/questions_fumee.csv`, niveau `low`, délai 90 s, vérifications automatiques de la consigne 17) SEULEMENT si les paliers 1 et 2 ont réussi en moins de 30 s chacun. Sinon, ne le lance pas et explique pourquoi.
Écris `docs/resultats/diagnostic_gemini.md` : un tableau, un palier par ligne, avec les valeurs réellement mesurées ; ce que chaque palier prouve et ne prouve pas ; aucune cause avancée sans mesure.
Commits `AGRO-38 US25: script de diagnostic Gemini` puis `AGRO-38 US25: résultats du diagnostic`.

## 4. Étape C — matrice et calendrier
ENF-02 : n'écris AUCUNE conformité ; note les mesures et leur limite (appels isolés, pas de médiane, pas de mesure à froid et à chaud, pas de délai du premier jeton). Calendrier mis à jour, avec l'état réel du lot G. Statuts Jira à changer pour Saliou, si besoin.

## 5. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : si le palier 1 réussit mais pas le 2, ce qui dans le prompt (taille, passages, alias) pourrait expliquer le temps ; ce que coûte `low` sur la qualité des réponses (relis-les, ne conclus pas) ; la marge réelle pour ENF-02 (8 s en médiane) et ce que le mode sans LLM apporte comme repli pour le 09/11 ; ce que le palier 4 aurait encore à prouver.

## 6. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -10`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_18.md`, puis arrête-toi.
