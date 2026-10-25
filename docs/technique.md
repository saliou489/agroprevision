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
