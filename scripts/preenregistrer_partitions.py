"""Génère le manifeste préenregistré des protocoles de validation (décision D-03).

Usage (depuis la racine) :
    python scripts/preenregistrer_partitions.py            # crée le manifeste s'il n'existe pas
    python scripts/preenregistrer_partitions.py --verifier # recalcule et compare à l'existant
Le manifeste n'est jamais écrasé : un manifeste préenregistré est une preuve.
"""

import argparse
import sys
from datetime import date
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.partitions import N_PLIS, construire_manifeste, empreinte, ensembles  # noqa: E402

PROPRE = RACINE / "data" / "clean" / "parcelles_clean.csv"
DOSSIER = RACINE / "docs" / "protocoles"
MANIFESTE = DOSSIER / "partitions.csv"


def resume(parcelles: pd.DataFrame, m: pd.DataFrame) -> str:
    p = parcelles.set_index("id_obs")
    lignes = ["| Protocole | Pli | Apprentissage (obs.) | Test (obs.) | Années app. | Années test | Départements test "
              "| Parcelles test |",
              "|---|---|---|---|---|---|---|---|"]
    cas = [("T", None), ("D", None)] + [(pr, k) for pr in ("S", "R", "ST") for k in range(1, N_PLIS + 1)]
    for proto, pli in cas:
        app, test = ensembles(m, proto, pli)
        annees = lambda ids: ", ".join(str(a) for a in sorted(p.loc[ids, "annee"].unique()))  # noqa: E731
        deps = ", ".join(sorted(p.loc[test, "departement"].unique())) if proto in ("S", "ST") else "tous"
        lignes.append(f"| {proto} | {pli or '—'} | {len(app)} | {len(test)} | {annees(app)} | {annees(test)} | {deps} | "
                      f"{p.loc[test, 'parcelle_id'].nunique()} |")
    return "\n".join(lignes)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verifier", action="store_true")
    args = parser.parse_args()
    parcelles = pd.read_csv(PROPRE)
    m = construire_manifeste(parcelles)
    texte = m.to_csv(index=False, lineterminator="\n")

    if args.verifier or MANIFESTE.exists():
        identique = MANIFESTE.exists() and MANIFESTE.read_text(encoding="utf-8") == texte
        sha = empreinte(MANIFESTE) if MANIFESTE.exists() else "—"
        print(f"Manifeste {'IDENTIQUE' if identique else 'DIFFÉRENT'} du préenregistrement ; SHA-256 {sha}")
        sys.exit(0 if identique else 1)

    DOSSIER.mkdir(parents=True, exist_ok=True)
    MANIFESTE.write_text(texte, encoding="utf-8")
    exclus = int((~m["cible_exploitable"]).sum())
    plis = m.drop_duplicates("departement").sort_values(["pli_departement", "departement"])
    table_plis = "\n".join(f"| {r.pli_departement} | {r.departement} |" for r in plis.itertuples())
    (DOSSIER / "preenregistrement.md").write_text(f"""# Préenregistrement des protocoles de validation

> Généré par `scripts/preenregistrer_partitions.py` le {date.today().isoformat()}, **avant tout entraînement de modèle**.
> Décision D-03 (24/10/2026). Toute modification ultérieure du manifeste invalide le préenregistrement :
> la commande `python scripts/preenregistrer_partitions.py --verifier` doit répondre IDENTIQUE au moment de l'évaluation finale.

| Élément | Valeur |
|---|---|
| Données source | `data/clean/parcelles_clean.csv` (SHA-256 `{empreinte(PROPRE)}`) |
| Manifeste | `docs/protocoles/partitions.csv` (SHA-256 `{empreinte(MANIFESTE)}`) |
| Observations | {len(m)} ; exclues faute de cible exploitable : {exclus} (jamais imputées) |
| Plis spatiaux | {N_PLIS} plis de 2 départements, affectation déterministe par taille (observations exploitables 2022-2024) |
| Plis aléatoires | KFold mélangé, graine 2026, sur les mêmes observations que S |

## Départements par pli (S et ST)

| Pli | Département |
|---|---|
{table_plis}

## Populations par protocole et par pli

{resume(parcelles, m)}

## Lecture et limites

- **T** (principal) : prévision d'une campagne future pour des parcelles déjà connues
  (toutes les parcelles de 2025 apparaissent en 2022-2024). 2025 est exécuté une seule fois, à la fin.
- **D** : test rétrospectif sur l'année sèche ; **pas une simulation chronologique** (2024 est postérieure à 2023).
- **S** : généralisation à des départements non vus ; aucune parcelle ni département du pli de test dans l'apprentissage.
  Il sert aussi au réglage des hyperparamètres et à la calibration conforme.
- **R** : mêmes observations que S, découpe aléatoire ; mesure l'optimisme du découpage aléatoire.
- **ST** : 2022-2023 hors départements du pli -> 2024 des départements du pli ; 2025 non utilisé.
- Chaque protocole est exécuté en version d1-7 (opérationnelle) et en version complète (décision D-01).
""", encoding="utf-8")
    print(f"Manifeste écrit : {MANIFESTE} ({len(m)} lignes)")


if __name__ == "__main__":
    main()
