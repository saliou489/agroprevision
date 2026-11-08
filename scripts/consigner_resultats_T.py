"""Écrit docs/resultats/T_resultats.md (consigne 30) : recopie les résultats de T, tels quels, à côté de S, D et ST.

Usage (Docker) : python scripts/consigner_resultats_T.py
Ne lit que des fichiers de résultats déjà écrits : ni les données, ni un paquet, ni une prédiction de 2025.
Aucune décision, aucun verdict de matrice.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
RES = RACINE / "docs" / "resultats"
CULTURES = ("Arachide", "Maïs", "Mil", "Niébé", "Sorgho")
NOMS = {"principal_gru_tout": "Principal : GRU « tout »", "secondaire_gru_sans_parcelle": "Secondaire : GRU « sans parcelle »",
        "reference_culture": "Référence : culture", "reference_departement_culture": "Référence : département × culture"}
ABSENT = "non calculé"


def f(x: object, n: int = 4) -> str:
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "—"
    return f"{float(x):.{n}f}".replace(".", ",")


def tableau(entete: list[str], lignes: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(entete) + " |", "|" + "---|" * len(entete), *("| " + " | ".join(x) + " |" for x in lignes)]


def rapport(t: dict, culture: pd.DataFrame, us16: pd.DataFrame, us17: pd.DataFrame, us19: pd.DataFrame) -> str:
    r = t["resultats"]
    p, s = r["principal_gru_tout"], r["secondaire_gru_sans_parcelle"]
    ref_c, ref_dc = r["reference_culture"], r["reference_departement_culture"]
    md = ["# Résultats de l'évaluation unique sur T (2025)", "",
          "**T évaluée une seule fois le 06/11/2026 sur ordre écrit de Saliou ; aucun réglage après ce résultat.**", "",
          "> Recopié de `T_evaluation_unique.json` et `T_evaluation_unique_par_culture.csv` par "
          "`scripts/consigner_resultats_T.py`, sans interprétation.",
          f"> Exécution : {t['date_utc']}, commit `{t['commit'][:7]}`, manifeste `{t['sha_manifeste'][:8]}…`, "
          f"{t['n_test']} observations de test. Règle : {t['regle']}.",
          "> **Biais** et **erreur sur la production totale** : le script ne les calcule pas et n'a pas sauvegardé ses "
          "prédictions ; ils sont marqués « non calculé » (voir le rapport de la consigne 30).", "",
          "## 1. Total (toutes cultures)", ""]
    md += tableau(["Modèle", "n", "RMSE (t/ha)", "MAE (t/ha)", "R²", "Biais", "RMSE relatif (%)", "MAPE (%)",
                   "Couverture 80 % calibrée", "Couverture brute", "Largeur (t/ha)", "Pinball q10", "Pinball q50", "Pinball q90"],
                  [[NOMS[n], str(x["n_test"]), f(x["rmse"]), f(x["mae"]), f(x["r2"]), ABSENT, f(x["rmse_relatif_pct"], 2),
                    f(x["mape_pct"], 2), f(x.get("couverture_80")), f(x.get("couverture_80_brute")), f(x.get("largeur_80")),
                    f(x.get("pinball_q10")), f(x.get("pinball_q50")), f(x.get("pinball_q90"))] for n, x in r.items()])
    md += ["", "Production totale par coopérative (MET-06) : **non calculée** par le script.", "",
           "## 2. Gain sur les références (1 − RMSE modèle / RMSE référence ; IC 95 %, 2 000 tirages, grappes = parcelles)", ""]
    md += tableau(["Modèle", "Sur la référence culture (%)", "Sur la référence département × culture (%)"],
                  [[NOMS[n], *[f"{f(x[k]['gain_pct'], 1)} [{f(x[k]['ic95_bas_pct'], 1)} ; {f(x[k]['ic95_haut_pct'], 1)}]"
                                for k in ("gain_sur_reference_culture", "gain_sur_reference_departement_culture")]]
                   for n, x in (("principal_gru_tout", p), ("secondaire_gru_sans_parcelle", s))])
    md += ["", "## 3. Par culture", ""]
    for n in NOMS:
        md += [f"### {NOMS[n]}", ""]
        c = culture[culture["modele"] == n].set_index("culture")
        md += tableau(["Culture", "n", "RMSE", "MAE", "R²", "Biais", "RMSE relatif (%)", "MAPE (%)", "Couverture 80 %",
                       "Largeur"],
                      [[k, str(int(c.loc[k, "n_test"])), f(c.loc[k, "rmse"]), f(c.loc[k, "mae"]), f(c.loc[k, "r2"]), ABSENT,
                        f(c.loc[k, "rmse_relatif_pct"], 2), f(c.loc[k, "mape_pct"], 2), f(c.loc[k, "couverture_80"]),
                        f(c.loc[k, "largeur_80"])] for k in CULTURES])
        md.append("")

    def l16(modele: str, pr: str, cult: str = "toutes") -> pd.Series:
        return us16[(us16["modele"] == modele) & (us16["protocole"] == pr) & (us16["culture"] == cult)].iloc[0]

    def l17(pr: str, cult: str = "toutes") -> pd.Series:
        return us17[(us17["modele"] == "gru") & (us17["protocole"] == pr) & (us17["culture"] == cult)].iloc[0]

    md += ["## 4. À côté : protocoles S, D et ST (fichiers déjà produits, GRU « tout » sauf mention)", "",
           "Sources : `US16_comparaison.csv`, `US17_calibration_par_culture.csv`, `US19_ablation.csv`. Populations différentes : "
           "voir `docs/protocoles/preenregistrement.md`.", ""]
    lignes = [["T (2025)", str(p["n_test"]), f(p["rmse"]), f(p["mae"]), f(p["r2"]), f(p["rmse_relatif_pct"], 2),
               f(p["couverture_80"]), f(p["couverture_80_brute"]), f(p["largeur_80"]), f(ref_c["rmse"]), f(ref_dc["rmse"])]]
    for pr in ("S", "D", "ST"):
        g, c17 = l16("gru", pr), l17(pr)
        lignes.append([pr, str(int(g["n_test"])), f(g["rmse"]), f(g["mae"]), f(g["r2"]), f(g["rmse_relatif_pct"], 2),
                       f(c17["couverture_calibree"]), f(c17["couverture_brute"]), f(c17["largeur_calibree"]),
                       f(l16("reference_culture", pr)["rmse"]), f(l16("reference_departement_culture", pr)["rmse"])])
    md += tableau(["Protocole", "n", "RMSE", "MAE", "R²", "RMSE relatif (%)", "Couverture calibrée", "Couverture brute",
                   "Largeur calibrée", "RMSE réf. culture", "RMSE réf. dép. × culture"], lignes)
    md += ["", "RMSE et couverture calibrée par culture (GRU « tout ») :", ""]
    t_c = culture[culture["modele"] == "principal_gru_tout"].set_index("culture")
    md += tableau(["Culture", "T RMSE", "S RMSE", "D RMSE", "ST RMSE", "T couv.", "S couv.", "D couv.", "ST couv."],
                  [[k, f(t_c.loc[k, "rmse"]), *[f(l16("gru", pr, k)["rmse"]) for pr in ("S", "D", "ST")],
                    f(t_c.loc[k, "couverture_80"]), *[f(l17(pr, k)["couverture_calibree"]) for pr in ("S", "D", "ST")]]
                   for k in CULTURES])
    md += ["", "GRU « sans parcelle » (ablation US19) :", ""]
    ab = us19[(us19["modele"] == "gru") & (us19["configuration"] == "sans_parcelle")].set_index("protocole")
    md += tableau(["Protocole", "n", "RMSE", "Couverture calibrée", "Largeur calibrée"],
                  [["T (2025)", str(s["n_test"]), f(s["rmse"]), f(s["couverture_80"]), f(s["largeur_80"])],
                   *[[pr, str(int(ab.loc[pr, "n_test"])), f(ab.loc[pr, "rmse"]), f(ab.loc[pr, "couverture_80_cal"]),
                      f(ab.loc[pr, "largeur_80_cal"])] for pr in ("S", "D", "ST")]])
    seuil = 0.75 * ref_dc["rmse"]
    md += ["", "## 5. Critères chiffrés comparables (seuil et valeur mesurée, sans verdict)", "",
           "`docs/matrice_conformite.csv` n'est pas modifiée. Paquet principal.", ""]
    md += tableau(["Exigence", "Seuil ou attendu", "Valeur mesurée sur T"], [
        ["MET-01", "RMSE et MAE, global et par culture ; aucun seuil chiffré",
         f"RMSE {f(p['rmse'])} ; MAE {f(p['mae'])} ; par culture : § 3"],
        ["MET-02", "MAPE ou erreur relative ; aucun seuil chiffré",
         f"RMSE relatif {f(p['rmse_relatif_pct'], 2)} % ; MAPE {f(p['mape_pct'], 2)} %"],
        ["MET-03", "R² ; aucun seuil chiffré", f(p["r2"])],
        ["MET-04", "Pinball loss ; aucun seuil chiffré",
         f"q10 {f(p['pinball_q10'])} ; q50 {f(p['pinball_q50'])} ; q90 {f(p['pinball_q90'])}"],
        ["MET-05", "Couverture à 80 % : cible 76 à 84 %", f"{f(p['couverture_80'])} (brute {f(p['couverture_80_brute'])})"],
        ["MET-06", "Erreur sur la production totale par coopérative (t) ; aucun seuil chiffré", "non calculée par le script"],
        ["EF-13", "Couverture mesurée sur 2025 : cible 76 à 84 %", f"{f(p['couverture_80'])}"],
        ["INC-01", "Couverture 2025 et par culture rapportées ; pinball rapportée", "§ 1 et § 3"],
        ["OS3 (lecture D-05, à valider)", f"RMSE ≤ 0,75 × RMSE réf. département × culture, soit ≤ {f(seuil)}",
         f"{f(p['rmse'])} (gain {f(p['gain_sur_reference_departement_culture']['gain_pct'], 1)} %)"]])
    return "\n".join(md) + "\n"


def main() -> None:
    t = json.loads((RES / "T_evaluation_unique.json").read_text(encoding="utf-8"))
    texte = rapport(t, pd.read_csv(RES / "T_evaluation_unique_par_culture.csv"), pd.read_csv(RES / "US16_comparaison.csv"),
                    pd.read_csv(RES / "US17_calibration_par_culture.csv"), pd.read_csv(RES / "US19_ablation.csv"))
    (RES / "T_resultats.md").write_bytes(texte.encode("utf-8"))
    print(texte)


if __name__ == "__main__":
    main()
