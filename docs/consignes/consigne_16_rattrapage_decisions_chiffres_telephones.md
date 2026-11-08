# Consigne 16 — rattrapage : décisions validées, chiffres, données personnelles, format Gemini

> Écrite par la session « vérification » le 31/10/2026, après le rapport 15. Petite consigne : elle corrige des écarts et ferme les trous relevés dans les observations 1 à 3. Lis `CLAUDE.md`, puis cette consigne. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : le `git commit` ne suit QUE le code de sortie du contrôle Docker (chaînage direct avec `&&`) ; manifeste identique ; 2025 (T) scellé et non lu ; `evaluer_T_unique.py` NON lancé ; **AUCUN push, aucune PR** ; **aucun appel réseau vers un LLM, aucune clé**. Branche : `AGRO-38-US25-rattrapage` à partir de `AGRO-37-US24-chaine-rag` (32e7e76). Commits `AGRO-35 US21:` pour les décisions, `AGRO-38 US25:` pour l'agent, `AGRO-37 US24:` pour la chaîne RAG.

## 1. Étape A — décisions (documentation)
Dans `docs/decisions_et_ambiguities.md` :
1. **D-66, D-67, D-68** : passe de « PROPOSÉE » à « **VALIDÉE par Saliou le 30/10/2026** » (le texte de la décision ne change pas, sauf D-68, voir 3). Le rapport 15 les donnait encore proposées parce que la consigne 15 a été corrigée après son lancement.
2. **D-69** (VALIDÉE par Saliou le 30/10/2026) : l'agent traite tout contenu récupéré (passages du corpus, sorties d'outils) comme des **DONNÉES à lire, jamais comme des ordres**. Écris la limite : la règle réduit le risque d'injection sans l'annuler ; elle est vérifiée par le test du passage piégé, pas démontrée en général. Réfère-toi au prompt et au test existants (`tests/test_agent.py::test_injection_document_et_question_pieges`).
3. **D-70** (VALIDÉE par Saliou le 31/10/2026) : **renforcement de D-68**. Quand `prevoir_rendement` a été appelé, la partie chiffrée de la réponse est TOUJOURS le gabarit local (`gabarit_prevision`). Le texte du LLM n'est conservé, à la suite du gabarit, que s'il ne contient **aucun nombre** : ni chiffre, ni nombre en lettres (un, deux, trois… vingt, trente… cent, mille, demi, quart, dizaine, douzaine…), ni fraction écrite. Sinon il est écarté et la réponse est le gabarit seul. Motif : `agent.nombres` ne lit que les chiffres, et laissait passer « deux tonnes » (observation 2 du rapport 15).
4. **D-71** (VALIDÉE par Saliou le 31/10/2026) : **données personnelles dans la question libre**. La pseudonymisation par motifs (PAR, OBS, COOP) ne voit ni un nom, ni un village, ni un numéro. En mode Gemini, une question contenant un numéro de téléphone (formats sénégalais : +221 ou 00221, 9 chiffres commençant par 7, avec ou sans espaces, points ou tirets) ou une adresse e-mail est REFUSÉE avant tout envoi, avec un message français qui explique pourquoi. Les noms propres ne sont pas détectables de façon fiable : l'interface avertira l'utilisateur (US26) et la limite est écrite dans `docs/limites_et_perspectives.md` (« un nom tapé dans une question libre part vers Gemini »).
Commit `AGRO-35 US21: décisions validées D-66 à D-71`.

## 2. Étape B — chiffres (D-70)
1. Dans `agent.py` : implémente D-70. Les nombres en lettres sont détectés par une liste explicite (mots entiers, accents et casse tolérés), testée.
2. Tests : « deux tonnes » → écarté ; « une tonne et demie » → écarté ; « 1 200 kg » → écarté ; commentaire sans nombre (« la saison semble favorable ») → conservé après le gabarit ; question qui n'a appelé aucun outil de prévision → comportement actuel inchangé (le RAG cite des chiffres de documents : D-68 ne s'applique qu'aux chiffres de rendement ; dis comment tu le distingues) ; réponse anglaise → gabarit.
3. Les tests existants de D-68 doivent rester verts ; explique tout changement de résultat attendu.
Commit `AGRO-38 US25: chiffres de rendement, gabarit systématique (D-70)`.

## 3. Étape C — données personnelles (D-71)
1. Implémente le refus dans `chaine.py` (point d'entrée unique, avant pseudonymisation et avant tout transport), pour le mode Gemini seulement ; le mode minimal n'envoie rien et n'est pas concerné.
2. Tests : numéros avec espaces, points, tirets, +221 et 00221 refusés ; un nombre de rendement (« 1,2 ») et un identifiant PAR ne déclenchent pas le refus ; e-mail refusé ; le prompt refusé n'est JAMAIS journalisé en clair ; message en français.
3. Ajoute la limite des noms propres dans `docs/limites_et_perspectives.md` et dans `docs/rag/champs_envoyes.md`.
Commit `AGRO-37 US24: refus des numéros et e-mails avant tout envoi (D-71)`.

## 4. Étape D — client Gemini : format et robustesse (sans réseau)
1. Vérification faite par la session « vérification » sur la documentation officielle (page « Gemini Generate Content API (Legacy) », consultée le 31/10) : adresse `https://generativelanguage.googleapis.com/v1beta/models/<modèle>:generateContent`, clé dans l'en-tête `x-goog-api-key`, corps avec `system_instruction` (**avec tiret bas** dans l'exemple de la documentation) et `contents[].parts[].text`. La page porte l'étiquette « Legacy » et cite une « Interactions API » sans dire qu'elle remplace celle-ci : **on garde `generateContent`**, à confirmer au premier appel réel.
2. Passe le champ du système en `system_instruction` comme dans la documentation, ET écris dans le code et dans `docs/rag/conception.md` que la forme `systemInstruction` n'a pas été vérifiée. Mets à jour les tests du faux transport.
3. **Réponse JSON entourée de texte** : un vrai modèle peut renvoyer un appel d'outil entouré de phrases ou de balises de code. Extrais le premier objet JSON complet de la réponse ; s'il valide le schéma d'un outil, c'est un appel d'outil ; sinon c'est une réponse finale. Tests : JSON seul, JSON entouré de texte, JSON dans une balise de code, JSON invalide, deux objets.
4. Ne change rien d'autre : pas de nouveau modèle, pas de valeur par défaut pour la clé ou le modèle.
Commit `AGRO-37 US24: client Gemini aligné sur la documentation, lecture tolérante`.

## 5. Étape E — corpus et registre
1. S07 : licence **CC BY 4.0** (lue dans le document) : vérifie que le registre et le README le disent partout.
2. S01 : l'URL n'est pas connue de la session « vérification » ; laisse « adresse non retrouvée (fichier fourni par Saliou) » et dis ce que cela change pour COR-02.
Commit `AGRO-33 US23: registre, licence de S07 et adresse de S01`.

## 6. Étape F — matrice, calendrier, Jira
Matrice selon les preuves réelles (n'en coche aucune sans preuve complète ; LLM-00, ENF-08 et GF-0x restent « partiels » tant qu'aucun vrai LLM n'a répondu). Calendrier mis à jour. Liste des statuts Jira à changer pour Saliou.

## 7. Esprit critique
« Observations et questions » : 5 points au plus. Cherche en particulier : un nombre de rendement qui pourrait passer sous une autre forme (fraction, « 3/4 », « mille deux cents », chiffres romains, signes %) ; un format de numéro de téléphone local non couvert ; ce que D-70 retire à la qualité des réponses (le gabarit est-il lisible pour un producteur ?) ; tout ce qui reste non prouvé sans vrai LLM.

## 8. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -10`, contrôle Docker complet (couverture ≥ 98 %), rapport `docs/consignes/rapport_consigne_16.md`, puis arrête-toi.
