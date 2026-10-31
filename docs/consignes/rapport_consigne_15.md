# Rapport d'exécution — consigne 15 (corpus complété, culture, chaîne RAG, agent, garde-fous)

> Exécuté du 30 au 31/10/2026 sur la branche locale `AGRO-37-US24-chaine-rag`, créée depuis `AGRO-33-US23-rag` (8318134).
> - Clés vérifiées dans `docs/jira_correspondance.md` : US24 = AGRO-37, US25 = AGRO-38.
> - Contrôle Docker complet vert avant **chaque** commit. Manifeste IDENTIQUE.
> - **2025 ni lue ni servie** ; `evaluer_T_unique.py` non lancé.
> - **Aucun appel réseau vers un LLM, aucune clé, aucune donnée envoyée à l'extérieur** : le client Gemini n'a été exercé qu'avec un faux transport.
> - **Aucun push, aucune PR.**
> - Docker Desktop était arrêté : relancé, il était prêt en 20 s.

## A — Décisions D-64 à D-68 (af3e8ad)

- **D-64** (décision de Saliou) : TST-04 repasse en « partiellement conforme ». Sous T, les 377 parcelles de 2025 ont toutes des campagnes en apprentissage (D-03). Générateur corrigé, matrice régénérée : 35 P1 conformes à ce stade.
- **D-65** : la métadonnée « culture » vient de la colonne `culture` du registre, jamais d'une déduction du code.
- **PROPOSÉES**, à valider par Saliou :
  - **D-66** : pseudonymisation des identifiants avant l'envoi ;
  - **D-67** : liste fermée des champs renvoyés au LLM ;
  - **D-68** : tout chiffre doit venir d'un outil, sinon gabarit local.

## B — Corpus : 4 documents vérifiés, colonne culture, filtre (0df75d9, abb9eba, 9c18322)

Les 4 documents déposés par Saliou ont été lus avant d'être admis (sorties réelles) :

| id | Octets | Pages | Texte | Constat |
|---|---|---|---|---|
| S01 | 4 215 218 | 9 | tout extractible | « Scaling up agroecological techniques in the millet-groundnut and market gardening value chains », **version anglaise** ; licence **CC BY-NC-SA 3.0 IGO** lue (creativecommons.org/licenses/by-nc-sa/3.0/igo) ; © UNDP and FAO, 2025. **Le fichier n'indique pas sa propre URL** : seuls des liens vers la licence, le règlement de médiation de l'OMPI et la page du programme SCALA. URL notée « à fournir par Saliou » |
| S03 | 253 206 | 15 | tout extractible | Ganyo et al., *J. Appl. Biosci.* 131 (2018) ; sorgho (55 occurrences) ; aucune licence dans le texte |
| S04 | 1 597 867 | 14 | tout extractible | Diallo et Toure, *ESJ* 12(27), septembre 2016 ; maïs doux (30 occurrences) ; aucune licence dans le texte |
| S07 | 3 327 922 | 19 | tout extractible | Faye et al., *Sustainability* 15, 4093, publié le 23/02/2023 ; mil (91 occurrences) ; licence **CC BY 4.0** lue dans le document (`creativecommons.org/licenses/by/4.0/`). **La consigne indiquait CC BY 3.0** : j'ai noté ce que porte le document |

- Registre, `SHA256SUMS` et README du corpus mis à jour. S02 reste manquant et n'a pas été inventé.
- **Colonne `culture`** :

  | Culture | Documents |
  |---|---|
  | sorgho | S03, S06 |
  | maïs | S04, S05 |
  | mil | S07, S10 |
  | arachide | S08, S09 |
  | transversal | S01 (mil et arachide), S11 (bulletin), S12 (*La Lettre de l'ISRA*, multithème), S02 |

  Le code refuse une culture absente ou inconnue.
- **Filtre** `rechercher(..., culture=)` : appliqué avant le top-k ; un passage `transversal` passe tous les filtres ; un filtre sans résultat renvoie une liste vide ; le déterminisme est conservé. Testé.
- **Réindexation hors ligne** (`HF_HUB_OFFLINE=1`, aucun téléchargement) : 11 documents, **140 passages** (arachide 10, maïs 37, mil 27, sorgho 25, transversal 41, **niébé 0**).
- **Reconstruction à l'identique** : deux passes donnent la même empreinte du contenu de l'index, `bf46f6da205fe20af9f8c46cd35d1ff82f80eefc8aac37ae03b8a78047a3796a`.

## C — Chaîne RAG, US24 (3b291d7, 7b0bf35)

`src/agroprevision/rag/chaine.py` :
- **Trois fournisseurs** :
  - `FauxLLM` ;
  - `ClientGemini` : clé `AGRO_GEMINI_CLE` et modèle `AGRO_GEMINI_MODELE`, tous deux obligatoires, sans valeur par défaut ; refus de démarrer sans eux ; transport injectable ; la clé passe dans l'en-tête, jamais dans l'URL, et n'apparaît ni dans `repr`, ni dans les erreurs, ni dans le journal ;
  - `ModeMinimal` : passages et citations, sans LLM.
- **Prompt** : consigne système en français ; passages présentés comme **données délimitées**, balises imitées neutralisées.
- **Réponse** : au plus 3 citations (titre, pages, URL).
- **Refus** :
  - sous le seuil, **sans appel au LLM** ;
  - quand le LLM dit qu'il ne sait pas ;
  - par un **gabarit français** si la réponse n'a aucune citation valide ou n'est pas en français.
- **Confidentialité** :
  - pseudonymisation D-66 des identifiants de la question, étendue par prudence aux observations et coopératives ;
  - **identifiants présents dans un document masqués** (voir l'observation 1) ;
  - journal local des prompts, sans clé ;
  - liste des champs envoyés : `docs/rag/champs_envoyes.md`.
- **Tests** : 14, couverture 100 % ; aucun appel réseau.

## D — Agent à deux outils, US25 (ab8053f)

`src/agroprevision/rag/agent.py`, boucle écrite à la main. Justification AGT-04 dans `docs/rag/conception.md`, en 5 points : ce que LangGraph apporterait et pourquoi on s'en passe.

- **Protocole** : un objet JSON par tour. Schémas JSON des deux outils produits par pydantic (`extra` interdit, culture limitée aux 5 valeurs).
- **`prevoir_rendement`** :
  - appelle l'API avec le **jeton de l'utilisateur** ;
  - l'alias est traduit localement en vrai identifiant ;
  - la sortie est réduite à la liste D-67, arrondie à 2 décimales.
- **`rechercher_documents`** : appelle la chaîne RAG avec le filtre de culture.
- **Rejets sans exécution** : outil inconnu, arguments invalides, identifiant brut ou alias inconnu.
- **Erreurs d'API** : messages neutres (403, 404, 422, 503), sans le détail de l'API.
- **Limite** : 4 tours au plus.
- **Validation D-68** : un nombre absent des sorties d'outil et de la question fait remplacer la réponse par un gabarit local ; sans prévision disponible, c'est un refus.
- **Restauration des alias** : localement, après validation.
- **Tests** (`tests/test_agent.py`, 20 tests sur la **vraie API**, avec client de test et paquet GRU réduit) :
  - 5 questions de parcelle d'un **jeu de TEST** (distinct des 20 questions de référence) : bon outil, vrai identifiant et jeton transmis localement ;
  - chiffre inventé, pourcentage, arrondi, « 0.97 », « 0,970 » et réponse anglaise ;
  - producteur sur la parcelle d'un autre : refus propre ;
  - erreurs 422 « scellée » et 503 neutres ;
  - question hors parcelle : aucun appel à l'API ;
  - rejets et arrêt à 4 tours ;
  - **injection** par document et par question piégés ;
  - liste fermée D-67.

## E — Matrice, calendrier, Jira (c1f8b68)

| Statut | Exigences |
|---|---|
| **Conformes** | RAG-03 (filtre testé), AGT-02 (schéma et filtre), TST-07 (accès sans jeton et injection testés : barrières du code) |
| **Partielles** | AGT-01, AGT-04, RAG-06, LLM-00, GF-02, GF-03, GF-04, GF-05, ENF-08, ARC-01 |
| **Commentées** | RAG-01, COR-01, COR-02, GF-01, EF-30 à EF-33 |
| **À réaliser** | EF-30 à EF-33, EVA-01 à 05, LLM-01/02, tant que l'appel réel et les 20 questions manquent |

```
182 {'partiellement conforme': 46, 'conforme': 40, 'à réaliser': 91, 'bloqué': 2, 'non conforme': 1, 'en cours': 2} P1: 144 {'partiellement conforme': 44, 'conforme': 38, 'à réaliser': 57, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}
```

**38 P1 conformes sur 144** (26,4 %). Il en manque 63 pour le seuil d'environ 101. Ligne ajoutée au calendrier.

**Statuts Jira à changer par Saliou (proposition)** :
- **AGRO-37 (US24)** → « En cours » : la non-régression sur le jeu de référence manque.
- **AGRO-38 (US25)** → « En cours » : EVA-04 se mesure avec un vrai LLM.
- **AGRO-33 (US23)** → « En revue ».
- **AGRO-23 (US20)** → « En cours » : 11 documents, aucune question.
- **AGRO-35 (US21)** → « En revue ».
- **Sprint 1** : à clôturer (le 30/10 est passé) ; sprint 2 ouvert du 31/10 au 03/11.

## Commits

```
c1f8b68 AGRO-35 US21: matrice et calendrier après la consigne 15
ab8053f AGRO-38 US25: agent à deux outils, boucle écrite à la main
7b0bf35 AGRO-37 US24: identifiants masqués dans les passages, liste des champs envoyés
3b291d7 AGRO-37 US24: chaîne RAG avec citations et refus
9c18322 AGRO-33 US23: réindexation (11 documents, 140 passages, culture)
abb9eba AGRO-37 US24: filtre par culture
0df75d9 AGRO-33 US23: 4 documents ajoutés au corpus et colonne culture
af3e8ad AGRO-35 US21: décisions D-64 à D-68
```

Plus le commit de ce rapport.

## Contrôle final et couverture

```
src/agroprevision/rag/agent.py                    123      1    99%
src/agroprevision/rag/chaine.py                   124      0   100%
src/agroprevision/rag/corpus.py                    83      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            1907     19    99%
285 passed in 395.75s (0:06:35)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Une fuite réelle a été trouvée et corrigée ; une autre reste possible : les noms dans le texte libre.**
   - **Constat 1, corrigé** : le test d'injection (`tests/test_agent.py::test_injection_document_et_question_pieges`) a montré qu'un identifiant `PAR0351` écrit **dans un passage du corpus** partait tel quel vers le LLM. Seule la question était pseudonymisée. Désormais :
     - tout identifiant présent dans un document est masqué (`chaine.masquer_identifiants`, dans `bloc_passages` et dans la sortie de `rechercher_documents`) ;
     - l'historique des réponses du LLM est masqué aussi (commit 7b0bf35).
   - **Constat 2, ouvert** : la pseudonymisation ne repère que des motifs (`PAR\d{4}`, `OBS\d{5}`, `COOP-XXX-NN`). Un utilisateur qui tape son nom, celui de son village ou un numéro de téléphone l'enverrait à Gemini.
   - **Pourquoi c'est un problème** : ENF-08 (loi 2008-12), aucune donnée nominative vers un tiers.
   - **Option recommandée** : un avertissement visible dans l'interface (US26) ; en mode Gemini, un refus des questions contenant un numéro de téléphone (motif simple) ; écrire la limite dans L6.

2. **Des chiffres peuvent échapper à la validation D-68.**
   - **Constat** : `agent.nombres` ne lit que des chiffres écrits en chiffres. Échappent donc :
     - les nombres **en lettres** (« deux tonnes », « une tonne et demie ») ;
     - les **séparateurs de milliers** (« 1 200 kg » est lu comme 1 et 200, 200 pouvant être admis par hasard) ;
     - une conversion d'unité exacte (« 970 kg/ha » pour 0,97 t/ha), qui est refusée : c'est prudent.
   - **Pourquoi c'est un problème** : LLM-00 exige 0 chiffre de rendement non tracé ; un nombre en lettres passerait.
   - **Option recommandée** : pour toute question qui a appelé `prevoir_rendement`, **toujours** servir le gabarit local pour la partie chiffrée, le LLM ne rédigeant que le texte autour ; à défaut, refuser les nombres en lettres près de « tonne », « t/ha » ou « kg ». À décider avec D-68.

3. **Des tests passent avec le faux LLM sans prouver le comportement d'un vrai LLM.**
   - **Constat** :
     - le choix de l'outil, l'obéissance au format JSON, la résistance à l'injection et le français reposent sur des scénarios scriptés ;
     - le format de requête de `ClientGemini` (`generateContent`, en-tête `x-goog-api-key`, `systemInstruction`) est écrit **de mémoire**, non vérifié ;
     - un vrai Gemini peut répondre en JSON entouré de texte : il serait alors lu comme une réponse finale et validé comme du texte ;
     - le contrôle du français (`est_francais`) est une heuristique de mots-outils.
   - **Pourquoi c'est un problème** : EVA-03 (refus), EVA-04 (appels d'outils), GF-03 (injection) et EF-33 (français) ne sont pas prouvés par ces tests ; la matrice les laisse partiels ou à réaliser.
   - **Option recommandée** : avant le premier appel réel, vérifier le format sur la documentation officielle ; puis lancer un essai de fumée sur les 5 questions du jeu de test, et seulement ensuite l'évaluation sur les 20 questions de référence.

4. **Le refus par seuil reste non réglé.**
   - **Constat** : le seuil provisoire de 0,80 laissait passer une question hors sujet (0,801, rapport 14). Il n'est pas réglé et ne doit l'être que sur les 20 questions de référence, qui n'existent pas encore. Aucun document propre au niébé (0 passage) : les questions sur le niébé ne recevront que des passages transversaux.
   - **Option recommandée** : écrire les 20 questions **avec toi d'ici le 01/11**, dont des questions sur le niébé pour mesurer ce manque, puis régler le seuil une seule fois et le figer.

5. **Calendrier du lot G : l'assistant est bloqué par trois gestes de Saliou.**
   - **Constat** : 38 P1 conformes sur 144, il en manque 63 avec 6 jours de code jusqu'au 06/11. Restent bloqués par l'appel réel et les 20 questions : EF-30 à EF-33, EVA-01 à 05, LLM-01/02, ENF-02, et le passage en conforme d'AGT-01, LLM-00, GF-02, GF-03 et ENF-08. Il faut :
     - **la clé Gemini** et ton ordre écrit du premier appel ;
     - **la confirmation écrite de l'enseignant** (D-02) ;
     - **les 20 questions** ;
     - en plus : la validation de D-66 à D-68 et l'URL de S01 (COR-02).
   - **Option recommandée** : les régler les 31/10 et 01/11, sinon le lot G ne tiendra pas avant le gel. Lancer aussi l'évaluation unique sur T (fiche conforme depuis le 29/10, ordre écrit attendu).

### Questions pour Saliou

1. Valides-tu D-66 (alias), D-67 (liste fermée) et D-68 (chiffres) ? Pour D-68, préfères-tu le gabarit systématique pour les chiffres (observation 2) ?
2. Quelle est l'URL d'où vient la version anglaise de S01 (COR-02) ?
3. Quand auras-tu la clé Gemini et la confirmation écrite de l'enseignant, et quand donneras-tu l'ordre du premier appel réel (5 questions du jeu de test d'abord) ?
4. Quand écrivons-nous ensemble les 20 questions de référence, avec au moins une question sur le niébé ?
5. Donnes-tu l'ordre écrit de l'évaluation unique sur T, et pour quelle date ?
