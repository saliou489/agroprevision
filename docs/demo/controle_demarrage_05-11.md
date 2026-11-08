# Contrôle de démarrage de l'ensemble — 05/11/2026 (consigne 28)

> Fait le 05/11/2026 entre 15:55Z et 16:25Z environ, sur la branche `AGRO-38-US25-demarrage-et-materiaux`. **Aucun appel à Google** : le compteur de l'Assistant est resté à 0, et pendant les essais de l'Assistant l'interface ne pouvait pas joindre Google (voir § 3). Aucune valeur de `.env` lue ni affichée ; aucun mot de passe affiché.

## 1. Avant le démarrage

| Contrôle | Résultat |
|---|---|
| Variables dans `docker compose --profile api --profile interface config` (présence seulement) | API : `AGRO_JWT_CLE`, `AGRO_PAQUET`, `AGRO_COMPTES` et `AGRO_JWT_DUREE_MIN` présentes. Interface : `AGRO_API_URL`, `AGRO_GEMINI_CLE`, `AGRO_GEMINI_MODELE` et `AGRO_GEMINI_REFLEXION` présentes ; **`AGRO_GEMINI_MODELES_RELAIS` vide** (relais désactivé, comme décidé). Les manques relevés en consigne 26 (`AGRO_JWT_CLE`, `AGRO_PAQUET`) sont **comblés**. |
| `config/comptes_demo.json` | **Présent** (absent en consigne 26) : 5 comptes (`demo.technicien`, `demo.responsable`, `demo.producteur`, `demo.datascientist`, `demo.admin`) avec des mots de passe hachés. Le fichier est ignoré par Git (`.gitignore:23`). |
| Ports 8010 et 8511 sur l'hôte | Libres (`netstat` : aucune écoute avant le démarrage) |
| Test TCP de Docker vers Internet, sans requête HTTP (15:55:23Z) | `TCP ok 0.13 s` vers `generativelanguage.googleapis.com:443` |

## 2. Démarrage avec la configuration réelle (`.env` et `config/comptes_demo.json`)

`docker compose --profile api --profile interface up -d` → code 0 ; API `healthy`, puis interface `healthy`. Le service `postgres` démarre aussi.

| Contrôle | Sortie réelle |
|---|---|
| `GET http://127.0.0.1:8010/sante` | `{"statut":"ok","paquet_charge":true,"version_modele":"gru-tout-2022-2024-8334c7d"}` [200] |
| `GET http://127.0.0.1:8511/_stcore/health` | `ok` [200] ; page d'accueil [200] |
| `POST /auth/jeton`, `demo.technicien` avec un mauvais mot de passe | `{"detail":"identifiant ou mot de passe incorrect"}` [401] : le fichier des comptes est chargé et le refus fonctionne |
| `GET /perimetre` sans jeton | `{"detail":"authentification requise (jeton Bearer)"}` [401] |

**Limite** : je n'ai pas les mots de passe des comptes de démonstration. Ils ne sont affichés qu'une fois, à leur création, et le fichier ne contient que leurs hachages. **La connexion avec les vrais comptes reste à vérifier par Saliou** (§ 5).

## 3. Pages connectées, avec des comptes d'essai temporaires

Pour tester les pages sans les vrais mots de passe, l'API a été relancée avec une surcharge Compose placée **hors du dépôt**, dans le dossier temporaire de la session. Cette surcharge contenait :
- des comptes d'essai avec les **mêmes identifiants et les mêmes affectations fictives** que `scripts/creer_comptes_demo.py`, et un mot de passe tiré au hasard ;
- pour l'interface, `generativelanguage.googleapis.com` redirigé vers `127.0.0.1`.

Avec cette surcharge, la clé Gemini restait **présente**, comme en démonstration, mais **aucune sortie vers Google n'était possible**. Contrôle dans le conteneur : `resolution 127.0.0.1`, `sortie impossible: ConnectionRefusedError`. Les comptes et le mot de passe d'essai ont été supprimés après le contrôle. `docker-compose.yml` et `.env` n'ont pas été modifiés pour cet essai.

### API, compte `demo.technicien` (COOP-KAO-02 et COOP-NIO-01)

| Requête | Code | Début de la réponse |
|---|---|---|
| `/perimetre` | 200 | `{"identifiant":"demo.technicien","role":"technicien","cooperatives":["COOP-KAO-02","COOP-NIO-01"],"parcelles":[],"campagnes":[2022,2023,2024]}` |
| `/cooperatives/COOP-KAO-02/parcelles` | 200 | `"n_lignes":9` |
| `/cooperatives/COOP-KAO-02/previsions?date=2024-09-30` | 200 | `"unite":"t/ha","intervalle":"intervalle de prévision à 80 % (q10-q90), calibré par …` |
| `/parcelles/PAR0223/ndvi?date=2024-09-30` | 200 | `"culture":"Sorgho","campagne":2024,…,"decade_max":7` |
| `/previsions?parcelle_id=PAR0223&date=2024-09-30` | 200 | `"q10":0.8087…,"q50":0.9673…` |
| `/performance` | 200 | `"protocoles":["S","D","R","ST"]` |
| `/cooperatives/COOP-ZIG-01/parcelles` (hors périmètre) | **403** | `coopérative hors de votre périmètre` |
| `/previsions?parcelle_id=PAR0223&date=2025-09-30` | **422** | `campagne 2025 scellée jusqu'à l'évaluation unique (protocole T)` |

### Interface (navigateur, http://127.0.0.1:8511)

| Page | Résultat |
|---|---|
| Accueil | Connexion réussie : « Connecté : demo.technicien (technicien). » |
| Parcelles | COOP-KAO-02, 2024, date 31/10/2024 : 3 parcelles (PAR0239 Maïs 2,31 t/ha, de 1,89 à 2,86 ; PAR0223 Sorgho 0,97, de 0,81 à 1,16 ; PAR0351 Sorgho 0,95, de 0,78 à 1,23). Légende « dont 0 sans prévision possible » ; version du modèle affichée. |
| Courbe NDVI | PAR0223, 2024 : courbe des décades 1 à 7 et moyenne de la culture calculée sur 49 parcelles. Mention « jamais au-delà de la décade 7 ». |
| Performance | Tableau des protocoles S, D, R et ST ; source `docs/resultats/US16_comparaison.csv` avec son empreinte ; mention « La campagne 2025 (protocole T) reste scellée ». |
| Assistant, « Forcer le mode de secours » activé | Question documentaire (« Quelle dose d'engrais NPK pour le mil ? ») : bandeau « Mode de secours », mention « Répétition : mode de secours forcé, rien n'a été envoyé à Google. », 3 passages et leurs sources (S03 et S10). Question de parcelle (« Quel rendement pour PAR0223 au 2024-09-30 ? ») : gabarit avec le chiffre du modèle de prévision (0,97 t/ha, de 0,81 à 1,16), mention « pas par le modèle de langue ». |

**Compteur d'appels (point 4 de la consigne)** : « Appels réels à Google cette session : 0. Places libres du limiteur dans la minute : 4 sur 4. » Ce texte est affiché après les deux questions, puis de nouveau après la correction du § 4. Le test `tests/test_assistant_interface.py::test_secours_force_n_envoie_rien` (compteur à 0, aucun modèle appelé, rien en cache) passe aussi. Après les essais, `artefacts/cache_reponses/` n'existe pas : rien n'a été mis en cache.

Un premier essai, fait avec une clé vide, affichait « Mode minimal : aucun service de génération n'est configuré » : c'est l'état sans clé, pas le mode forcé. Il a été refait avec la clé présente et la sortie bloquée (résultats ci-dessus).

## 4. Défaut trouvé et corrigé

- **Constat** : au premier chargement de l'Assistant, le journal de l'interface comptait **105 traces `ModuleNotFoundError: No module named 'torchvision'`** sur 2 425 lignes. Elles venaient de l'observateur de fichiers de Streamlit (« Examining the path of transformers.models… »), qui parcourt chaque module de `transformers`. Le message « Detected WSL. Using poll-based file watching » accompagnait ces traces. La page restait sur « Chargement de l'assistant… » pendant plus de 30 s.
- **Correction** (petite, testée) : options `--server.fileWatcherType none` (rien à recharger pendant une démonstration) et `--client.toolbarMode minimal` (le bouton « Deploy » de Streamlit était visible en haut de chaque page) dans la commande du service `interface` de `docker-compose.yml`. Test : `tests/test_compose.py::test_interface_sans_observateur_de_fichiers_ni_bouton_deploy`.
- **Après correction** : journal de 9 lignes, **0 trace**, plus de bouton « Deploy » ; l'Assistant s'affiche **20 s** après le clic (premier chargement du modèle d'encodage). Question de parcelle en mode forcé : 0,97 t/ha, et le compteur reste à 0.

## 5. Ce qui ne marche pas ou reste à vérifier (non masqué)

1. **Vrais mots de passe de démonstration** : non testés (je ne les ai pas). À vérifier par Saliou avant la répétition : connexion `demo.technicien` sur http://127.0.0.1:8511.
2. **Passage sans rapport dans la réponse de secours** : pour « Quelle dose d'engrais NPK pour le mil ? », le passage [2] est la bibliographie de la fiche S10 (« Early millet use in northern China… », adresses de sites). En mode de secours, les passages sont montrés bruts : c'est visible par le jury. Ne pas poser cette question en démonstration, ou la présenter comme une limite de la recherche v1.
3. **Bandeau de secours** : en mode forcé, la première ligne dit « le service de génération est momentanément indisponible », alors que c'est un choix. La ligne suivante précise « mode de secours forcé ». Aucun changement fait (gel du développement) ; à dire à l'oral.
4. **Streamlit au démarrage** : le journal affiche une ligne « External URL: http://… » avec l'adresse publique du poste. Streamlit la cherche lui-même sur Internet. Ce n'est pas un secret de l'application, mais l'adresse apparaît dans le journal. Aucun changement fait.
5. **Arrêt** : `docker compose --profile api --profile interface down` → conteneurs et réseau supprimés, plus aucun conteneur `agroprevision` actif.
