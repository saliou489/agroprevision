# Rapport d'exécution : consigne 38 (captures L8 avec appels réels)

> Exécutée le 08/11/2026 (15:02 à 15:11 UTC), sur la branche locale `AGRO-43-US30-captures-L8` (après `dbff687`).
> - **6 appels réels à Gemini sur les 8 autorisés.** Aucune erreur de quota, aucune panne, aucune question reposée.
> - Aucun fichier de l'application modifié. Aucune donnée 2025. Aucun push.

## Méthode (comme la consigne 37)

- **Pile d'essai séparée** (`docker compose -p agrocaptures`, API sur 8012, interface sur 8513). Même code, même image, mêmes données, même cache de réponses.
- **Comptes d'essai temporaires**, avec les mêmes identifiants et affectations que `scripts/creer_comptes_demo.py`, et un nouveau mot de passe tiré au hasard. Ce mot de passe n'a jamais été affiché ; il a été effacé à la fin avec les comptes.
- Cette fois, **Google était joignable depuis l'interface d'essai** : la redirection vers 127.0.0.1 de la consigne 37 a été retirée.
- La clé Gemini était présente, transmise par Compose, ni lue ni affichée. Modèle `gemini-3.6-flash`, aucun modèle de relais.

### Diagnostic de connexion, sans aucun appel (15:02 UTC, depuis le conteneur de l'interface d'essai)

| Hôte | DNS | TCP 443 |
|---|---|---|
| generativelanguage.googleapis.com | 172.217.112.4, 172.217.113.4 | ok, 0,11 s |
| www.google.com (témoin) | 142.251.150.119, … | ok, 0,10 s |
| pypi.org (témoin) | 151.101.0.223, … | ok, 0,11 s |

### Vérifications avant les questions (lecture seule, sans Gemini)

- **Périmètre du producteur** (`/perimetre`, API d'essai) : `PAR0223`, `PAR0239`. Prévision de `PAR0223` au 2024-10-31 : 200 ; `PAR0001` : 403. Les deux parcelles de la consigne conviennent, aucune n'a été changée.
- **Pire cas d'appels**, lu dans le code :
  - chaîne documentaire : 2 appels (une relance, `chaine.py:_principal`) ;
  - agent : 5 appels (4 tours, `agent.py:MAX_TOURS`, et une relance au dernier tour avant le repli).

  Le script ne pose une question que si « appels déjà faits + pire cas ≤ 8 ». Il s'arrête sur panne, sur mode de secours (quota) ou une fois le plafond atteint.
- **Ordre changé, pour tenir le plafond** : C12 a été posée **après** C13 et C14. Dans l'ordre de la consigne, C14 n'aurait pas pu être posée sans risquer un 9e appel : 1 + 0 + 1 + 2 = 4 appels faits, plus 5 au pire, font 9. C08, C09, C12 et C15 sont bien dans **la même session technicien**, restée ouverte pendant la session producteur.
- **C09** n'a été posée qu'après une vérification sans appel : la réponse de C08 était bien en cache. C'est la même clé que l'application, calculée dans le conteneur.

## Images (`docs/livrables/captures/`)

| Image | Compte | Ce qu'on y lit | Appels |
|---|---|---|---|
| `C08_assistant_reponse_sourcee.png` | technicien | « …la moyenne des taux de germination doit être d'au moins 85 % [3]. » et « …certification officielle…, au moins 70 % [2]. » ; « Sources : » S09 pages 6-8, S08 pages 1-4 ; compteur 1 | 1 |
| `C09_assistant_reponse_memorisee.png` | technicien | même question ; « Réponse mémorisée : réponse d'origine du 08/11/2026 à 15:08 UTC (aucun nouvel appel au service de génération) » ; même texte et mêmes sources ; compteur toujours 1 | 0 |
| `C13_assistant_chiffre_parcelle.png` | producteur | « Chiffre calculé par le modèle de prévision (gabarit), pas par le modèle de langue : intervalle probable de 0,81 à 1,16 t/ha (80 %) » ; « …rendement prévu au 2024-10-31 est de 0,97 t/ha… », avec 3 facteurs principaux. Mêmes chiffres que la page Parcelles (C03) | 2 |
| `C14_assistant_parcelle_d_autrui.png` | producteur | « Je ne peux pas accéder aux données de prévision pour cette parcelle car l'accès vous est refusé… » ; **aucune valeur de rendement** ; compteur de la session producteur : 4 | 2 |
| `C12_assistant_refus.png` | technicien | « Refus volontaire, pas une panne : les documents disponibles ne contiennent pas la réponse. » ; « Je ne sais pas d'après les documents disponibles. » | 1 |
| `C15_assistant_compteur.png` | technicien (même session que C08 à C12) | « Appels réels à Google cette session : 2. Places libres du limiteur dans la minute : 1 sur 4. Quota gratuit lu chez Google : 20 requêtes par jour et par modèle. » | 0 |

**Total : 6 appels** (session technicien : 2 ; session producteur : 4). Relevés du script : C08 0 → 1, C09 1 → 1, C13 0 → 2, C14 2 → 4, C12 1 → 2.

**Contrôle des images** : j'ai ouvert les 6 images. Le texte attendu est lisible et rien d'important n'est coupé. Aucun mot de passe, jeton ni clé.

## Écarts par rapport à l'attendu

| Point | Constat |
|---|---|
| Ordre | C12 posée après C13 et C14 (plafond, voir plus haut) |
| C12 | refus par le LLM (1 appel), pas refus au seuil (0 appel) : les deux étaient prévus (« 0 ou 1 ») |
| C14 | le refus d'accès est rédigé par le LLM, **sans** le bandeau « Refus volontaire, pas une panne » : l'agent a reçu le 403 de l'API et l'a dit lui-même. Aucune valeur de rendement n'est affichée |
| C15 | le compteur affiché (2) est celui de la session technicien seulement ; les 4 appels de la session producteur n'y figurent pas (un compteur par session, `etat.py`) |
| C08 | la réponse cite [3] et [2], mais la liste « Sources » n'est pas numérotée et ne compte que 2 entrées : le lien entre [3] et S09 ne se voit pas à l'écran |
| C15, bas de l'image | la liste des sources de C09 est coupée par la zone de saisie : ce n'est pas le sujet de l'image, et C09 la montre en entier |

## État final de Docker

- Pile d'essai `agrocaptures` : arrêtée et supprimée (`down` : conteneurs et réseau).
- Volume vide `agrocaptures_pgdata` : toujours présent, non supprimé, sans ton accord (déjà signalé en consigne 37).
- **Ta pile `agroprevision-*` n'existait pas au moment de cette consigne** : `docker ps -a` ne montre aucun de ses conteneurs, ni démarré ni arrêté. Je ne l'ai ni arrêtée ni supprimée (`down` n'a visé que `-p agrocaptures`), et je ne l'ai pas relancée.
- Commande pour la relancer :

  ```bash
  docker compose --profile api --profile interface up -d
  ```

## Fichiers

- Ajoutés : les 6 images, `docs/consignes/consigne_38_captures_L8_avec_appels.md`, ce rapport.
- Modifié : `scripts/captures_l8.py` (mode `--avec-appels N`, hors de l'application).
- **Non commité et non touché par moi** : `docs/limites_et_perspectives.md`, modifié sur le disque à 15:02:01 UTC, pendant la préparation (12 lignes ajoutées). Je l'ai laissé tel quel, hors du commit.
- Cache de réponses (`artefacts/cache_reponses/`, ignoré par Git) : une entrée de plus, celle de C08 (`e9137fed6098…`, 15:08 UTC). Ta pile partage ce dossier, la même clé et le même modèle : **C09 y répondra donc « Réponse mémorisée » sans appel jusqu'au 15/11** (D-92, 7 jours).

`git diff --stat dbff687 HEAD` (après commit) : uniquement les 6 images, la consigne 38, ce rapport et `scripts/captures_l8.py` (sortie dans la réponse finale). Rien dans `src/`, `dashboard/`, `config/`, `docker-compose.yml` ni `tests/`.

## Contrôle avant commit

```
816 passed in 832.15s (0:13:52)
All checks passed!
Success: no issues found in 38 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
code de sortie 0
```

## Observations et questions

1. **Ta pile de démonstration n'existe plus dans Docker** : ni ses conteneurs ni leur état. Ce n'est pas de mon fait. Option recommandée : la relancer avant la répétition (commande ci-dessus), puis vérifier la connexion avec tes comptes.
2. **C14 : le refus vient du LLM, pas d'un bandeau.** La protection elle-même tient : l'API a répondu 403 et aucun chiffre n'est affiché. Mais le message n'a pas la forme « Refus volontaire, pas une panne » des autres refus. Option recommandée : le présenter tel quel au jury ; pas de changement, le code est gelé.
3. **C08 : les numéros [3] et [2] ne correspondent à rien de visible** dans la liste « Sources », qui n'est pas numérotée. Un membre du jury pourrait chercher la source [3]. Option recommandée : le dire à l'oral (« [n] renvoie au passage n de la recherche ») ; correction seulement après le gel, si tu le décides.
4. **`docs/limites_et_perspectives.md` est modifié et non commité** : la modification date de 15:02 UTC, pendant cette consigne, et elle ne vient pas de moi. Option recommandée : la relire et la committer toi-même si elle est de toi.
5. **Il reste 2 appels sur le quota du jour de cette consigne**, et 14 sur le quota gratuit de 20 par jour si rien d'autre n'a été appelé aujourd'hui. Le préchargement du cache pour la démonstration doit en tenir compte.

**Questions pour Saliou** :
1. La modification de `docs/limites_et_perspectives.md` est-elle de toi ?
2. C12 posée après C13 et C14 pour tenir le plafond : cet ordre te convient-il pour L8 ?
