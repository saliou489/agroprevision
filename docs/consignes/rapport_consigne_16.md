# Rapport d'exécution — consigne 16 (rattrapage : décisions, chiffres, données personnelles, format Gemini)

> Exécuté le 31/10/2026 sur la branche locale `AGRO-38-US25-rattrapage`, créée depuis `AGRO-37-US24-chaine-rag` (32e7e76).
> - Contrôle Docker complet vert avant **chaque** commit. Manifeste IDENTIQUE.
> - **2025 ni lue ni servie** ; `evaluer_T_unique.py` non lancé.
> - **Aucun appel réseau vers un LLM, aucune clé.**
> - **Aucun push, aucune PR.**
> - Docker Desktop était arrêté : relancé, il était prêt en 20 s.

## A — Décisions (b8e2846)

- **D-66, D-67 et D-68** passent à « **VALIDÉE par Saliou le 30/10/2026** », avec une note sur le décalage du rapport 15. D-68 renvoie à D-70.
- **D-69** (contenu récupéré traité comme des données, jamais comme des ordres) : sa mise en œuvre est décrite (consignes système, délimitation, rejets). **Limite écrite** : la règle réduit le risque sans l'annuler ; elle est vérifiée par le test du passage piégé, pas démontrée pour un vrai LLM.
- **D-70** : gabarit systématique pour les chiffres de rendement.
- **D-71** : numéros de téléphone et e-mails refusés avant l'envoi ; limite des noms propres.

## B — Chiffres de rendement, D-70 (0d91592)

**Code** (`src/agroprevision/rag/agent.py`) :
- `contient_un_nombre` détecte :
  - les chiffres, hors alias `PARCELLE_n` et renvois `[n]` ;
  - les **nombres en lettres** : liste explicite `NOMBRES_EN_LETTRES` (zéro à seize, vingt à nonante, cent, mille, million, milliard, demi, moitié, tiers, quart, dizaine, douzaine, quinzaine, vingtaine, centaine, millier, double, triple…), mots entiers comparés **sans accents ni casse** ;
  - les fractions Unicode (½, ¾…) et écrites (3/4, par ses chiffres) ;
  - les chiffres romains de deux lettres ou plus.
- `_valider` applique deux règles :
  - **si `prevoir_rendement` a réussi** : la réponse est **toujours** `gabarit_prevision`. Le texte du LLM n'est ajouté à la suite (mode `gabarit+llm`) que s'il ne contient aucun nombre **et** qu'il est en français ; sinon, gabarit seul (mode `gabarit`) ;
  - **sinon** : D-68 inchangée.

**Comment je distingue un chiffre de rendement d'un chiffre de document.** D-70 ne s'applique que si une **prévision a été obtenue** dans l'échange : c'est la seule source d'un chiffre de rendement prévu. Sans prévision, un chiffre n'est admis que s'il figure dans une sortie d'outil (les passages cités, donc un chiffre de document) ou dans la question ; sinon, refus.

**Tests** :
- « deux tonnes », « une tonne et demie », « 1 200 kg » et la réponse anglaise donnent le gabarit seul ;
- « La saison semble favorable. » donne le gabarit suivi du commentaire ;
- sans prévision, « 150 kg » tiré d'un passage est admis et « 275 kg » inventé est refusé ;
- `contient_un_nombre` est testé sur 13 cas (casse, accents, ¾, 3/4, XII, alias et renvois non comptés).

**Changements de résultats attendus dans les tests existants** :
- `test_formats_de_nombres` : « 0.97 » et « 0,970 », chiffres **exacts**, passaient en mode `llm` ; ils donnent maintenant `gabarit`, car D-70 écarte tout texte chiffré après une prévision.
- `test_bon_outil_et_bons_parametres` : la rédaction des 5 questions contient des chiffres, donc le mode passe de `llm` à `gabarit`. Le vrai identifiant et « t/ha » sont toujours présents, et l'alias n'apparaît plus.
- Les autres tests de D-68 restent inchangés et verts.

## C — Données personnelles, D-71 (f76debd)

**Code** (`src/agroprevision/rag/chaine.py`) : `refus_donnees_personnelles(question, llm)`.
- C'est le **point d'entrée unique**, appelé par la chaîne (`repondre`) **et** par l'agent (`executer`), **avant** la pseudonymisation, le journal et le transport.
- Il ne vaut que pour un fournisseur `externe` (`ClientGemini.externe = True`). Le mode minimal et les faux LLM ne sont pas concernés.
- **Numéros visés** : `+221` ou `00221` facultatif, puis 9 chiffres commençant par 7 ; espaces, points ou tirets admis.
- **E-mails** : motif classique.

**Tests** :
- 7 formes refusées (espaces, sans espace, points, tirets, +221, 00221, e-mail), avec à chaque fois :
  - aucun appel au transport ;
  - **journal vide**, fichier de journal non créé ;
  - message en français.
- « 1,2 t/ha », `PAR0223` et « 2024 » ne déclenchent pas le refus.
- Le mode minimal n'est pas concerné.
- L'agent refuse avant tout appel au LLM, au journal ou à l'API.

**Limite des noms propres** écrite dans `docs/limites_et_perspectives.md` et `docs/rag/champs_envoyes.md`.

## D — Client Gemini, format et lecture tolérante (ca60237)

- **Format** : le corps envoie désormais `system_instruction`, comme dans la documentation relevée par la session « vérification » (page « Legacy », consultée le 31/10). Le code et `docs/rag/conception.md` disent que **`systemInstruction` n'a pas été vérifiée** et que `generateContent` est à confirmer au premier appel réel. Le test du faux transport est mis à jour. Aucun nouveau modèle, aucune valeur par défaut.
- **Lecture tolérante** (`agent._lire`) : extraction du **premier objet JSON complet** par `json.JSONDecoder.raw_decode`. Tests : JSON seul, entouré de texte, dans une balise de code, invalide (réponse finale), deux objets (le premier), accolades sans JSON, objet sans outil. Test d'intégration : un appel d'outil dans une balise de code est exécuté.
- **Écart assumé** : la consigne disait « s'il valide le schéma d'un outil, c'est un appel ; sinon c'est une réponse finale ». J'ai gardé : **un objet portant `outil` reste un appel d'outil, validé ou rejeté sans exécution**. Le traiter comme réponse finale aurait affaibli le garde-fou testé (outil inconnu ou identifiant brut rejeté, `test_rejets_sans_execution_et_tours_maximum`), sans rien exécuter de plus. Seul un objet sans `outil` ni `reponse` fait du texte entier une réponse finale.

## E — Registre (532ea0a)

- **S07** : la licence « CC BY 4.0 (lue dans le document) » figure bien dans le registre et dans le README. Aucune mention de 3.0 ne subsiste.
- **S01** : l'URL devient « adresse non retrouvée (fichier fourni par Saliou) ». **Conséquence pour COR-02** : « URL vérifiables pour 100 % des documents » n'est pas tenu, donc COR-02 reste partiel, et la citation de S01 affichera cette mention.
- Réindexation hors ligne : 140 passages, nouvelle empreinte `70366004…a193`. Seule l'URL des 8 passages de S01 change.

## F — Matrice, calendrier, Jira (979b5b5)

**Aucun changement de statut** : aucun vrai LLM n'a répondu. Commentaires mis à jour : LLM-00, ENF-08, GF-02, GF-03, AGT-01, COR-02.

```
182 {'partiellement conforme': 46, 'conforme': 40, 'à réaliser': 91, 'bloqué': 2, 'non conforme': 1, 'en cours': 2} P1: 144 {'partiellement conforme': 44, 'conforme': 38, 'à réaliser': 57, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}
```

**38 P1 conformes sur 144.** Ligne du 31/10 ajoutée au calendrier.

**Statuts Jira à changer par Saliou (proposition)** : inchangés depuis le rapport 15.
- AGRO-37 (US24) et AGRO-38 (US25) : « En cours ».
- AGRO-33 (US23) et AGRO-35 (US21) : « En revue ».
- AGRO-23 (US20) : « En cours ».
- Sprint 1 à clôturer, sprint 2 en cours.

## Commits

```
979b5b5 AGRO-35 US21: matrice et calendrier après la consigne 16
532ea0a AGRO-33 US23: registre, licence de S07 et adresse de S01
ca60237 AGRO-37 US24: client Gemini aligné sur la documentation, lecture tolérante
f76debd AGRO-37 US24: refus des numéros et e-mails avant tout envoi (D-71)
0d91592 AGRO-38 US25: chiffres de rendement, gabarit systématique (D-70)
b8e2846 AGRO-35 US21: décisions validées D-66 à D-71
```

Plus le commit de ce rapport.

## Contrôle final et couverture

```
src/agroprevision/rag/agent.py                    147      1    99%
src/agroprevision/rag/chaine.py                   135      0   100%
src/agroprevision/rag/corpus.py                    83      1    99%
src/agroprevision/rag/index.py                     62      0   100%
TOTAL                                            1942     19    99%
324 passed in 629.11s (0:10:29)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

Les sondages ci-dessous ont été faits le 31/10 sur le code commité. Ce sont des sorties réelles de `contient_un_nombre` et de `TELEPHONE`.

1. **D-70 appliquée à la lettre écarte presque tout commentaire du LLM.**
   - **Constat** : « un » et « une » sont dans la liste des nombres en lettres (D-70 les cite). Ce sont aussi des articles :
     - `contient_un_nombre("La saison semble bonne pour un semis précoce")` vaut `True` ;
     - `contient_un_nombre("une bonne récolte")` vaut `True`.

     Presque tout commentaire en français sera donc écarté, et la réponse sera le **gabarit seul**.
   - **Pourquoi c'est un problème** : c'est sûr, mais l'explication perd sa voix naturelle pour un producteur. Le gabarit seul reste lisible (« Pour la parcelle …, le rendement prévu au … est de 0,97 t/ha, avec un intervalle à 80 % allant de … à … t/ha. Facteurs principaux : … »), mais il est dense, avec trois facteurs et leurs valeurs.
   - **Option recommandée** : ne compter « un » ou « une » que devant une unité ou une quantité (tonne, t/ha, kg, quintal, sac, hectare, %). Tous les autres mots de la liste restent comptés. **Ta décision** ; en attendant, j'applique la lettre de D-70, qui est l'option la plus prudente.

2. **Des quantités échappent encore à la détection, mais elles ne survivent pas après une prévision.**
   - **Constat** : `contient_un_nombre` ne voit pas :
     - « V tonnes » (chiffre romain d'une seule lettre, exclu pour ne pas rejeter « I » ou « V » isolés) ;
     - « quelques tonnes », « plusieurs tonnes », « beaucoup de tonnes » (quantités vagues, pas des nombres).
   - **Pourquoi c'est un problème** : après une prévision, ces phrases suivraient le gabarit (mode `gabarit+llm`) et pourraient contredire le chiffre exact.
   - **Option recommandée** : ajouter « quelques », « plusieurs », « beaucoup » et les unités de rendement (« tonne(s) », « t/ha », « kg », « quintal ») comme déclencheurs. Plus simple encore : n'ajouter aucun texte du LLM qui parle de rendement ou de tonnes.

3. **D'autres formes de numéros de téléphone passent.**
   - **Constat** (sondage de `TELEPHONE`) :
     - non détectés : fixe « 33 823 45 67 », « +221 33 823 45 67 », étranger « +33 6 12 34 56 78 », parenthèses « (77) 123 45 67 », découpage « 7 71 23 45 67 » ;
     - détectés : « 77 1234567 », « +221771234567 ».
   - **Pourquoi c'est un problème** : D-71 ne vise que les mobiles sénégalais commençant par 7 (lettre de la décision), mais ces numéros sont aussi des données personnelles.
   - **Option recommandée** : élargir à toute suite de 9 chiffres ou plus, séparateurs et parenthèses compris, et aux préfixes internationaux `+`. Le risque est de refuser une question qui cite un grand nombre, ce qui est rare dans ce domaine. Décision à prendre avec D-71.

4. **Ce qui reste non prouvé sans vrai LLM.**
   - le format de requête Gemini (`system_instruction`, `generateContent`, page « Legacy ») ;
   - le respect du protocole JSON, même avec la lecture tolérante ;
   - la résistance à l'injection (GF-03) ;
   - le choix des outils (EVA-04) ;
   - le français des réponses (EF-33) ;
   - les refus (EVA-03) ;
   - le temps de réponse (ENF-02).

   La matrice les laisse partiels ou à réaliser. **Option** : au premier appel réel, un essai de fumée sur les 5 questions du jeu de test, puis les 20 questions de référence.

5. **Calendrier : l'assistant attend toujours les mêmes gestes.**
   - **Constat** : 38 P1 conformes sur 144, il en manque 63, et il reste 5 jours de code jusqu'au gel du 06/11. Cette consigne ne fait monter aucun statut : c'est du rattrapage sans appel réel.
   - **Gestes attendus** :
     - la clé Gemini et ton ordre du premier appel ;
     - la confirmation écrite de l'enseignant (D-02) ;
     - les 20 questions de référence ;
     - l'ordre de l'évaluation unique sur T (fiche conforme depuis le 29/10).
   - **Option recommandée** : ces quatre gestes le 01/11 au plus tard ; sinon EF-30 à EF-33, EVA-01 à 05 et LLM-01/02 ne seront pas prouvés avant le gel.

### Questions pour Saliou

1. D-70 : faut-il ne compter « un » ou « une » que devant une unité ou une quantité, et ajouter « quelques », « plusieurs » et les unités de rendement aux déclencheurs ?
2. D-71 : faut-il élargir le refus à tout numéro de 9 chiffres ou plus (fixes, étrangers, parenthèses) ?
3. Quand auras-tu la clé Gemini et la confirmation de l'enseignant, et quand donneras-tu l'ordre du premier appel réel (essai de fumée sur 5 questions) ?
4. Quand écrivons-nous les 20 questions de référence ?
5. Donnes-tu l'ordre écrit de l'évaluation unique sur T, et pour quelle date ?
