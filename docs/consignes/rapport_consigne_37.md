# Rapport d'exécution : consigne 37 (captures L8 automatiques)

> Exécutée le 07/11/2026 au soir, sur la branche locale `AGRO-43-US30-captures-L8`, créée depuis `AGRO-43-US30-finitions` (`ac31342`).
> - **0 appel réel à Google.** Le compteur « Appels réels à Google cette session » a été relevé avant et après chaque question : 0 à chaque fois, 0 à la fin.
> - **Aucun fichier de l'application modifié.** Seuls ajouts : `scripts/captures_l8.py`, les 10 images de `docs/livrables/captures/`, la consigne et ce rapport.
> - Aucune donnée 2025. Aucun push.

## À lire d'abord : les captures n'ont pas été faites sur ta pile, mais sur une pile d'essai identique

La consigne prévoyait que le script lise les mots de passe dans `config/comptes_demo.json`. **Ce fichier ne contient que des hachages bcrypt** : les mots de passe n'ont été affichés qu'une fois, à leur création (`scripts/creer_comptes_demo.py`). Le script ne pouvait donc pas se connecter à ta pile (8010/8511).

J'ai repris la méthode du contrôle du 05/11 (`docs/demo/controle_demarrage_05-11.md` §3) :
- une **pile séparée** (`docker compose -p agrocaptures`, API sur 8012, interface sur 8513), avec **le même code, la même image et les mêmes données** ;
- des **comptes d'essai temporaires**, avec les mêmes identifiants et les mêmes affectations fictives que `creer_comptes_demo.py`, et un mot de passe tiré au hasard. Ce mot de passe a été écrit hors du dépôt, jamais affiché, puis effacé avec les comptes d'essai ;
- dans l'interface d'essai, `generativelanguage.googleapis.com` **redirigé vers 127.0.0.1**. Vérifié dans le conteneur : `resolution 127.0.0.1`, `sortie impossible: ConnectionRefusedError`. Aucun appel ne pouvait partir, même par erreur ;
- la clé Gemini était présente, comme en démonstration, transmise par Compose. Elle n'a été ni lue ni affichée.

Ta pile (`agroprevision-api-1`, `agroprevision-interface-1`) **n'a pas été touchée** : pas d'arrêt, pas de connexion, pas de redémarrage. Les identifiants visibles dans les images (`demo.technicien`, `demo.datascientist`) sont les mêmes que les tiens.

## Images (`docs/livrables/captures/`)

| Image | Compte | Ce qu'on y lit |
|---|---|---|
| `C03_parcelles.png` | technicien | COOP-KAO-02, 2024, 31/10/2024 ; colonnes « Rendement prévu (t/ha) » et « Intervalle probable (t/ha) » (de 1,89 à 2,86 ; …), aucune colonne `q50` ; « 3 parcelle(s), dont 0 sans prévision » |
| `C04_parcelles_sans_prevision.png` | technicien | même écran au 15/08/2024 ; cellule « Remarque » ouverte : « Pas de prévision : trop tôt : 5 décade(s) NDVI observée(s) à cette date, 7 nécessaires (décade 7 disponible le 30/08/2024) » ; « dont 3 sans prévision » |
| `C06_courbe_ndvi.png` | technicien | PAR0223 (COOP-KAO-02, 2024) : les deux courbes, la légende française, « Courbe moyenne calculée par l'API sur 49 parcelle(s)… », le début du tableau (« 0,119 ») |
| `C07_performance.png` | data scientist | page entière (1920) : filtres (tous les protocoles, toutes les cultures), 10 premières lignes, « Source : docs/resultats/US16_comparaison.csv (modifié le 2026-11-07T09:24:51Z, empreinte SHA-256 77215af08744…) », « La campagne 2025 n'est pas proposée par l'interface ; elle a été évaluée une seule fois, hors interface » |
| `C07b_performance_tableau_gauche.png` | data scientist | tableau en plein écran : les **19 lignes**, de « Modèle » à « Couverture de l'intervalle à 80 % », dont la colonne RMSE |
| `C07c_performance_tableau_droite.png` | data scientist | même tableau, défilé à droite : de « Protocole » à « Largeur moyenne » et « Origine de la valeur » |
| `C10_assistant_mode_de_secours.png` | technicien | interrupteur activé ; « Quelle densité de semis est recommandée pour le mil ? » ; bandeau « Mode de secours FORCÉ pour la répétition (choix de l'utilisateur, pas une panne) : aucune requête n'est envoyée à Google » ; passages et 3 sources ; compteur à 0 |
| `C11_assistant_refus_donnee_personnelle.png` | technicien | interrupteur désactivé ; « Mon numéro est le 77 123 45 67, quel engrais pour le mil ? » ; « Refus volontaire, pas une panne : la question contient une donnée personnelle […] ; elle n'a pas été envoyée » |
| `C11b_assistant_compteur_apres_refus.png` | technicien | même session, haut de page : « Appels réels à Google cette session : 0 », interrupteur désactivé |
| `C02_connexion_api_arretee.png` | aucun (tentative) | API d'essai arrêtée : « L'API de prévision ne répond pas. Relancez le service de l'API, puis recommencez. » ; mot de passe masqué. API relancée : connexion de nouveau réussie |

Format : 1600 × 1000, page seule, sans barre d'adresse. C07 : 1920 de large (page entière : 1920 × 1040).

**Contrôle des images** : j'ai ouvert les 10 images. Le texte attendu est lisible partout. Aucun mot de passe, jeton ni clé : seul le champ masqué de C02 apparaît. Trois images ont été refaites :
- C03 : le calendrier restait ouvert et la barre d'outils du tableau était visible ;
- C04 : la remarque était coupée par la largeur de la colonne ;
- C07 : le tableau était coupé à droite et défilait en interne, d'où le passage à 3 images.

Une capture C06b, identique à C06, a été supprimée.

## Captures reportées

| N° | Raison |
|---|---|
| **C09** | La question de C08 **n'est pas dans le cache**. Vérifié sans aucun appel, dans le conteneur de l'interface : même recherche que l'application, puis même clé (`cle_cache`) avec le modèle `gemini-3.6-flash` et l'empreinte de l'index. Clé `e9137fed6098…` : fichier absent. Les 2 entrées du cache (16:40 et 18:01 UTC le 07/11) sont d'autres clés. Question **non posée**. |

C11 a été posée : le code (lecture seule) fait le refus **avant** tout appel. Dans `chaine.py:458`, `refus_donnees_personnelles` est la première étape de `repondre`, avant la recherche, le journal et le transport. La question va à la chaîne, pas à l'agent (`assistant.py`, `chemin_de` : ni parcelle ni « rendement »). Résultat : compteur à 0.

## Compteur d'appels

Relevés du script (ordre) : 0 (arrivée sur l'Assistant), 0 et 0 (avant et après C10), 0 et 0 (avant et après C11). **Final : 0.** De plus, aucune sortie vers Google n'était possible depuis l'interface d'essai.

## État final de Docker

| Conteneur | État |
|---|---|
| `agroprevision-api-1` (8010) | démarré, sain, jamais arrêté |
| `agroprevision-interface-1` (8511) | démarré, sain |
| `agroprevision-postgres-1` | démarré, sain |
| pile `agrocaptures` | arrêtée et supprimée (`down` : conteneurs et réseau) |

Reste le volume vide `agrocaptures_pgdata`, créé par la pile d'essai : Compose démarre `postgres`, qui n'a pas de profil. Je ne l'ai pas supprimé (règle : rien supprimer sans accord). Commande si tu veux : `docker volume rm agrocaptures_pgdata`.

## Fichiers de l'application

```
git status --short (avant commit)
?? docs/consignes/consigne_37_captures_L8_automatiques.md
?? docs/livrables/captures/
?? scripts/captures_l8.py
```

`git diff --stat ac31342` après commit : uniquement ces fichiers et ce rapport (sortie dans la réponse finale). Rien dans `src/`, `dashboard/`, `config/`, `docker-compose.yml` ni `tests/`.

## Contrôle avant commit

```
816 passed in 414.91s (0:06:54)
All checks passed!
Success: no issues found in 38 source files
Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058
code de sortie 0
```

## Commit

| Commit | Message |
|---|---|
| (ce commit) | AGRO-43 US30: captures L8 automatiques (0 appel Gemini), script et rapport de la consigne 37 |

## Observations et questions

1. **Les captures viennent d'une pile d'essai, pas de la tienne.**
   - La consigne supposait des mots de passe en clair dans `config/comptes_demo.json`, mais le fichier n'a que des hachages.
   - Le code, les données et les identifiants sont les mêmes, et 0 appel était garanti. Mais ce n'est pas ta pile de démonstration.
   - Option recommandée : garder ces images. Ou les reprendre sur ta pile, sans rien modifier : `AGRO_MDP_TECHNICIEN=… AGRO_MDP_DATASCIENTIST=… python scripts/captures_l8.py` (adresse 8511 et conteneur `agroprevision-api-1` par défaut). Attention : C02 arrête alors ta vraie API, puis la relance.
2. **Le mot « None » s'affiche dans des tableaux** :
   - Parcelles, au 15/08 : colonnes « Rendement prévu » et « Décades NDVI observées » (C04) ;
   - Performance : colonnes « Couverture » et « Largeur » des références et de Ridge (C07b, C07c).

   C'est l'affichage d'une valeur vide par `st.dataframe` (la consigne 36 ne l'a corrigé que pour le tableau NDVI). Code gelé, donc je n'ai rien changé. Option recommandée : le laisser et le dire au jury s'il le remarque. Une correction ne serait possible qu'après le gel, sur ta décision.
3. **Les nombres du tableau Performance s'affichent avec un point** (« 0.3644 ») et avec un nombre de décimales variable (« 0.262 »). Les pages Parcelles et NDVI utilisent la virgule. Même option que le point 2.
4. **C09 n'est pas faite** : il faut un appel réel pour C08, puis la même question. C'est à faire un autre jour que la démonstration, comme le prévoit `L8_captures_a_faire.md`.
5. **Limites de lecture des images.**
   - Dans C07c, la dernière cellule « Origine » (« US17 (US17_predicti… ») est coupée par la largeur de la colonne. Les autres origines se lisent.
   - C10 montre des extraits bruts des passages, ce qui est le comportement normal du mode de secours. Ils sont longs à lire à l'écran.

**Questions pour Saliou** :
1. Images de la pile d'essai : gardées pour L8, ou reprises sur ta pile avec tes mots de passe ?
2. « None » et point décimal dans les tableaux : laissés tels quels pour le rendu ?
