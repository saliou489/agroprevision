# Recherche de secrets dans l'historique Git (consigne 32, ENF-07)

> Faite le 2026-11-06 18:45 UTC par `scripts/recherche_secrets_historique.py`, sur 254 commits et 57 références (`git log --all`). **Aucune valeur n'est lue à l'écran ni écrite ici.**
> Limite : recherche par motifs, pas un outil dédié (gitleaks).

## Fichiers sensibles jamais ajoutés

Trouvés : `.env.example`. Hors `.env.example` (modèle sans secret) : **0**.

## Motifs

| Motif | Fichiers concernés (nombre de commits) |
|---|---|
| clé Google (AIza…) | **aucun** |
| AGRO_GEMINI_CLE= avec une valeur | `docs/consignes/rapport_consigne_28.md` (1), `docs/scrum/fusion_dans_main.md` (1) |
| AGRO_JWT_CLE= avec une valeur | `.env.example` (1), `docs/consignes/rapport_consigne_28.md` (1), `docs/demo/liste_controle_avant_demo.md` (1), `docs/scrum/fusion_dans_main.md` (1), `tests/test_api.py` (1) |
| POSTGRES_PASSWORD= avec une valeur | `.env.example` (1) |
| clé privée | **aucun** |
| hachage bcrypt | **aucun** |
| jeton GitHub, Slack ou de type sk- | **aucun** |
| jeton JWT complet | **aucun** |
| mot_de_passe avec une valeur | `tests/graines/comptes_test.json` (2) |

## Lecture des occurrences (vérifiées par leur forme et leur longueur, sans afficher de valeur)

- `docs/consignes/rapport_consigne_28.md` et `docs/scrum/fusion_dans_main.md` : le texte « `AGRO_…_CLE=` avec une valeur » décrit un motif ; le caractère trouvé après `=` est l'accent grave de la mise en forme.
- `.env.example` : exemples à remplacer, pas des valeurs réelles.
- `docs/demo/liste_controle_avant_demo.md` : exemple à remplir, pas une valeur.
- `tests/test_api.py` : fausse valeur de test.
- `tests/graines/comptes_test.json` : mots de passe de comptes FICTIFS de test, lus seulement par les tests, sans rapport avec `config/comptes_demo.json` (jamais versionné).

**Conclusion : aucun secret réel trouvé dans l'historique.**
