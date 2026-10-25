# Préenregistrement des protocoles de validation

> Généré par `scripts/preenregistrer_partitions.py` le 2026-10-24, **avant tout entraînement de modèle**.
> Décision D-03 (24/10/2026). Toute modification ultérieure du manifeste invalide le préenregistrement :
> la commande `python scripts/preenregistrer_partitions.py --verifier` doit répondre IDENTIQUE au moment de l'évaluation finale.

| Élément | Valeur |
|---|---|
| Données source | `data/clean/parcelles_clean.csv` (SHA-256 `3a32db7c32dd6829d868385e996f22ba2542a235a2ccdc7cf9b1d6e8ff2a1268`) |
| Manifeste | `docs/protocoles/partitions.csv` (SHA-256 `a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058`) |
| Observations | 1500 ; exclues faute de cible exploitable : 32 (jamais imputées) |
| Plis spatiaux | 6 plis de 2 départements, affectation déterministe par taille (observations exploitables 2022-2024) |
| Plis aléatoires | KFold mélangé, graine 2026, sur les mêmes observations que S |

## Départements par pli (S et ST)

| Pli | Département |
|---|---|
| 1 | Guinguinéo |
| 1 | Kaolack |
| 2 | Birkelane |
| 2 | Gossas |
| 3 | Fatick |
| 3 | Nioro du Rip |
| 4 | Bambey |
| 4 | Koungheul |
| 5 | Diourbel |
| 5 | Foundiougne |
| 6 | Kaffrine |
| 6 | Mbacké |

## Populations par protocole et par pli

| Protocole | Pli | Apprentissage (obs.) | Test (obs.) | Années app. | Années test | Départements test | Parcelles test |
|---|---|---|---|---|---|---|---|
| T | — | 1101 | 367 | 2022, 2023, 2024 | 2025 | tous | 367 |
| D | — | 723 | 378 | 2022, 2024 | 2023 | tous | 378 |
| S | 1 | 922 | 179 | 2022, 2023, 2024 | 2022, 2023, 2024 | Guinguinéo, Kaolack | 82 |
| S | 2 | 910 | 191 | 2022, 2023, 2024 | 2022, 2023, 2024 | Birkelane, Gossas | 85 |
| S | 3 | 907 | 194 | 2022, 2023, 2024 | 2022, 2023, 2024 | Fatick, Nioro du Rip | 92 |
| S | 4 | 919 | 182 | 2022, 2023, 2024 | 2022, 2023, 2024 | Bambey, Koungheul | 81 |
| S | 5 | 924 | 177 | 2022, 2023, 2024 | 2022, 2023, 2024 | Diourbel, Foundiougne | 80 |
| S | 6 | 923 | 178 | 2022, 2023, 2024 | 2022, 2023, 2024 | Kaffrine, Mbacké | 80 |
| R | 1 | 917 | 184 | 2022, 2023, 2024 | 2022, 2023, 2024 | tous | 165 |
| R | 2 | 917 | 184 | 2022, 2023, 2024 | 2022, 2023, 2024 | tous | 169 |
| R | 3 | 917 | 184 | 2022, 2023, 2024 | 2022, 2023, 2024 | tous | 157 |
| R | 4 | 918 | 183 | 2022, 2023, 2024 | 2022, 2023, 2024 | tous | 156 |
| R | 5 | 918 | 183 | 2022, 2023, 2024 | 2022, 2023, 2024 | tous | 171 |
| R | 6 | 918 | 183 | 2022, 2023, 2024 | 2022, 2023, 2024 | tous | 169 |
| ST | 1 | 618 | 57 | 2022, 2023 | 2024 | Guinguinéo, Kaolack | 57 |
| ST | 2 | 615 | 66 | 2022, 2023 | 2024 | Birkelane, Gossas | 66 |
| ST | 3 | 611 | 65 | 2022, 2023 | 2024 | Fatick, Nioro du Rip | 65 |
| ST | 4 | 618 | 60 | 2022, 2023 | 2024 | Bambey, Koungheul | 60 |
| ST | 5 | 618 | 55 | 2022, 2023 | 2024 | Diourbel, Foundiougne | 55 |
| ST | 6 | 620 | 58 | 2022, 2023 | 2024 | Kaffrine, Mbacké | 58 |

## Lecture et limites

- **T** (principal) : prévision d'une campagne future pour des parcelles déjà connues (toutes les parcelles de 2025 apparaissent en 2022-2024). 2025 est exécuté une seule fois, à la fin.
- **D** : test rétrospectif sur l'année sèche ; **pas une simulation chronologique** (2024 est postérieure à 2023).
- **S** : généralisation à des départements non vus ; aucune parcelle ni département du pli de test dans l'apprentissage. Il sert aussi au réglage des hyperparamètres et à la calibration conforme.
- **R** : mêmes observations que S, découpe aléatoire ; mesure l'optimisme du découpage aléatoire.
- **ST** : 2022-2023 hors départements du pli -> 2024 des départements du pli ; 2025 non utilisé.
- Chaque protocole est exécuté en version d1-7 (opérationnelle) et en version complète (décision D-01).
