# Rapport d'exécution — consigne 18 (diagnostic du délai Gemini)

> Exécutée le 01/11/2026 sur la branche locale `AGRO-38-US25-diagnostic-gemini`, créée à partir de `AGRO-38-US25-essai-gemini` (f0d9134). **Aucun push, aucune PR.** Manifeste identique, 2025 non lue, `evaluer_T_unique.py` non lancé.
> Autorisation : message de lancement de Saliou, « Je t'autorise le diagnostic réel de la consigne 18, 12 appels HTTP au plus, avec ma clé Gemini du .env ». La valeur de la clé n'a été ni lue, ni affichée, ni journalisée : seule sa présence a été vérifiée.

## Résumé

**Un appel minimal aboutit, une vraie question n'aboutit pas.**
- Palier 1 (instruction fixe et demande triviale, réflexion `low`) : **code 200 en 5,559 s**. La clé, le modèle, le réseau du conteneur et le format de la requête sont donc acceptés.
- Palier 2 (question F1 complète, 3 passages, `low`) : **aucune réponse en 90 s** (91,723 s, `ReadTimeout`). Arrêt, comme la consigne l'exige ; les paliers 3 et 4 n'ont pas eu lieu.
- **2 appels HTTP utilisés sur 12.** La cause du délai n'est **pas établie**. Aucun statut de la matrice ne change : **38 P1 conformes sur 144**.

## Étape A — le client (sans réseau)

`src/agroprevision/rag/chaine.py` :
- **Délais configurables** : `DELAI_LECTURE_S = 90.0` et `DELAI_CONNEXION_S = 10.0` remplacent les 30 s codés en dur. `creer_transport_httpx(delai_lecture, delai_connexion)` fabrique le transport réel ; `ClientGemini(..., delai_lecture=...)` le transmet. La structure du faux transport (3 arguments) est inchangée.
- **Niveau de réflexion** : `generationConfig.thinkingConfig.thinkingLevel`, lu dans l'argument `reflexion` ou, à défaut, dans `AGRO_GEMINI_REFLEXION`. Valeurs acceptées : `low`, `medium`, `high`. `minimal` est refusé avec un message qui cite la documentation ; une valeur inconnue est refusée. Variable absente ou vide : le champ n'est **pas** envoyé (comportement par défaut de Google). La variable est documentée, commentée, dans `.env.example` ; ton `.env` n'est pas touché.
- **Compteurs de jetons** : `ClientGemini.usages` garde, pour chaque réponse 200, les champs entiers de `usageMetadata` **tels que Google les renvoie**, sans en supposer les noms.
- **Tests** (`tests/test_chaine.py`, faux transport, `httpx.post` remplacé) : `thinkingLevel` présent seulement quand il est demandé ; `minimal` et une valeur inconnue refusés ; délai de lecture (60 s) et de connexion (10 s) transmis au transport réel, 90 s par défaut ; compteurs lus ; un dépassement de délai donne une erreur sans la clé, et le journal ne la contient pas. `chaine.py` reste couvert à 100 %.

Commit c01368a `AGRO-37 US24: délai et niveau de réflexion configurables`.

## Étape B — le diagnostic par paliers

`scripts/diagnostic_gemini.py` :
- son propre drapeau, `--appel-reel-diagnostic-confirme-par-saliou` (celui de la fumée ne suffit pas, testé) ;
- présence des variables sans valeur ; connexion TCP vérifiée avant le premier appel ;
- au plus 12 appels pour tout le diagnostic, arrêt à la première réponse non-200 ou au premier dépassement de délai, aucune relance, une seule exécution (état dans `artefacts/diagnostic_gemini/`, ignoré par Git) ;
- chaque palier n'a lieu que si le précédent a réussi ; le palier 4 seulement si les paliers 1 et 2 ont réussi en moins de 30 s chacun ;
- il réutilise le chemin de l'assistant et les vérifications de la consigne 17 (`essai_fumee_gemini.poser`) ; le compteur d'appels de la fumée enregistre désormais aussi le code HTTP de chaque réponse.

Tests (`tests/test_diagnostic_gemini.py`, faux transport, 9 tests) :
- drapeau exigé ; variables absentes ; réseau impossible ;
- tous les paliers, avec les niveaux `low`, `low`, `medium`, `low` et les délais 60 puis 90 s réellement transmis ;
- palier 1 en échec (STOP, aucune préparation, pistes et AI Studio dans le rapport) ; réponse illisible ;
- 429 au palier 2 (message de Google, sans clé) ; échec au palier 3 ;
- palier 4 refusé au-delà de 30 s (horloge simulée) ; plafond de 12 appels.

**Couverture : `diagnostic_gemini.py` 100 %, `essai_fumee_gemini.py` 100 %.**

Commit 19e2232 `AGRO-38 US25: script de diagnostic Gemini`.

### Exécution réelle (une seule fois)

Commande : `docker compose --profile fumee run --rm fumee python scripts/diagnostic_gemini.py --appel-reel-diagnostic-confirme-par-saliou` (code de sortie 1, arrêt sur erreur).

| Palier | Contenu | Réflexion | Délai de lecture | Code HTTP | Temps total | Appels | Jetons (champs de Google) | Résultat |
|---|---|---|---|---|---|---|---|---|
| 1 | appel minimal (instruction fixe et demande triviale) | low | 60 s | 200 | 5.559 s | 1 | {"promptTokenCount": 164, "candidatesTokenCount": 11, "totalTokenCount": 369, "thoughtsTokenCount": 194} | réussi |
| 2 | question F1 complète (3 passages, alias, journal) | low | 90 s | aucun | 91.723 s | 1 | non renvoyés | échec : échec du transport (ReadTimeout) : The read operation timed out |
| 3 | question F1 complète, niveau moyen | medium | 90 s | — | — | — | — | non lancé : palier 2 en échec |
| 4 | essai de fumée, 5 questions de test | low | 90 s | — | — | — | — | non lancé : palier 2 en échec |

Vérifications globales : clé absente du journal, des erreurs, des résultats et du rapport (oui, oui, oui). État enregistré : `{"tentatives": 1, "appels": 2, "derniere_erreur": {"statut": null, "message": "échec du transport (ReadTimeout) : The read operation timed out"}}`.

Relecture du journal local (2 envois) :
- envoi 1 : 703 caractères, 113 mots ;
- envoi 2 : 10 130 caractères, 1 668 mots, **identique** au prompt de la consigne 17 ; passages S09 p. 3, S08 p. 1, S08 p. 4 ;
- dans les deux : 0 identifiant de parcelle, d'observation ou de coopérative, 0 mot « coopérative » ou « département » ;
- l'envoi 2 contient **19 traits d'union conditionnels** (U+00AD), venus de l'extraction du PDF S08. C'est un fait relevé, pas une cause démontrée.

Résultats complets dans `docs/resultats/diagnostic_gemini.md`, avec ce que chaque palier prouve et ne prouve pas, et les constats ci-dessus ajoutés à la main (signalés comme tels).

Commit fd48024 `AGRO-38 US25: résultats du diagnostic`.

## Étape C — matrice, calendrier, Jira

- **Matrice** : commentaires du 01/11 sur EF-30 à EF-33, LLM-01, LLM-02, AGT-01, ENF-02 et ENF-08. **ENF-02 : aucune conformité écrite** ; mesures notées avec leurs limites (deux appels isolés, aucune médiane, ni froid ni chaud, pas de délai du premier jeton). Compte inchangé : `P1: 144 {'partiellement conforme': 44, 'conforme': 38, 'à réaliser': 57, 'bloqué': 2, 'non conforme': 1, 'en cours': 2}`.
- **Calendrier** : ligne « 01/11 (après la consigne 18) ». **Lot G (23 P1) toujours bloqué** : sa fin prévue au 02/11 (`docs/plan_p1_restant.md`) n'est plus tenable sans une vraie question qui aboutisse.
- **Jira** : aucun statut à changer. AGRO-37 (US24) et AGRO-38 (US25) restent « En cours ».

## Commits

```
2d4bedc AGRO-35 US21: matrice et calendrier après la consigne 18
fd48024 AGRO-38 US25: résultats du diagnostic
19e2232 AGRO-38 US25: script de diagnostic Gemini
c01368a AGRO-37 US24: délai et niveau de réflexion configurables
```

Plus le commit de ce rapport (avec le texte de la consigne 18). Chaque commit a suivi un contrôle Docker vert, chaîné par `&&`.

## Contrôle final et couverture

```
scripts/diagnostic_gemini.py                      154      0   100%
scripts/essai_fumee_gemini.py                     200      0   100%
src/agroprevision/rag/chaine.py                   159      0   100%
TOTAL                                            2320     19    99%
364 passed in 789.58s (0:13:09)
All checks passed!
Success: no issues found in 30 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
```

## Observations et questions

1. **Une vraie question n'aboutit pas, même en 90 s, alors qu'un appel minimal répond en 5,6 s ; la cause n'est pas établie.**
   - **Constat** : le même prompt F1 (10 130 caractères) est resté sans réponse le 31/10 (30 s) et le 01/11 (90 s, réflexion `low`). L'appel minimal (703 caractères) répond. Ce qui distingue les deux prompts : environ 14 fois plus de texte, 3 passages délimités par `<<<PASSAGE …>>>`, et 19 traits d'union conditionnels. F1 ne contient aucun alias de parcelle. Aucun de ces éléments n'est démontré comme cause.
   - **Pourquoi c'est un problème** : tout le lot G (23 P1) et le lot E en dépendent, à 5 jours du gel.
   - **Option recommandée** : deux tests qui séparent les causes.
     - (a) Toi, dans Google AI Studio, avec le même modèle : coller le prompt du palier 2 (passages publics seulement, rien de nominatif ; je peux t'en écrire une copie sans la consigne système si tu le demandes) et noter le temps. Cela ne consomme aucun appel de notre budget.
     - (b) Une nouvelle consigne avec des paliers intermédiaires : F1 avec un seul passage ; F1 avec les traits d'union conditionnels retirés. Retirer ces caractères à l'extraction est de toute façon un nettoyage légitime du corpus, à décider par toi.
     - Il reste 10 appels sur 12, mais le script refuse une deuxième exécution : il faut une nouvelle consigne.

2. **La marge pour ENF-02 (8 s en médiane) est très faible, même sur l'appel le plus simple.**
   - **Constat** : 5,559 s pour un prompt de 164 jetons, dont 194 jetons de réflexion malgré `low`. Une vraie question est au moins 14 fois plus longue.
   - **Pourquoi c'est un problème** : même si F1 finit par aboutir, il est peu probable qu'elle tienne sous 8 s ; un seul appel ne fait pas une médiane, mais l'ordre de grandeur est là.
   - **Option recommandée** : pour le 09/11, annoncer le **mode sans LLM** (passages et citations, déjà écrit et testé, instantané) comme repli de la démonstration, et présenter ENF-02 comme non conforme et mesuré, avec ces chiffres.

3. **Qualité en `low` : rien à conclure.**
   - **Constat** : la seule réponse reçue est celle du palier 1, « Je ne sais pas d'après les documents disponibles. ». Le modèle a appliqué la consigne système (répondre seulement avec des passages, ici absents) au lieu de répondre « bleu ».
   - **Pourquoi c'est un problème** : cela montre que la consigne de refus est suivie sur ce cas trivial, mais rien sur la qualité d'une réponse citée en `low`.
   - **Option recommandée** : relire les réponses des paliers 2 à 4 quand elles existeront ; le jugement reste réservé aux 20 questions.

4. **Le palier 4 aurait encore tout à prouver.**
   - **Constat** : ni le JSON de l'agent, ni le choix des outils, ni le gabarit avec un vrai LLM, ni le français, ni les citations, ni le refus hors corpus n'ont été observés.
   - **Pourquoi c'est un problème** : EF-30 à EF-33, AGT-01 et EVA-04 restent sans preuve réelle.
   - **Option recommandée** : le relancer dès qu'une question du corpus aboutit, dans la même consigne que le test (b) de l'observation 1.

5. **En dehors du diagnostic, le niveau de réflexion n'est pas fixé.**
   - **Constat** : ton `.env` ne contient pas `AGRO_GEMINI_REFLEXION`, et le service `fumee` ne la transmet pas. Sans elle, le champ n'est pas envoyé et Google applique son niveau par défaut (`medium`, selon la documentation lue par la session « vérification »).
   - **Pourquoi c'est un problème** : l'essai de fumée de la consigne 17, s'il était relancé tel quel, n'utiliserait pas `low`.
   - **Option recommandée** : décider du niveau de production (`low` me semble le plus prudent pour la latence, à confirmer par mesure), l'ajouter à ton `.env` et à l'environnement du service.

**Questions pour toi :**
1. Peux-tu tester le prompt du palier 2 dans Google AI Studio et noter le temps ?
2. Autorises-tu une consigne 19 avec les paliers intermédiaires (un passage ; traits d'union retirés), puis le palier 4 ?
3. Quel niveau de réflexion veux-tu en production ?
4. Toujours en attente : la confirmation écrite de l'enseignant (D-02), les 20 questions de référence, l'ordre de l'évaluation sur 2025.

## État final

```
## AGRO-38-US25-diagnostic-gemini
?? docs/consignes/consigne_18_diagnostic_delai_gemini.md
?? docs/consignes/rapport_consigne_18.md
```

(avant le commit de ce rapport ; contrôle complet avec `--cov=agroprevision --cov=essai_fumee_gemini --cov=diagnostic_gemini`).

Rien n'a été poussé. Pour pousser la branche : `git push -u origin AGRO-38-US25-diagnostic-gemini`.
