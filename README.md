# AgroPrévision

Prévision probabiliste des rendements à la décade 7 et assistant agronomique (CdC AO-ASA-2026-02).
Ce README est partiel : le guide d'installation complet sur machine vierge relève d'US29 (à rédiger).

## API de prévision (US21)

### Variables d'environnement (fichier `.env`, jamais versionné ; modèle : `.env.example`)

| Variable | Rôle |
|---|---|
| `AGRO_JWT_CLE` | Clé de signature des jetons JWT, **au moins 32 caractères aléatoires**. Sans elle (ou avec la valeur d'exemple), l'API refuse de démarrer. Générer : `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `AGRO_COMPTES` | Fichier des comptes (mots de passe hachés). Défaut : `config/comptes_demo.json` |
| `AGRO_PAQUET` | Dossier du paquet de modèle servi, désigné explicitement (par ex. `artefacts/gru-tout-2022-2024-8334c7d`). Sans lui, les prévisions répondent 503 |
| `AGRO_JWT_DUREE_MIN` | Durée de vie d'un jeton, en minutes (défaut : 30) |
| `AGRO_API_PORT` | Port local de l'API (défaut : **8010** depuis le 04/11/2026 ; 8000 est pris sur le poste de Saliou) |
| `AGRO_INTERFACE_PORT` | Port local de l'interface (défaut : **8511** ; 8501 est pris sur le poste de Saliou) |

### Démarrage

```sh
# 1. comptes FICTIFS de démonstration, un par rôle (mots de passe affichés une seule fois, hachages seuls écrits)
docker compose --profile dev run --rm --no-deps dev python scripts/creer_comptes_demo.py
# 2. API (lit AGRO_JWT_CLE, AGRO_COMPTES et AGRO_PAQUET dans .env)
docker compose --profile api up -d api
# 3. documentation interactive : http://127.0.0.1:8010/docs (port AGRO_API_PORT)
```

Le paquet de modèle (`artefacts/`) n'est pas versionné : il se reconstruit avec `scripts/entrainer_final.py`
(ses métadonnées et son empreinte sont dans `docs/modeles/`).

### Points d'accès

| Méthode et chemin | Accès | Réponse |
|---|---|---|
| `GET /sante` | libre | état de l'API et du paquet chargé |
| `POST /auth/jeton` | libre (identifiant, mot de passe) | jeton JWT Bearer |
| `GET /previsions?parcelle_id=…&date=AAAA-MM-JJ[&expliquer=false]` | technicien et responsable (leurs coopératives), data scientist, administrateur | q10, q50, q90 calibrés (t/ha), 3 facteurs explicatifs, versions du modèle et des données |
| `GET /cooperatives/{cooperative}/parcelles` | idem | parcelles de la coopérative (identifiant, campagne, culture, surface) |

Le producteur n'a accès qu'à l'assistant (ROL-03) : 403 sur ces deux points d'accès. La `date` fixe la campagne et
les décades NDVI observées (D-19) : avant la 7e décade, la réponse est « trop tôt » (422). La campagne 2025 est
scellée jusqu'à l'évaluation unique (422).

## Agent : boucle écrite à la main (AGT-04)

L'agent (`src/agroprevision/rag/agent.py`) est une boucle écrite à la main, limitée à 4 tours et testée, et non LangGraph ni
LlamaIndex. Raisons : aucune bibliothèque d'agent à figer, à installer ni à expliquer ligne par ligne ; avec deux outils, un
graphe d'états, des reprises ou du parallélisme n'apporteraient pas assez pour justifier une dépendance de plus. Le détail, et
ce que LangGraph apporterait si l'agent grandissait, est dans `docs/rag/conception.md`.

## Interface : tableau de bord et assistant (US22, US26)

Un seul service Streamlit, `interface` (D-89), avec quatre pages : **Assistant**, **Parcelles**, **Courbe NDVI**,
**Performance**. Tous les chiffres des pages de données viennent de l'API (D-88) ; la page Performance ne montre que
les protocoles S, D, R et ST, jamais 2025 (D-90).

```sh
# API + interface (l'interface attend que l'API soit saine)
docker compose --profile api --profile interface up -d
# interface : http://127.0.0.1:8511 (port AGRO_INTERFACE_PORT) ; API : http://127.0.0.1:8010 (AGRO_API_PORT)
docker compose --profile api --profile interface down
```

- Connexion avec un compte de démonstration (`scripts/creer_comptes_demo.py`) ; le jeton reste en mémoire de session.
- L'assistant a besoin de `AGRO_GEMINI_CLE` et `AGRO_GEMINI_MODELE` dans `.env` (seul le service `interface` les
  reçoit, comme `fumee`) ; sans clé, il passe en mode minimal (passages sans rédaction). Les modèles de relais sont
  désactivés dans ce service.
- **Réseau** : reste sur une connexion où Docker sort vers Internet. Avant une démonstration, vérifie la sortie des
  conteneurs par une connexion TCP seule, sans aucun appel à Gemini (rapport de la consigne 23) :

```sh
docker compose --profile fumee run --rm --no-deps fumee python -c "import socket; socket.create_connection(('generativelanguage.googleapis.com', 443), 10).close(); print('TCP ok')"
```

