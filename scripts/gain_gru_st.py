"""Gain du GRU sur ST par rapport aux références (consigne 31), sans ré-entraîner.

Usage (Docker) : python scripts/gain_gru_st.py
Prédictions : GRU sur ST dans US17_predictions_calibrees.csv ; références sur ST dans US16_predictions_hors_pli.csv.
Même fonction et mêmes paramètres qu'US16 (gain_relatif_bootstrap, 2 000 tirages, graine 42, grappes = parcelles et
départements). Contrôle : la même procédure doit retrouver le gain du Ridge sur ST publié dans US16_gain_reference.csv.
Sorties : docs/resultats/US16_gain_gru_st.csv et .md ; US16_gain_reference.csv n'est pas modifié.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.models.comparaison import gain_relatif_bootstrap  # noqa: E402

RES = RACINE / "docs" / "resultats"
REFERENCES = ("reference_culture", "reference_departement_culture")
TOLERANCE_POINTS = 0.1  # prédictions relues arrondies à 4 décimales : le contrôle admet 0,1 point d'écart


def lignes(modele: str, source: pd.DataFrame, predictions: pd.DataFrame, grappes: dict[str, pd.Series]) -> list[dict]:
    m = source[(source["modele"] == modele) & (source["protocole"] == "ST")].set_index("id_obs")
    sortie = []
    for ref in REFERENCES:
        r = predictions[(predictions["modele"] == ref) & (predictions["protocole"] == "ST")].set_index("id_obs")
        for nom, g in grappes.items():
            sortie.append(
                {"protocole": "ST", "modele": modele, "reference": ref, "grappes": nom} | gain_relatif_bootstrap(m, r, g)
            )
    return sortie


def calculer(
    p16: pd.DataFrame, p17: pd.DataFrame, manifeste: pd.DataFrame, publie: pd.DataFrame
) -> tuple[pd.DataFrame, float]:
    """Gains du GRU sur ST ; écart maximal (points) entre le Ridge recalculé et le Ridge publié."""
    grappes = {
        "parcelle": manifeste.set_index("id_obs")["parcelle_id"],
        "departement": manifeste.set_index("id_obs")["departement"],
    }
    gru = pd.DataFrame(lignes("gru", p17, p16, grappes))
    ridge = pd.DataFrame(lignes("ridge", p16, p16, grappes)).set_index(["reference", "grappes"])
    ref = publie[(publie["protocole"] == "ST") & (publie["modele"] == "ridge")].set_index(["reference", "grappes"])
    colonnes = ["gain_pct", "ic95_bas_pct", "ic95_haut_pct"]
    ecart = float((ridge[colonnes] - ref[colonnes]).abs().max().max())
    if ecart > TOLERANCE_POINTS:
        raise ValueError(f"le Ridge recalculé ne retrouve pas US16_gain_reference.csv (écart {ecart:.3f} point)")
    return gru, ecart


def rapport(gru: pd.DataFrame, ecart: float) -> str:
    md = [
        "# Gain du GRU sur ST par rapport aux références (consigne 31)",
        "",
        "> Généré par `scripts/gain_gru_st.py`, sans ré-entraîner. GRU : `US17_predictions_calibrees.csv` ; références : "
        "`US16_predictions_hors_pli.csv`.",
        "> Gain = 1 − RMSE du modèle / RMSE de la référence. Même fonction qu'US16 : 2 000 tirages, graine 42.",
        f"> Contrôle : la même procédure retrouve le gain du Ridge sur ST publié (écart maximal {ecart:.3f} point).",
        "",
        "| Référence | Grappes | Gain (%) | IC 95 % bas | IC 95 % haut | n grappes |",
        "|---|---|---|---|---|---|",
    ]
    md += [
        f"| {x.reference} | {x.grappes} | {x.gain_pct:.2f} | {x.ic95_bas_pct:.2f} | {x.ic95_haut_pct:.2f} | {x.n_grappes} |"
        for x in gru.itertuples()
    ]
    md += [
        "",
        "Sous ST, la référence département × culture se replie à 100 % sur la culture : les deux références sont identiques.",
        "",
    ]
    return "\n".join(md)


def main() -> int:  # pragma: no cover - lit et écrit les vrais fichiers
    gru, ecart = calculer(
        pd.read_csv(RES / "US16_predictions_hors_pli.csv"),
        pd.read_csv(RES / "US17_predictions_calibrees.csv"),
        pd.read_csv(RACINE / "docs" / "protocoles" / "partitions.csv"),
        pd.read_csv(RES / "US16_gain_reference.csv"),
    )
    gru.round(2).to_csv(RES / "US16_gain_gru_st.csv", index=False, lineterminator="\n")
    texte = rapport(gru, ecart)
    (RES / "US16_gain_gru_st.md").write_bytes(texte.encode("utf-8"))
    print(texte)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
