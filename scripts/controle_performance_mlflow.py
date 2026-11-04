"""Contrôle D-90 : valeurs de la page « Performance » (servies par /performance) comparées à MLflow.

Lit `docs/resultats/US16_comparaison.csv` avec la même fonction que l'API (charger_performance) et la base
MLflow `mlruns/mlflow.db` en lecture seule (sqlite, sans le paquet mlflow). Pour chaque valeur affichée (lignes
« toutes cultures ») qui a un équivalent de MÊME définition dans MLflow, on prend la DERNIÈRE exécution terminée
de même modèle, protocole et configuration :

| Valeur affichée | Métrique MLflow | Exécutions |
|---|---|---|
| RMSE regroupé hors pli (`rmse`) | `rmse_regroupe` | `<modèle>-tout-<protocole>-cqr` (US17) |
| RMSE moyen des plis (`rmse_moy_plis`) | `rmse_moy` | `<modèle>-<configuration>-<protocole>` (US13 à US15) |
| Couverture brute à 80 % (`couverture_80`) | `couverture_brute` | `<modèle>-tout-<protocole>-cqr` (US17) |

Verdict : « identique » (écart < 1e-9), « arrondi » (égal après arrondi de MLflow à 4 décimales, celles du
fichier), « écart » sinon ; « absent de MLflow » si aucune exécution ne correspond. Aucune valeur n'est inventée.
Sortie : docs/resultats/controle_performance_mlflow.md. 2025 (T) n'est jamais lue : le fichier ne la sert pas.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.api.performance import charger_performance  # noqa: E402

CONFIGURATION = {"reference_culture": "aucune", "reference_departement_culture": "aucune"}
COMPARAISONS = (("rmse", "rmse_regroupe", "{modele}-tout-{protocole}-cqr"),
                ("rmse_moy_plis", "rmse_moy", "{modele}-{configuration}-{protocole}"),
                ("couverture_80", "couverture_brute", "{modele}-tout-{protocole}-cqr"))


def derniere_valeur(con: sqlite3.Connection, nom_run: str, metrique: str) -> float | None:
    ligne = con.execute(
        "SELECT m.value FROM runs r JOIN latest_metrics m ON m.run_uuid = r.run_uuid "
        "WHERE r.name = ? AND r.status = 'FINISHED' AND m.key = ? ORDER BY r.start_time DESC LIMIT 1",
        (nom_run, metrique)).fetchone()
    return None if ligne is None else float(ligne[0])


def verdict(affichee: float, mlflow: float | None) -> str:
    if mlflow is None:
        return "absent de MLflow"
    if abs(affichee - mlflow) < 1e-9:
        return "identique"
    if abs(affichee - round(mlflow, 4)) < 1e-9:
        return "arrondi"
    return "écart"


def comparer(chemin_csv: Path, chemin_db: Path) -> list[dict[str, Any]]:
    servies = [ligne for ligne in charger_performance(chemin_csv)["lignes"] if ligne["culture"] == "toutes"]
    con = sqlite3.connect(f"file:{chemin_db}?mode=ro", uri=True)
    resultats = []
    try:
        for ligne in servies:
            for affichee, metrique, gabarit in COMPARAISONS:
                valeur = ligne.get(affichee)
                if valeur is None:
                    continue
                nom = gabarit.format(modele=ligne["modele"], protocole=ligne["protocole"],
                                     configuration=CONFIGURATION.get(ligne["modele"], "tout"))
                m = derniere_valeur(con, nom, metrique)
                resultats.append({"modele": ligne["modele"], "protocole": ligne["protocole"], "valeur": affichee,
                                  "affichee": valeur, "metrique_mlflow": metrique, "execution": nom, "mlflow": m,
                                  "verdict": verdict(valeur, m)})
    finally:
        con.close()
    return resultats


def rapport(resultats: list[dict[str, Any]]) -> str:
    compte = {v: sum(r["verdict"] == v for r in resultats) for v in ("identique", "arrondi", "écart", "absent de MLflow")}
    lignes = ["# Contrôle D-90 : page « Performance » contre MLflow", "",
              "> Généré par `scripts/controle_performance_mlflow.py` (lecture seule de `mlruns/mlflow.db`). "
              "Lignes « toutes cultures » des protocoles S, D, R et ST ; T n'est jamais servi.", "",
              f"- Valeurs comparées : {len(resultats)}.",
              f"- Identiques : {compte['identique']} ; égales après arrondi à 4 décimales : {compte['arrondi']} ; "
              f"vrais écarts : {compte['écart']} ; sans équivalent dans MLflow : {compte['absent de MLflow']}.", "",
              "| Modèle | Protocole | Valeur affichée | Page | Exécution MLflow | Métrique | MLflow | Verdict |",
              "|---|---|---|---|---|---|---|---|"]
    for r in resultats:
        m = "—" if r["mlflow"] is None else f"{r['mlflow']:.6f}"
        lignes.append(f"| {r['modele']} | {r['protocole']} | `{r['valeur']}` | {r['affichee']:.4f} | `{r['execution']}` | "
                      f"`{r['metrique_mlflow']}` | {m} | {r['verdict']} |")
    return "\n".join(lignes) + "\n"


def main(racine: Path = RACINE) -> int:
    resultats = comparer(racine / "docs" / "resultats" / "US16_comparaison.csv", racine / "mlruns" / "mlflow.db")
    texte = rapport(resultats)
    (racine / "docs" / "resultats" / "controle_performance_mlflow.md").write_bytes(texte.encode("utf-8"))
    print(texte.split("\n\n")[1] if "\n\n" in texte else texte)
    return 1 if any(r["verdict"] == "écart" for r in resultats) else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
