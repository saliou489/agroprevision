> Note du 25/10 : la recette de l'étape A11 (.venv Python 3.14 + requirements.txt) est fausse ; l'environnement de référence est Docker (voir docs/technique.md).

# Rapport — consigne 01 (corrections A1 à A12)

> Session qui code, 25/10/2026. La partie B n'a **pas** été commencée.
> Tout ce qui suit a été exécuté réellement. Aucune publication distante : aucun `git push`, et `docs/PUBLICATION_AUTORISEE` n'a pas été créé.
> `docs/protocoles/partitions.csv` et `preenregistrement.md` n'ont pas été modifiés (`git diff c627504 HEAD` vide sur ces deux fichiers).

## Écart à signaler d'emblée

**Commit `bebd253` (A2) : 1 test rouge.** Le résultat de pytest passait par `| tail`, qui masquait son code de retour, et le commit a été fait malgré `1 failed, 63 passed`. La règle 0.3 interdit de réécrire ce commit. Il a donc été corrigé par le commit suivant, `4bdb684`.

- **Cause** : le manifeste a été écrit le 24/10 sous Windows, avec des fins de ligne CRLF (`Path.write_text`). Le test comparait des octets LF.
- **Correction** : le test compare le contenu ligne à ligne, comme `--verifier`, et vérifie à part que l'empreinte des octets préenregistrés vaut toujours `a01ff80a…2058`.
- **Prévention** : à partir de là, chaque commit n'a été fait que si `pytest` renvoyait 0, enchaîné avec `&&` et sans `| tail`.

Second écart, mineur : ruff a signalé un import mal ordonné introduit en A3. Il est corrigé par `39a7bcd`. Enfin, un commit supplémentaire en A1 (`afdf85d`) corrige les jours de la semaine, que j'avais écrits décalés d'un jour : le 25/10/2026 est un dimanche.

## Tâches

| Tâche | État | Fichiers | Commit(s) |
|---|---|---|---|
| A1 Calendrier réel | fait | `docs/plan_calendrier_09-11.md` (nouveau) ; `docs/plan_de_developpement.md` (une note en tête) | `2b3ad25`, `afdf85d` |
| A2 Addendum d'empreintes | fait (avec l'écart ci-dessus) | `docs/protocoles/addendum_empreintes.md` (nouveau) ; `tests/test_partitions.py` | `bebd253`, `4bdb684` |
| A3 2023 hors réglage pour D | fait | `src/agroprevision/partitions.py` (`ensembles_sans_annee`) ; `tests/test_partitions.py` | `1e53962`, `39a7bcd` |
| A4 Bogue R03b | fait | `src/agroprevision/cleaning.py` ; `tests/test_cleaning.py` | `c9f745d` |
| A5 R05b robuste | fait | `src/agroprevision/cleaning.py` ; `tests/test_cleaning.py` | `d4d50f8` |
| A6 Garde-fou GitHub | fait | `scripts/installer_hooks.py` (nouveau) ; `docs/technique.md` (nouveau, faute de README) ; `tests/test_garde_publication.py` (un test ajouté, aucun retiré) | `bb1adeb` |
| A7 Commentaire de `.env` | fait | `.env` (ligne 1 seulement ; fichier non versionné) | aucun (fichier ignoré par Git) |
| A8 `requirements.txt` | **non fait, volontairement** : il est cité dans des documents | — | aucun |
| A9 Tests dans Docker | fait | — | aucun |
| A10 Données déjà publiées | constaté, aucune action | — | aucun |
| A11 OneDrive : `.venv` et `.env` | recommandation seulement | — | aucun |
| A12 Commits | fait | — | voir `git log` ci-dessous |

### A1
- Vérification : `grep -c "06/11\|09/11" docs/plan_calendrier_09-11.md` → `4`.
- Jours de la semaine recalculés avec Python : dim. 25/10 … lun. 09/11.
- Tests après la tâche : `63 passed`.

### A2
- SHA-256 actuel de `data/clean/parcelles_clean.csv` : `3e6179cc67d02a804527d0c363c49ad1cc54d5478db1cb06e2143032798a4dd4` ; celui consigné le 24/10 était `3a32db7c…1268`.
- Le manifeste reste à `a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`.
- Nouveau test : `test_manifeste_reconstruit_identique_au_preenregistrement`.
- Sortie après correction : `64 passed`. `--verifier` répond `Manifeste IDENTIQUE du préenregistrement ; SHA-256 a01ff80a…2058`.

### A3
- `ensembles_sans_annee(manifeste, protocole, pli, annee_exclue)` ne prend pas le tableau des parcelles : l'année figure déjà dans le manifeste. Elle n'accepte que S et R, et lève une `ValueError` pour les autres protocoles.
- La docstring fixe la règle : réglage et calibration pour D avec `annee_exclue=2023`.
- Tests ajoutés, paramétrés sur S et R : (a) 0 ligne de 2023 ; (b) ensembles non filtrés inchangés ; plus un test de refus pour ST.
- Sorties : `67 passed` ; `--verifier` → `IDENTIQUE`.

### A4
- Le masque devient `region_attendue.notna() & (region_attendue != df["region"])`.
- Test `test_r03b_departement_manquant_garde_sa_region` : il **échoue sur l'ancien code**, ce qui prouve que le bogue était réel (`1 failed, 36 deselected` avec l'ancien `cleaning.py` remis de côté), et passe après la correction.
- Sortie : `68 passed`.

### A5
- Avant la jointure R05b, une année hors 2022-2025 lève `ValueError("R05b : année aberrante sans date de semis : reconstruction impossible (…)")`.
- Test `test_r05b_annee_aberrante_sans_date_leve_une_erreur`.
- Cas normal inchangé : le test d'intégration attend toujours `("R05b", "date_semis"): 20` et passe.
- Sortie : `69 passed`.

### A6
- `python scripts/installer_hooks.py` → `Hook pre-push installé : …\agroprevision\.git\hooks\pre-push`.
- `cmp` avec `scripts/hooks/pre-push` : identique. Exécuté directement, sans réseau, le hook installé répond `PUSH REFUSÉ (D-25)…` avec le code 1.
- `docs/technique.md`, section « Publication » : `git push --no-verify` contourne le hook ; la vraie protection est le dépôt PRIVÉ.
- Nouveau test `test_installer_hooks_copie_le_hook_qui_refuse` ; les deux tests existants sont inchangés.
- Sortie : `70 passed`.

### A7
- La ligne 1 a été vérifiée **sans affichage** : elle commence par `#` et contient « Aucun secret ». Elle a ensuite été remplacée avec `sed '1c'`.
- Contrôles : 4 lignes avant, 4 lignes après ; seule la nouvelle ligne 1 a été affichée ; `.env` toujours ignoré par Git (`git check-ignore`) ; `.env.example` inchangé.

### A8
Recherche faite dans tout le dépôt sauf `.venv` et `.git`. Aucune référence **fonctionnelle** : le Dockerfile, le compose, les scripts et les tests utilisent `requirements.in` et `requirements.lock`. Mais le fichier est cité dans des documents :
- `docs/audit_donnees.md:157` : « `requirements.txt` en `>=` » (constat d'audit) ;
- `docs/decisions_et_ambiguities.md` (D-18) : « `requirements.txt` est en `>=` (non figé) » ;
- `docs/sources/exigences.py:308` : « requirements.txt historique (>=) conservé pour le venv hôte ». Ce texte est écrasé ensuite par la décision D-18 et n'apparaît plus dans la matrice générée.

Le fichier figure aussi dans le commit distant `58a0d23`. Selon la consigne (« si quelque chose le référence : ne supprime pas »), **il n'est pas supprimé**. Voir la question 3 à la fin.

### A9
- (a) Docker n'était pas démarré : je l'ai lancé et le moteur a répondu. Commande : `docker compose --profile dev run --rm --no-deps dev …` (`--no-deps` évite de démarrer PostgreSQL, inutile pour les tests). Sortie : `Python 3.12.10` ; `70 passed in 12.98s` ; `mypy src` → `Success: no issues found in 5 source files` ; `--verifier` → `IDENTIQUE`. Après la correction `39a7bcd` : `ruff check .` → `All checks passed!` et `70 passed in 8.55s`.
- (b) Python du `.venv` local : **3.14.3** (`.venv/pyvenv.cfg` : `version = 3.14.3`, `home = C:\Python314`). Les tests passent aussi avec lui (`70 passed`). Python 3.12 dans Docker reste la référence (D-18).

### A10
- `git ls-tree -r --name-only origin/main`, lu sur la référence locale sans aucun accès réseau, donne pour `58a0d23` du 24/10/2026 : `data/raw/parcelles_rendements_agrosahel_brut.csv`, `data/raw/series_ndvi_agrosahel_1.csv`, `data/clean/ndvi_clean.csv`, `data/clean/parcelles_clean.csv`, `data/clean/rapport_qualite.csv` (et `rapport_qualite.md`). Les données à diffusion restreinte sont donc déjà dans le commit distant.
- Aucune action : historique non réécrit, aucun push.

### A11 — Recommandation, aucune action effectuée
`.venv` (plusieurs centaines de Mo, des milliers de fichiers) et `.env` (mot de passe de développement) se trouvent dans un dossier synchronisé par OneDrive.

Étapes manuelles proposées à Saliou :
1. Créer `C:\dev\` s'il n'existe pas.
2. Créer le nouvel environnement :

```bash
py -3.14 -m venv C:\dev\agroprevision-venv
```

3. L'activer, puis réinstaller les dépendances de l'hôte (celles actuellement installées, dont celles de `requirements.txt` ; voir la question 3) :

```bash
C:\dev\agroprevision-venv\Scripts\activate
```

```bash
pip install -r requirements.txt
```

4. Vérifier avec `python -m pytest -q`.
5. Supprimer lui-même l'ancien `.venv` du dossier OneDrive.
6. Pour `.env` : le garder hors synchronisation (OneDrive → « Libérer de l'espace » ne suffit pas) ou le déplacer hors de OneDrive et l'indiquer à Docker Compose (`--env-file`).

L'environnement de référence reste de toute façon l'image Docker (D-18).

### A12 — `git log origin/main..HEAD --oneline`

```
39a7bcd US12: ordre des imports du test des partitions (ruff I001)
bb1adeb US01: script d'installation du hook pre-push et limites du garde-fou documentées
d4d50f8 US06: R05b lève une erreur claire si une année aberrante n'a pas de date de semis
c9f745d US05: R03b ne remplace plus la région par NaN quand le département manque
1e53962 US12: ensembles S et R sans l'année sèche 2023 pour le réglage du protocole D
4bdb684 US12: test du manifeste corrigé (comparaison du contenu, manifeste écrit en CRLF)
bebd253 US12: addendum d'empreintes et test du manifeste reconstruit
afdf85d US02: jours de la semaine corrigés dans le calendrier (25/10/2026 = dimanche)
2b3ad25 US02: calendrier réel jusqu'au 09/11/2026 et renvoi depuis le plan
c627504 Audit initial, décisions D-01/02/03/18/25 et nettoyage complété (sprint 1, local)
```

Les commits plus récents que celui-ci (ce rapport et la consigne) suivent. Aucun commit existant n'a été amendé ni réécrit. Correspondance des stories choisie par moi : A1 → US02 (cadrage) ; A2, A3 → US12 (protocole) ; A4 → US05 (libellés) ; A5 → US06 (imputation de la date) ; A6 → US01 (environnement).

## Questions pour Saliou

1. **Visibilité du dépôt** : `saliou489/agroprevision` est-il privé, et l'enseignant y a-t-il accès en lecture ? Aucun push n'est possible avant ta confirmation (création de `docs/PUBLICATION_AUTORISEE` par toi seul).
2. **Données déjà publiées** : dépôt privé confirmé ? Les données de diffusion restreinte sont déjà publiées dans `58a0d23` (`data/raw/*.csv` et `data/clean/*.csv`). Si le dépôt a été public, faut-il une action de ta part ? Je n'ai rien réécrit.
3. **`requirements.txt`** : le supprimer (avec `git rm`) maintenant que `requirements.in` et `requirements.lock` font foi ? Il est seulement cité dans l'audit, mais il sert peut-être encore à réinstaller le `.venv` de l'hôte.
4. **Calendrier** : valides-tu `docs/plan_calendrier_09-11.md` ? Comment le relier aux trois sprints Jira imposés par le CdC (noms « AGRO Sprint 1/2/3 », §11.4) ? Le corpus RAG (US20), prévu au sprint 1 par le CdC, est placé ici le 04/11.
5. **LLM** (question déjà connue, non tranchée) : ta préférence notée est Gemini par API gratuite avec Ollama en repli local. D-02 décide pourtant un LLM local, et ENF-04 et ENF-08 encadrent l'envoi vers un LLM hébergé. À arbitrer par toi.
6. **D-28 et D-43** (rappel) : définition de la « première réponse » pour ENF-02, et pratiques culturales connues à la décade 7.
