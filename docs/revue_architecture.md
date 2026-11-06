# Revue d'architecture (ARC-01, consigne 32)

> Critère : « Revue d'architecture : aucun autre composant ne charge les modèles ». Preuve automatique : `tests/test_architecture.py` (analyse statique des imports et des appels).

## Qui fait quoi

| Composant | Rôle | Accès aux modèles de prévision |
|---|---|---|
| API (`src/agroprevision/api/`) | sert les prévisions, le périmètre, les NDVI, la performance | **charge le paquet désigné par `AGRO_PAQUET`** (`src/agroprevision/api/app.py`, empreinte vérifiée) |
| Interface (`dashboard/`, `src/agroprevision/interface/`) | pages et assistant | aucun : chiffres lus par HTTP, avec le jeton de l'utilisateur (D-88) |
| Agent et chaîne RAG (`src/agroprevision/rag/`) | réponses documentaires, outil `prevoir_rendement` | aucun : toute prévision passe par l'API, tout conseil par l'index Chroma |
| Scripts (`scripts/`) | entraînement, calibration, évaluation | hors service : lancés à la main, jamais par l'API ni l'interface |

## Ce que le test vérifie

1. Aucun fichier de `src/agroprevision/interface`, `src/agroprevision/rag` et `dashboard` n'importe `agroprevision.final`, `agroprevision.prevision`, `agroprevision.models`, `joblib`, `lightgbm` ou `mlflow`.
2. Dans `src/agroprevision`, `charger(...)` n'est appelé que par `api/app.py` et par la démonstration en ligne de commande de `prevision.py` (`main`, hors service).

## Écarts au texte de l'exigence

- **« Seule l'API lit les modèles MLflow »** : l'API lit un paquet de fichiers (`artefacts/`), pas le registre MLflow. Le registre n'est pas utilisé (ENF-10 et STK-05 restent partielles).
- **« Pipeline et entraînement en tâches planifiées »** : les scripts se lancent à la main ; aucune tâche planifiée n'existe. Le critère chiffré ne porte que sur le chargement des modèles.
- Le modèle d'encodage `e5-small` est chargé par le RAG : c'est le modèle de la recherche, pas un modèle de prévision.
- Les scripts `essai_a_blanc.py`, `evaluer_T_unique.py` et `essai_fumee_gemini.py` (ce dernier par une API en processus) lisent aussi les paquets : ce sont des outils hors service.
