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
| `AGRO_API_PORT` | Port local de l'API (défaut : 8000) |

### Démarrage

```sh
# 1. comptes FICTIFS de démonstration, un par rôle (mots de passe affichés une seule fois, hachages seuls écrits)
docker compose --profile dev run --rm --no-deps dev python scripts/creer_comptes_demo.py
# 2. API (lit AGRO_JWT_CLE, AGRO_COMPTES et AGRO_PAQUET dans .env)
docker compose --profile api up -d api
# 3. documentation interactive : http://127.0.0.1:8000/docs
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
