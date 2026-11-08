# Consigne 14 — rôle producteur, explication plus rapide, vérification du lot A, scrum, ingestion du corpus RAG, fiche de relecture des paquets pour T

> Écrite par la session « vérification » le 29/10/2026, après le rapport 13 et les réponses de Saliou. Lis `CLAUDE.md`, puis cette consigne en entier. Sorties réelles dans le rapport, rien d'inventé. Fins de ligne LF.

## 0. Règles
Celles de `CLAUDE.md` : le `git commit` ne suit QUE le code de sortie du contrôle Docker (chaînage direct avec `&&`) ; manifeste identique ; 2025 (T) scellé et non lu ; pas de fuite ; **AUCUN push, aucune PR** (les pushs sont faits par Saliou, qui les ordonne lui-même dans la session). Branche : `AGRO-36-US22-rag` à partir de `AGRO-35-US21-api` (vérifie la clé AGRO-36 = US22 dans `docs/jira_correspondance.md`; sinon utilise la clé correspondante et dis-le). **Ne lance JAMAIS `scripts/evaluer_T_unique.py`.**

## 1. Étape A — décisions de Saliou du 28/10 (documentation)
`docs/decisions_et_ambiguities.md` (numéros à la suite de D-58) :
1. **Producteur** : autorisé sur `GET /previsions` pour SES parcelles seulement (affectations FICTIVES dans les comptes de test et de démonstration) ; toujours refusé (403) sur la liste par coopérative. Écris la limite : le périmètre vient du compte, jamais d'un paramètre de la requête.
2. **ENF-01 / explication** : l'explication reste par défaut (EF-20 exige les 3 facteurs dans la réponse) ; on accélère le calcul sans changer la méthode (étape B).
3. **Corpus** : S05 gardé comme référence sur les variétés de MAÏS (thème corrigé : il ne contient que maïs et riz) ; un document dont la licence est « non trouvée » est admis (dépôt privé, usage pédagogique, éditeur, date, URL et mention « licence non trouvée » notés) ; modifie le critère 2 de `docs/rag/README.md` en conséquence, en disant que la question est posée par écrit à l'enseignant (réponse en attente) ; on préfère les documents à licence ouverte.
4. **Après l'évaluation unique** (marqueur `termine`), l'API pourra servir la campagne 2025 à titre rétrospectif, avec la mention « rétrospective ». Avant, elle reste 422 « scellée ».
5. **Scrum** : les dates des sprints du CdC (16/11 à 04/12) ne s'appliquent pas, le rendu ayant changé (réponse orale de l'enseignant) ; le Scrum est adapté aux dates réelles (SCR-01 reste à confirmer par écrit).
Commit `AGRO-36 US22: décisions D-59 et suivantes`.

## 2. Étape B — API : rôle producteur et vitesse de l'explication
1. **Producteur** (D-59) : implémente-le avec des tests (autorisé sur ses parcelles ; 403 hors de ses parcelles ; 403 sur la liste par coopérative ; le périmètre relu dans les comptes à chaque requête ; un jeton ne peut pas élargir son périmètre). Mets à jour les comptes de test fictifs, et le script de comptes de démonstration (toujours NON lancé).
2. **Vitesse de l'explication** : le coût vient des 100 permutations du GRU. Fais-les en LOT (une seule passe vectorisée au lieu d'une par permutation), SANS changer la méthode ni `N_PERMUTATIONS`. Vérifie à graine égale que les contributions sont IDENTIQUES (écart max ≤ 1e-6) à celles de l'ancienne implémentation, sur au moins 100 parcelles, et que les tests d'additivité et de regroupement passent toujours. Remesure (même procédure que `scripts/mesurer_api.py`) : médiane, p90, p95 avec et sans explication. Si p95 avec explication reste au-dessus de 300 ms, ne triche pas : consigne-le comme limite et propose des options (cache par parcelle et campagne, etc.) sans les appliquer. Ne change pas le statut d'ENF-01 sans preuve.
Commits `AGRO-35 US21: ...` (tests rôle, lot de permutations, mesures).

## 3. Étape C — lot A : vérifier les preuves déjà présentes
Reprends le lot A de `docs/plan_p1_restant.md` (15 P1 « preuves déjà présentes à vérifier »). Pour chaque exigence : relis son critère d'acceptation dans la matrice, cherche la preuve réelle dans le dépôt (fichier, test, sortie), et décide « conforme » SEULEMENT si le critère est entièrement prouvé ; sinon laisse « partiellement conforme » et écris ce qui manque. Ne coche rien par optimisme. Régénère la matrice par le générateur et donne le nouveau décompte (conformes / partiels / à réaliser, P1 sur 144). Commit `AGRO-43 US30: lot A, preuves vérifiées`.

## 4. Étape D — Scrum (pour les exigences SCR, 10 % de la note)
Dans `docs/scrum/` (à créer) :
- `sprint1_revue_retrospective.md` : brouillon de la revue et de la rétrospective du sprint 1 (26/10 → 30/10), construit à partir des FAITS du dépôt : stories terminées (avec points), stories reportées (US02, US20, US18 en cours), écart entre l'estimé et le réel. Laisse des sections « à compléter par Saliou » pour ses ressentis ; n'invente aucune opinion à sa place.
- `rituels.md` : fréquence réelle des dailies (notes de session), définition de « terminé », comment le burndown est lu dans Jira ; marqué « à confirmer ».
- Relève dans la matrice les exigences SCR et dis lesquelles ces fichiers couvrent, lesquelles dépendent d'un geste de Saliou dans Jira.
Commit `AGRO-43 US30: documents Scrum du sprint 1`.

## 5. Étape E — ingestion du corpus RAG (US22, D-51)
Corpus actuel : les PDF « admis » de `docs/rag/corpus/` (S06, S08 à S12) ; S05 `a_verifier` (voir D-59) ; les autres arrivent plus tard (Saliou les télécharge à la main).
1. Corrige le registre (thème de S05, critère 2 du README) ; n'écris AUCUNE question de référence.
2. **Modèle d'embedding** : `multilingual-e5-small` en local (D-51). **Téléchargement du modèle : à ne faire que si Saliou l'a autorisé EXPLICITEMENT dans le message de lancement de cette consigne** (il l'écrit lui-même dans la session). S'il ne l'a pas fait, écris tout le code et ses tests avec un faux modèle d'embedding déterministe pour les tests, ne télécharge rien, et dis-le. S'il l'a fait : télécharge ce modèle seul par la bibliothèque habituelle, note la taille et la révision, aucun autre téléchargement ; en cas de blocage réseau, arrête-toi et dis-le.
3. **Ingestion** : extraction du texte des PDF (note les pages), découpage d'environ 300 à 500 mots avec petit recouvrement, par section quand c'est possible (D-51, « à valider par mesure »), index Chroma local (le dossier de l'index est ignoré par Git), métadonnées par passage : id du document, titre, éditeur, date, URL, page. Documents scannés sans texte : détecte et signale (ne fais pas d'OCR sans demander).
4. **Recherche** : fonction `rechercher(question, k=3)` qui renvoie les passages avec leurs métadonnées et leur score ; refus par seuil de similarité PARAMÉTRABLE, valeur par défaut PROVISOIRE (à régler sur les 20 questions de référence, qui n'existent pas encore : ne règle rien sur les 5 questions de la recette).
5. **Aucun appel à un LLM** dans cette consigne, aucune clé, aucun envoi de donnée à l'extérieur (ENF-08).
6. **Tests** : découpage (tailles, recouvrement, page conservée) ; métadonnées complètes ; recherche déterministe avec le faux modèle ; seuil de refus ; document sans texte signalé ; aucune donnée de parcelle dans l'index (test sur les noms de colonnes de `jeu_d7`). Couverture ≥ 98 %.
Commits `AGRO-36 US22: ...` en plusieurs étapes.

## 6. Étape F — fiche de relecture des paquets pour T (lecture seule)
Crée `scripts/verifier_paquets_T.py` : il lit UNIQUEMENT les métadonnées commitées de `gru-tout-2022-2024-8334c7d` et `gru-sans_parcelle-2022-2024-8334c7d` et leurs empreintes, vérifie leur intégrité, la configuration déclarée, les années d'entraînement (2022 à 2024), l'absence de 2025, l'état du dépôt (arbre propre), l'absence de `T_deja_evalue.txt`, les SHA des préenregistrements et du manifeste, et écrit `docs/resultats/fiche_relecture_paquets_T.md` (tableau lisible pour Saliou). Il ne lit AUCUNE donnée de 2025 ni ne lance `evaluer_T_unique.py`. Test : refus si un paquet est altéré. Commit `AGRO-35 US21: fiche de relecture des paquets pour l'évaluation unique`.

## 7. Étape G — matrice, calendrier, Jira
Matrice (générateur) selon les preuves réelles ; ligne P1 du calendrier ; calendrier adapté (D-59, point 5) ; liste des statuts Jira à changer pour Saliou.

## 8. Esprit critique
« Observations et questions » : 5 points au plus, les plus graves d'abord (constat avec fichier/ligne, pourquoi, option recommandée). Cherche en particulier : une fuite de donnée de parcelle vers l'index ou un futur appel LLM ; un P1 passé « conforme » sans preuve complète ; un écart entre l'explication accélérée et l'ancienne ; le réalisme du plan P1 ; ce qui bloque l'assistant (clé, corpus, accord de l'enseignant).

## 9. Fin
Aucun push, aucune PR. `git status -sb`, `git log --oneline -15`, contrôle Docker complet (couverture), rapport `docs/consignes/rapport_consigne_14.md`, puis arrête-toi.
