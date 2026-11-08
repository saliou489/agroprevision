"""Contrôle D-90 (consigne 24) : page « Performance » contre MLflow, sur une base sqlite de test (même schéma
minimal que MLflow : runs, latest_metrics). Aucun réseau ; la vraie base n'est jamais modifiée."""

import shutil
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import controle_performance_mlflow as C  # noqa: E402

CSV = RACINE / "docs" / "resultats" / "US16_comparaison.csv"


def base(chemin, executions):
    con = sqlite3.connect(chemin)
    con.execute("CREATE TABLE runs (run_uuid TEXT, name TEXT, status TEXT, start_time INTEGER)")
    con.execute("CREATE TABLE latest_metrics (run_uuid TEXT, key TEXT, value REAL)")
    for i, (nom, statut, debut, metriques) in enumerate(executions):
        con.execute("INSERT INTO runs VALUES (?, ?, ?, ?)", (f"r{i}", nom, statut, debut))
        con.executemany("INSERT INTO latest_metrics VALUES (?, ?, ?)", [(f"r{i}", k, v) for k, v in metriques.items()])
    con.commit()
    con.close()


def test_identique_arrondi_ecart_absent(tmp_path):
    db = tmp_path / "mlflow.db"
    base(db, [("gru-tout-S-cqr", "FINISHED", 1, {"rmse_regroupe": 0.9, "couverture_brute": 0.7411}),     # ancienne
              ("gru-tout-S-cqr", "FINISHED", 2, {"rmse_regroupe": 0.25544, "couverture_brute": 0.7411}),  # dernière
              ("gru-tout-S-cqr", "FAILED", 3, {"rmse_regroupe": 0.1}),
              ("gru-tout-D-cqr", "FINISHED", 1, {"rmse_regroupe": 0.30})])
    r = {(x["modele"], x["protocole"], x["valeur"]): x for x in C.comparer(CSV, db)}
    assert r[("gru", "S", "rmse")]["verdict"] == "arrondi" and r[("gru", "S", "rmse")]["mlflow"] == 0.25544
    assert r[("gru", "S", "couverture_80")]["verdict"] == "identique"
    assert r[("gru", "D", "rmse")]["verdict"] == "écart"
    assert r[("ridge", "S", "rmse")]["verdict"] == "absent de MLflow"
    assert not any(x["protocole"] == "T" for x in r.values())
    texte = C.rapport(list(r.values()))
    assert "vrais écarts : 1" in texte and "| gru | D | `rmse` |" in texte


def test_main_ecrit_le_rapport_et_signale_un_ecart(tmp_path):
    (tmp_path / "docs" / "resultats").mkdir(parents=True)
    (tmp_path / "mlruns").mkdir()
    shutil.copyfile(CSV, tmp_path / "docs" / "resultats" / "US16_comparaison.csv")
    base(tmp_path / "mlruns" / "mlflow.db", [("gru-tout-D-cqr", "FINISHED", 1, {"rmse_regroupe": 0.30})])
    assert C.main(tmp_path) == 1
    sortie = tmp_path / "docs" / "resultats" / "controle_performance_mlflow.md"
    assert sortie.read_text(encoding="utf-8").startswith("# Contrôle D-90")
    base(tmp_path / "mlruns" / "vide.db", [])
    (tmp_path / "mlruns" / "mlflow.db").unlink()
    (tmp_path / "mlruns" / "vide.db").rename(tmp_path / "mlruns" / "mlflow.db")
    assert C.main(tmp_path) == 0
