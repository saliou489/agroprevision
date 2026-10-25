"""Rapport de qualité HTML (EF-05, US08, livrable L2).

Une seule page autonome (aucune ressource externe) : règles appliquées avec lignes
touchées et exemple avant/après, puis statistiques avant/après par colonne
(manquants et plages de valeurs), et choix d'imputation documentés (D-24).
"""

from __future__ import annotations

from html import escape

import pandas as pd

COLONNES_NUMERIQUES = ["latitude", "longitude", "surface_ha", "pH_sol", "matiere_organique_pct",
                       "pluie_cumul_mm", "nb_jours_pluie", "pause_pluvio_max_j", "temp_max_moy_c",
                       "engrais_kg_ha", "rendement_t_ha"]

CHOIX_IMPUTATION = [
    ("rendement_t_ha (cible)",
     "Jamais imputé. Lignes sans rendement exploitable exclues de l'apprentissage et de l'évaluation (R12)."),
    ("type_sol, pH_sol, matiere_organique_pct",
     "Repris d'une autre campagne de la même parcelle, sauf conflit entre campagnes (R11, R11c)."),
    ("date_semis",
     "Date de la décade 1 du NDVI moins 1 jour : relation exacte vérifiée sur toutes les dates connues (R05b)."),
    ("engrais_kg_ha, variete",
     "Laissés manquants avec un indicateur (R13) ; imputés dans le pipeline de modèle avec des statistiques "
     "calculées sur l'apprentissage seulement, pour éviter toute fuite d'information."),
    ("pluie_cumul_mm (hors domaine)",
     "Laissée manquante : la pluie change d'une campagne à l'autre, aucune source fiable pour la reconstituer."),
    ("ndvi (nuages, hors domaine, implausible)",
     "Interpolation linéaire puis lissage Savitzky-Golay (N03) ; recalculés sur les seules "
     "décades 1 à 7 pour la prévision à date partielle (aucune fuite du futur)."),
]

STYLE = """
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;margin:2rem auto;max-width:1100px;padding:0 1rem}
body{color:#1d2433;background:#fff}
h1{font-size:1.6rem}h2{font-size:1.2rem;margin-top:2rem;border-bottom:2px solid #d8dee9;padding-bottom:.3rem}
table{border-collapse:collapse;width:100%;font-size:.88rem;margin:.6rem 0}
th,td{border:1px solid #d8dee9;padding:.35rem .5rem;text-align:left;vertical-align:top}
th{background:#eef2f7}td.n{text-align:right;font-variant-numeric:tabular-nums}
.zero{color:#7a8496}.note{color:#4c566a;font-size:.9rem}
"""


def _table(df: pd.DataFrame, numeriques: tuple[str, ...] = ()) -> str:
    entete = "".join(f"<th>{escape(str(c))}</th>" for c in df.columns)
    lignes = []
    for _, r in df.iterrows():
        cellules = []
        for c in df.columns:
            v = "" if pd.isna(r[c]) else r[c]
            classe = " class=\"n\"" if c in numeriques else ""
            cellules.append(f"<td{classe}>{escape(str(v))}</td>")
        lignes.append("<tr>" + "".join(cellules) + "</tr>")
    return f"<table><thead><tr>{entete}</tr></thead><tbody>{''.join(lignes)}</tbody></table>"


def manquants_avant_apres(avant: pd.DataFrame, apres: pd.DataFrame, colonnes: list[str]) -> pd.DataFrame:
    return pd.DataFrame({
        "colonne": colonnes,
        "manquants avant": [int(avant[c].isna().sum()) for c in colonnes],
        "manquants après": [int(apres[c].isna().sum()) for c in colonnes],
    })


def plages_avant_apres(avant: pd.DataFrame, apres: pd.DataFrame, colonnes: list[str]) -> pd.DataFrame:
    def stats(s: pd.Series) -> tuple[float, float, float]:
        s = pd.to_numeric(s, errors="coerce")
        return s.min(), s.median(), s.max()
    lignes = []
    for c in colonnes:
        a, b = stats(avant[c]), stats(apres[c])
        lignes.append({"colonne": c, "min avant": a[0], "médiane avant": a[1], "max avant": a[2],
                       "min après": b[0], "médiane après": b[1], "max après": b[2]})
    return pd.DataFrame(lignes).round(3)


def rapport_html(regles: pd.DataFrame, parcelles_brut: pd.DataFrame, parcelles: pd.DataFrame,
                 ndvi_brut: pd.DataFrame, ndvi: pd.DataFrame) -> str:
    """Construit la page HTML du rapport de qualité."""
    brut_dedup = parcelles_brut.drop_duplicates()   # « avant » comparable ligne à ligne
    regles = regles.rename(columns={"regle": "règle", "lignes_touchees": "lignes touchées",
                                    "exemple_avant": "exemple avant", "exemple_apres": "exemple après"})
    total = int(regles.loc[~regles["règle"].isin(["N02", "N03", "R12", "R12b", "R13", "R11c"]), "lignes touchées"].sum())
    volumes = pd.DataFrame({
        "fichier": ["parcelles × campagnes", "séries NDVI"],
        "lignes avant": [len(parcelles_brut), len(ndvi_brut)],
        "lignes après": [len(parcelles), len(ndvi)],
    })
    colonnes_parcelles = [c for c in parcelles_brut.columns if parcelles_brut[c].isna().any() or parcelles[c].isna().any()]
    corps = [
        "<h1>Rapport de qualité des données — AgroPrévision</h1>",
        "<p class=\"note\">Livrable L2 (EF-05). Généré par <code>python scripts/run_cleaning.py</code>. "
        "Données fictives fournies par le maître d'ouvrage (AO-ASA-2026-02).</p>",
        "<h2>1. Volumes</h2>", _table(volumes, ("lignes avant", "lignes après")),
        f"<p>Valeurs ou lignes corrigées, invalidées ou complétées (somme des règles R01 à R11 et N01 à N01b, "
        f"hors indicateurs et comblement des lacunes nuageuses) : <strong>{total}</strong>. "
        "Ce total diffère du décompte des anomalies de l'audit, qui compte aussi les manquants laissés tels quels.</p>",
        "<h2>2. Règles appliquées</h2>", _table(regles, ("lignes touchées",)),
        "<h2>3. Valeurs manquantes avant / après (parcelles, après suppression des doublons)</h2>",
        _table(manquants_avant_apres(brut_dedup, parcelles, colonnes_parcelles), ("manquants avant", "manquants après")),
        "<h2>4. Plages de valeurs avant / après</h2>",
        "<p class=\"note\">Les valeurs « avant » extrêmes signalent les erreurs d'unité et les valeurs hors domaine.</p>",
        _table(plages_avant_apres(brut_dedup, parcelles, COLONNES_NUMERIQUES),
               tuple(c for c in ["min avant", "médiane avant", "max avant", "min après", "médiane après", "max après"])),
        "<h2>5. NDVI avant / après</h2>",
        _table(pd.DataFrame({
            "mesure": ["valeurs NDVI manquantes", "NDVI hors [-1 ; 1]", "NDVI négatifs", "valeurs reconstruites manquantes"],
            "avant": [int(ndvi_brut["ndvi"].isna().sum()), int(((ndvi_brut["ndvi"] < -1) | (ndvi_brut["ndvi"] > 1)).sum()),
                      int((ndvi_brut["ndvi"] < 0).sum()), "—"],
            "après": [int(ndvi["ndvi"].isna().sum()), int(((ndvi["ndvi"] < -1) | (ndvi["ndvi"] > 1)).sum()),
                      int((ndvi["ndvi"] < 0).sum()), int(ndvi["ndvi_interp"].isna().sum())],
        }), ("avant", "après")),
        "<h2>6. Choix d'imputation</h2>", _table(pd.DataFrame(CHOIX_IMPUTATION, columns=["colonne", "traitement"])),
    ]
    return ("<!doctype html>\n<html lang=\"fr\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>Rapport de qualité</title><style>{STYLE}</style></head><body>"
            + "\n".join(corps) + "</body></html>\n")
