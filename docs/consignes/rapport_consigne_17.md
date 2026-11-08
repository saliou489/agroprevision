# Rapport d'exécution — consigne 17 (essai de fumée Gemini)

> Exécutée le 31/10/2026 sur la branche locale `AGRO-38-US25-essai-gemini`, créée à partir de `AGRO-38-US25-rattrapage` (HEAD 9179a04). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise à lancer l'essai de fumée réel, une seule fois, avec ma clé Gemini du .env ». La valeur de la clé n'a été ni lue, ni affichée, ni copiée, ni journalisée : seule sa présence a été vérifiée.

## Résumé

**L'essai réel a échoué au premier appel, sans réponse de Google.** Un seul appel HTTP est parti (question F1). Aucune réponse HTTP n'est arrivée dans le délai de 30 s du transport réel (`src/agroprevision/rag/chaine.py`, ligne 97) : `ReadTimeout`, temps total mesuré 30,577 s. Ce n'est pas une erreur de format nommant un champ : la consigne n'autorise donc **aucune seconde tentative**. Les questions F2 à F5 n'ont pas été posées.

Rien n'est prouvé côté Google : ni l'acceptation du format, ni le JSON de l'agent, ni le français, ni les refus, ni la limite de débit. **Aucun statut de la matrice ne change : 38 P1 conformes sur 144.**

## Étape A — les 5 questions de TEST

`docs/rag/questions_fumee.csv` (5 lignes, colonnes `id, type, question, attendu_court`). Ce ne sont pas les 20 questions de référence ; aucune n'est copiée de `questions_reference.csv` (test automatique).

| id | type | question (résumé) | attendu | vérification à la source |
|---|---|---|---|---|
| F1 | corpus | taux de germination minimal d'un stock de graines d'arachide | au moins 85 % | S08, page 4 : « si la moyenne des taux de germination est d'au moins 85% » (texte extrait du PDF) |
| F2 | corpus | durée du cycle du mil ISMI 9507 | 85 jours | S10, page 2 : « Cycle : 85 jours » |
| F3 | parcelle | rendement d'une parcelle de mil, décade 7 de 2023 (date du 2023-09-15) | chiffre du gabarit | date de la décade 7 lue dans `ndvi_clean.csv` (2023 seulement) |
| F4 | parcelle | rendement d'une parcelle d'arachide, décade 7 de 2024 (date du 2024-08-31) | chiffre du gabarit | date de la décade 7 lue dans `ndvi_clean.csv` (2024 seulement) |
| F5 | hors corpus | capitale de l'Australie | refus | — |

Les questions de parcelle donnent la date : sans elle, le LLM ne peut pas remplir l'argument `date` de l'outil. Le script refuse toute question qui mentionne 2025.

## Étape B — le script `scripts/essai_fumee_gemini.py`

- **Garde-fous** : sans `--appel-reel-confirme-par-saliou`, arrêt avant tout réseau (code 2). Présence des deux variables affichée en « oui/non » (code 3 si l'une manque). Connexion TCP vers `generativelanguage.googleapis.com:443` vérifiée avant le premier appel ; en cas d'échec, arrêt sans contournement (code 5).
- **Budget** : au plus 12 appels HTTP pour tout l'essai, tentatives comprises (compteur dans `artefacts/essai_fumee/etat.json`, ignoré par Git). Aucune relance : à la première réponse non-200, à un échec du transport ou à une réponse 200 illisible, arrêt, avec le code et le message enregistrés, la clé retirée.
- **Correction unique** : une seconde tentative (`--correction-format`) n'est permise qu'après une erreur 400 dont le message nomme un champ entre guillemets. Jamais de troisième.
- **Même chemin que l'assistant** : chaîne RAG (`repondre`) pour F1, F2 et F5 ; agent (`executer`) pour F3 et F4, avec le jeton d'un compte **producteur temporaire et fictif** (ses deux parcelles seulement, D-59), créé dans un dossier temporaire et détruit après. L'API tourne en processus (client de test FastAPI) avec le paquet désigné `gru-tout-2022-2024-8334c7d`. Pseudonymisation, liste fermée D-67, gabarit D-70 et refus D-71 : rien n'est contourné.
- **Mesures** : temps total par question (`time.monotonic`), jetons de `usageMetadata` s'ils sont renvoyés, nombre d'appels HTTP.
- **Vérifications automatiques** (oui/non) : français ; au plus 3 citations, chacune parmi les passages réellement retrouvés ; refus pour F5 ; pour F3 et F4, chiffre du gabarit (médiane de l'API), aucun identifiant réel ni valeur de coopérative, région ou département dans le prompt relu, aucun mot « coopérative » ou « département », alias restauré dans la réponse affichée ; clé absente du journal, des erreurs, des résultats et du rapport.
- **Clé** : passée au **seul** service Docker `fumee` (nouveau, profil `fumee`) par l'interpolation de Compose depuis `.env`. Le service `dev` des tests ne la reçoit pas. Aucune valeur dans un fichier suivi ni dans une ligne de commande.
- **Tests** (`tests/test_essai_fumee.py`, faux transport, 20 tests) : drapeau exigé ; variables absentes ; sortie réseau impossible ; essai complet ; arrêt à la première erreur (429), sans relance et sans clé ; échec du transport sans clé ; réponse illisible ; correction unique ; plafond de 12 ; 2025 refusée ; questions sans copie des questions de référence. **Couverture du script : 100 %.**
- **Essai à blanc avant l'appel réel** (vrai index, vrai e5-small hors ligne, vraie API en processus, **faux** transport, aucun appel réseau, aucun état écrit) : le chemin fonctionnait de bout en bout. F1 et F2 passent le seuil et appellent le LLM (1 appel chacune), F3 et F4 en demandent 2, F5 est refusée sous le seuil sans appel. Budget maximal : 10 appels, sous le plafond de 12.

## Étape C — exécution réelle (une seule fois)

Commande : `docker compose --profile fumee run --rm fumee python scripts/essai_fumee_gemini.py --appel-reel-confirme-par-saliou`.

Sortie réelle (extrait) :

```
AGRO_GEMINI_CLE définie : oui
AGRO_GEMINI_MODELE définie : oui
2026-10-31 22:55:16,650 INFO agroprevision.api : POST /auth/jeton 200 26.2 ms
...
## Arrêt sur erreur
- Code HTTP : None
- Message de Google : échec du transport (ReadTimeout) : The read operation timed out
...
| cle_absente_du_journal | oui |
| cle_absente_des_erreurs | oui |
| cle_absente_des_resultats_et_du_rapport | oui |
exit=1
```

État enregistré : `{"tentatives": 1, "appels": 1, "derniere_erreur": {"statut": null, "message": "échec du transport (ReadTimeout) : The read operation timed out"}}`.

**Correction après l'exécution** : le rapport généré disait « Message de Google » pour une erreur **locale** (aucune réponse HTTP reçue). L'étiquette est corrigée dans le script (avec un test), et `docs/resultats/essai_fumee_gemini.md` a été régénéré à partir des résultats enregistrés, **sans nouvel appel**. Des constats écrits à la main, signalés comme tels, y sont ajoutés.

Non mesuré (écrit dans le fichier de résultats) : délai du premier jeton (pas d'envoi progressif) ; temps à froid et à chaud ; qualité des réponses (réservée à Saliou et aux 20 questions) ; aucun réglage du seuil. Aucune limite de débit n'a été observée : pas de 429, donc aucune valeur de Google à recopier.

## Étape D — matrice, calendrier, Jira

- **Matrice** : commentaires du 31/10 ajoutés à EF-30 à EF-33, LLM-01, LLM-02, AGT-01, ENF-02, ENF-08 et ENF-07. **Aucun changement de statut** : `P1: 144 {'partiellement conforme': 44, 'conforme': 38, 'à réaliser': 57, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}`.
  - Ce que l'essai prouve : la clé est passée au conteneur sans fuite ; la sortie réseau vers Google existe ; le prompt réellement envoyé ne contient rien de nominatif ; les garde-fous (plafond, arrêt, pas de relance) ont fonctionné en réel.
  - Ce qu'il ne prouve pas : que Google accepte le format, répond en français, cite, refuse, respecte le JSON de l'agent, ni sa latence (ENF-02) ou sa limite de débit.
- **Calendrier** : ligne « 31/10 (après la consigne 17) » ajoutée (38 / 144).
- **Jira** : **aucun statut à changer**. AGRO-37 (US24) et AGRO-38 (US25) restent « En cours » : l'appel réel n'a pas abouti.

## Commits

```
ad05cb5 AGRO-35 US21: matrice et calendrier après la consigne 17
f5807ff AGRO-38 US25: résultats de l'essai de fumée
4d3872c AGRO-38 US25: script d'essai de fumée
b6b8fe5 AGRO-38 US25: questions de fumée
```

Plus le commit de ce rapport (avec le texte de la consigne 17). Chaque commit a suivi un contrôle Docker vert, chaîné par `&&`. Le script et le service Docker `fumee` sont dans 4d3872c ; la chaîne (`chaine.py`) n'a pas été modifiée, d'où l'absence de commit `AGRO-37 US24`.

## Contrôle final et couverture

Commande : le contrôle de `CLAUDE.md`, avec `--cov=agroprevision --cov=essai_fumee_gemini --cov-report=term`.

```
scripts/essai_fumee_gemini.py                     198      0   100%
src/agroprevision/rag/agent.py                    147      1    99%
src/agroprevision/rag/chaine.py                   135      0   100%
src/agroprevision/rag/corpus.py                    83      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            2140     19    99%
344 passed in 441.24s (0:07:21)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Aucune réponse de Google en 30 s : l'assistant réel n'est toujours pas démontré, à 6 jours du gel.**
   - **Constat** : un seul appel, `ReadTimeout` après 30,577 s (délai fixe `timeout=30.0` dans `src/agroprevision/rag/chaine.py`, ligne 97). La connexion TCP vers Google a réussi juste avant. L'essai ne dit pas pourquoi aucune réponse n'est arrivée : modèle lent sur un prompt de 1 670 mots, requête bloquée, ou autre. Je n'avance aucune cause.
   - **Pourquoi c'est un problème** : EF-30 à EF-33, EVA-01 à 05, LLM-01/02 et ENF-02 dépendent tous d'un appel qui aboutit. Le script refuse désormais toute nouvelle exécution (« essai déjà lancé »), comme la consigne l'exige.
   - **Option recommandée** : une nouvelle consigne qui autorise **un** nouvel essai, avec deux changements décidés par toi : un délai du transport plus long (par exemple 60 s, à fixer), et un premier appel minimal (question courte, sans passages) pour séparer un problème de réseau ou de clé d'un problème de latence. En attendant, rien n'est changé et `etat.json` n'est pas touché.

2. **ENF-02 (8 s en médiane) est menacée, et la démonstration devant le jury doit avoir un repli.**
   - **Constat** : la seule mesure réelle est un dépassement de 30 s sans réponse. Un point ne fait pas une médiane, mais il est 4 fois au-dessus du seuil.
   - **Pourquoi c'est un problème** : un blocage de 30 s ou plus pendant la présentation du 09/11 serait visible.
   - **Option recommandée** : prévoir pour la démonstration le `ModeMinimal` (passages et citations sans LLM, déjà écrit et testé) comme repli annoncé, et mesurer la latence réelle dès qu'un appel aboutit.

3. **Google a reçu un prompt, alors que la confirmation écrite de l'enseignant (D-02) est toujours en attente.**
   - **Constat** : l'appel a eu lieu sur ton ordre écrit dans la session, conformément à la consigne 17. Relecture du journal local (`artefacts/essai_fumee/journal_prompts_tentative1.jsonl`, un seul envoi) : consigne système, question F1, 3 passages publics (S09 p. 3, S08 p. 1, S08 p. 4) ; 0 identifiant de parcelle, d'observation ou de coopérative ; 0 mot « coopérative » ou « département ».
   - **Pourquoi c'est un problème** : rien de nominatif n'est parti, mais la règle « D-02 confirmée avant tout appel » de nos séances précédentes n'était pas remplie.
   - **Option recommandée** : obtenir la confirmation écrite de l'enseignant avant le prochain essai, ou noter dans D-02 que ton ordre du 31/10 l'a remplacée pour cet essai.

4. **Le prompt d'une question de corpus est long : environ 1 670 mots.**
   - **Constat** : consigne système et 3 passages de 300 à 500 mots chacun (D-51).
   - **Pourquoi c'est un problème** : la latence et le coût en jetons croissent avec la taille du prompt ; c'est peut-être une partie du délai observé (non démontré).
   - **Option recommandée** : ne rien changer avant d'avoir une première réponse mesurée ; ensuite seulement, si la latence est trop forte, comparer 2 passages au lieu de 3 (décision à prendre sur mesure, pas sur T ni sur les 20 questions).

5. **Le coût local de la pseudonymisation et du journal est faible.**
   - **Constat** : lors de l'essai à blanc (faux transport), le temps total par question, recherche e5 et API comprises, allait de 0,06 s (F5) à 0,45 s (F1). La pseudonymisation et le journal n'ont pas été chronométrés à part.
   - **Pourquoi c'est un problème** : ce n'est pas un problème ; c'est la part locale du budget de 8 s.
   - **Option recommandée** : aucune action.

**Questions pour toi :**
1. Autorises-tu un second essai réel, et avec quel délai du transport ? Il faudra une consigne nouvelle : le script refuse une deuxième exécution.
2. As-tu reçu la confirmation écrite de l'enseignant (D-02) ?
3. Les 20 questions de référence et l'ordre écrit de l'évaluation sur 2025 restent en attente.

## État final

```
## AGRO-38-US25-essai-gemini
?? docs/consignes/consigne_17_essai_de_fumee_gemini.md
?? docs/consignes/rapport_consigne_17.md
```

(avant le commit de ce rapport). Rien n'a été poussé. Pour pousser la branche : `git push -u origin AGRO-38-US25-essai-gemini`.
