# Rapport — consigne 05 (courte)

> Session qui code, 25/10/2026. Sorties réelles. Pas de `--force` ni de `--no-verify`. `main` n'a pas été touché, aucune branche n'a été créée, la modélisation n'a pas commencé.

## 1. Publication du rapport 04 — fait

```
git push origin AGRO-12-nettoyage-unites
To https://github.com/saliou489/agroprevision.git
   3658361..2da7311  AGRO-12-nettoyage-unites -> AGRO-12-nettoyage-unites
CODE PUSH=0
```

Après `git fetch origin` (code 0), `git log origin/AGRO-12-nettoyage-unites..HEAD --oneline` est **vide**.

## 2. Critère préenregistré pour `decade_max_d7` — fait

- Fichier : `docs/plan_calendrier_09-11.md`, ligne `jeu. 29/10` (US14). Texte ajouté, mot pour mot : « retirée des modèles si, sur les plis S, son importance SHAP moyenne est inférieure à 2 % du total ET que sa suppression ne dégrade pas le RMSE sur S de plus de 1 % ; sinon conservée. La décision n'utilise jamais 2025. »
- Contrôle Docker avant le commit : `104 passed in 85.55s` ; `All checks passed!` ; `Success: no issues found in 7 source files` ; `Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`.
- Commit `1900bf4 US14: critère préenregistré pour decade_max_d7`, puis push :

```
To https://github.com/saliou489/agroprevision.git
   2da7311..1900bf4  AGRO-12-nettoyage-unites -> AGRO-12-nettoyage-unites
CODE PUSH=0
```

Après `git fetch origin`, `git log origin/AGRO-12-nettoyage-unites..HEAD --oneline` est **vide**. `origin/main` = `58a0d23` (inchangé).

## 3. Ce rapport

Commité en local seulement, non poussé. Arrêt.

## Question pour Saliou

Le critère s'appliquera aux plis S (2022-2024). Pour un modèle évalué sur D (année sèche), faut-il aussi appliquer la règle `ensembles_de_reglage`, c'est-à-dire décider sans 2023, ou garder une décision unique prise sur les plis S complets ?
