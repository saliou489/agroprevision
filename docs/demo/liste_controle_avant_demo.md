# Liste de contrôle avant la démonstration (consigne 26, 05/11/2026)

> Vérifié le 05/11/2026 vers 11:30Z, **sans lire ni afficher aucune valeur** de `.env` : présence seulement, par `docker compose config` (variables reçues par les services). Rendu le 10/11/2026.

## 1. État constaté

| Élément | Attendu | Constaté | À faire |
|---|---|---|---|
| `AGRO_JWT_CLE` (service `api`) | définie, ≥ 32 caractères | **absente** | l'ajouter dans `.env` (commande ci-dessous) |
| `AGRO_PAQUET` (service `api`) | `artefacts/gru-tout-2022-2024-8334c7d` | **absente** (sans elle, les prévisions répondent 503) | l'ajouter dans `.env` |
| `AGRO_GEMINI_CLE` (services `interface` et `fumee`) | définie | définie | — |
| `AGRO_API_PORT`, `AGRO_INTERFACE_PORT` | 8010 et 8511 (défauts) | ports résolus : 8010 et 8511 ; présence dans `.env` non vérifiable sans lire le fichier | — |
| `AGRO_GEMINI_MODELES_RELAIS` | vide | **non vide dans `.env`** (reçu non vide par `fumee`) ; forcé à vide dans le service `interface` et dans les commandes des séries | le vider dans `.env` (relais désactivé, décision du 04/11) |
| `config/comptes_demo.json` | présent | **absent** | le créer (commande ci-dessous) |
| Ports hôte 8010 et 8511 | libres | libres (`docker ps` : `project_hospital` occupe 8000 et 8501) | — |
| Index RAG v2 | empreinte `c0a9a30e…979a` | oui (`docs/resultats/US23_ingestion.json`) | — |
| Cache des réponses | vide après la réindexation, valable 7 jours (D-92) | à précharger la veille | section 4 |

## 2. Commandes à lancer (par Saliou)

```sh
# comptes FICTIFS de démonstration (mots de passe affichés une seule fois : les noter hors du dépôt)
docker compose --profile dev run --rm --no-deps dev python scripts/creer_comptes_demo.py
# clé de signature des jetons, à recopier dans .env sous AGRO_JWT_CLE=...
python -c "import secrets; print(secrets.token_urlsafe(48))"
# dans .env : AGRO_PAQUET=artefacts/gru-tout-2022-2024-8334c7d ; AGRO_GEMINI_MODELES_RELAIS= (vide)
# démarrage, puis arrêt après la démonstration
docker compose --profile api --profile interface up -d
docker compose --profile api --profile interface down
```

## 3. Réseau (la veille et 30 minutes avant)

Une seule connexion, choisie la veille (D-87). Test TCP sans aucun appel à Gemini, deux fois à quelques minutes d'écart :

```sh
docker compose --profile fumee run --rm --no-deps fumee python -c "import socket; socket.create_connection(('generativelanguage.googleapis.com', 443), 10).close(); print('TCP ok')"
```

## 4. Ordre des écrans (environ 10 minutes, `docs/demo/plan_demonstration.md`)

Accueil (connexion) → Parcelles → Courbe NDVI → Performance → Assistant : question préchargée (« Réponse mémorisée »), question nouvelle avec sources, prévision d'une parcelle du producteur et parcelle d'autrui refusée, « Forcer le mode de secours », compteur d'appels.

## 5. Budget d'appels du jour

- Quota gratuit lu chez Google : **20 requêtes par jour** pour `gemini-3.6-flash`, et 5 par minute (limiteur à 4).
- **Le 05/11, la série eval-v2 a consommé 20 appels** (11:16Z-11:21Z) : le quota du jour est probablement épuisé jusqu'à sa remise à zéro (heure non lue chez Google). **Ni captures ni répétition avec appels réels le même jour.**
- Jour de la démonstration : préchargement la veille (1 appel par question documentaire préparée) ; démonstration 5 à 7 appels ; garder au moins 10 appels de marge pour le jury ; captures L8 (6 à 8 appels) un autre jour.
