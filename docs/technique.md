# Documentation technique — AgroPrévision

> Document à compléter au fil des stories (livrable L8). Il n'y a pas encore de README ; cette page en tient lieu pour les points ci-dessous.

## Publication

- **Aucune publication distante** tant que Saliou n'a pas vérifié la visibilité du dépôt GitHub et l'accès de l'enseignant (décision D-25). Les données sont à diffusion restreinte.
- Un hook Git local `pre-push` refuse tout `git push` tant que le fichier `docs/PUBLICATION_AUTORISEE` n'existe pas. Seul Saliou crée ce fichier, après sa vérification.
- Le dossier `.git/hooks/` n'est pas versionné. Après un clone, ou si le hook a disparu, il faut le réinstaller :

```bash
python scripts/installer_hooks.py
```

- **Limite** : `git push --no-verify` contourne ce hook, comme tout hook Git. Le hook évite seulement les erreurs d'inattention. **La vraie protection est que le dépôt soit PRIVÉ côté GitHub**, avec l'enseignant invité en lecture.

## Environnement Python

- **L'environnement de référence est l'image Docker** (Python 3.12.10), construite depuis `requirements.lock` : versions figées par `pip freeze` et reconstruction vérifiée le 25/10 (décision D-18). Les tests, les chiffres du rapport et le notebook se rejouent dans cet environnement :

```bash
docker compose --profile dev run --rm --no-deps dev python -m pytest -q
```

- `requirements.in` liste les dépendances directes ; `requirements.lock` fixe leurs versions exactes pour Python 3.12.
- Un `.venv` sur la machine hôte est **facultatif**. Il ne garantit pas les mêmes versions et ne doit pas servir à produire les résultats. `requirements.txt` est **obsolète** : il ne contient que 6 paquets, alors que la pile en compte une trentaine. Ne pas l'utiliser pour recréer un environnement.

## Limites connues

- **R11 et 2025 (D-47)** : le nettoyage complète les attributs constants de sol (type de sol, pH, matière organique) d'une parcelle à partir de ses autres campagnes, 2025 comprise. 55 lignes de 2022-2024 sont concernées. Ce sont des constantes de parcelle sans lien avec le rendement ; la limite est acceptée et documentée, sans modification du nettoyage.
