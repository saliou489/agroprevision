# Addendum au préenregistrement — empreintes (25/10/2026)

> Complète `preenregistrement.md` **sans le modifier**. Le manifeste `partitions.csv` est inchangé.

| Fichier | SHA-256 consigné le 24/10 | SHA-256 au 25/10 | Statut |
|---|---|---|---|
| `data/clean/parcelles_clean.csv` | `3a32db7c32dd6829d868385e996f22ba2542a235a2ccdc7cf9b1d6e8ff2a1268` | `3e6179cc67d02a804527d0c363c49ad1cc54d5478db1cb06e2143032798a4dd4` | changé (attendu) |
| `docs/protocoles/partitions.csv` (manifeste) | `a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058` | `a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058` | **identique** |

**Raison du changement** : `parcelles_clean.csv` a été régénéré le 25/10 par le nettoyage complété (étape E du plan) : région déduite du département (R03b), dates de semis reconstruites (R05b), nouveaux indicateurs (R11c, R12b, R13), fins de ligne normalisées.

**Le manifeste n'en dépend pas.** `construire_manifeste` n'utilise que cinq colonnes : `id_obs`, `parcelle_id`, `departement`, `annee` et `rendement_exploitable`. Aucune de ces colonnes n'a changé. Preuves :

- `python scripts/preenregistrer_partitions.py --verifier` répond IDENTIQUE le 25/10 ;
- le test `tests/test_partitions.py::test_manifeste_reconstruit_identique_au_preenregistrement` reconstruit le manifeste depuis le `parcelles_clean.csv` actuel. Il compare son **contenu ligne à ligne** à `partitions.csv` : le manifeste a été écrit sous Windows avec des fins de ligne CRLF, ce que `--verifier` traite de la même façon. Il vérifie **à part** que l'empreinte SHA-256 des octets préenregistrés vaut toujours `a01ff80a…2058` (depuis le commit `4bdb684`).

**Datation** : le manifeste a été généré le 24/10 et versionné dans le commit local `c627504` du 25/10. Aucun modèle n'avait été entraîné à cette date ; c'est toujours le cas à la date de cet addendum.

## Addendum du 27/10/2026 — préenregistrement de la calibration conforme

| Fichier | SHA-256 au 27/10 | Statut |
|---|---|---|
| `docs/protocoles/preenregistrement_calibration.md` | `0d837e12bbfef13f670783d64ce8416ef0f70e6f184930c7ed238f1f56ecf0fb` | préenregistré **avant** tout code d'US17 (consigne 08, étape D) |

`preenregistrement.md` et `partitions.csv` ne sont pas modifiés. Pour vérifier : `sha256sum docs/protocoles/preenregistrement_calibration.md`, avec des fins de ligne LF.

## Addendum du 27/10/2026 — préenregistrement de la règle de choix du modèle final

| Fichier | SHA-256 au 27/10 | Statut |
|---|---|---|
| `docs/protocoles/preenregistrement_choix_modele.md` | `fdefa30920695ff6b0f0c0af31f3a6b5e6f3f504fee35efbe553e5b65faefa77` | préenregistré **avant** tout code et tout résultat de calibration (US17) et avant l'exécution du GRU sur ST (consigne 10, étape B) |

`preenregistrement.md`, `preenregistrement_calibration.md` et `partitions.csv` ne sont pas modifiés. Pour vérifier : `sha256sum docs/protocoles/preenregistrement_choix_modele.md`, avec des fins de ligne LF.

## Addendum du 27/10/2026 — préenregistrement de l'étude d'ablation

| Fichier | SHA-256 au 27/10 | Statut |
|---|---|---|
| `docs/protocoles/preenregistrement_ablation.md` | `b3a2ed8e914c86639dcba6e1567bbfeb1237c7c92147bab5227646714cf9be94` | préenregistré **avant** tout code et tout calcul d'ablation (US19, consigne 11, étape D) |

Les autres préenregistrements et `partitions.csv` ne sont pas modifiés. Pour vérifier : `sha256sum docs/protocoles/preenregistrement_ablation.md`, avec des fins de ligne LF.

## Addendum du 28/10/2026 — déclaration de la variante « sans parcelle » pour T

| Fichier | SHA-256 au 28/10 | Statut |
|---|---|---|
| `docs/protocoles/preenregistrement_variante_sans_parcelle.md` | `8addda1d577b139a21f4a776b434708eeee009765d3999fcd93313669b73092b` | déclaré **avant** tout script qui touche T (consigne 12, étape B ; D-55) |

Les autres préenregistrements et `partitions.csv` ne sont pas modifiés. Pour vérifier : `sha256sum docs/protocoles/preenregistrement_variante_sans_parcelle.md`, avec des fins de ligne LF.
