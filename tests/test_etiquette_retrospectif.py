"""DEC-D01 (consigne 32) : le fichier rétrospectif porte son étiquette ; les chiffres ne changent pas."""

import sys
from pathlib import Path

import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import etiqueter_retrospectif as E  # noqa: E402


def test_fichier_reel_etiquete_a_100_pourcent():
    table = pd.read_csv(E.FICHIER)
    assert len(table) > 0 and (table["etiquette"] == E.ETIQUETTE).all()
    assert "RÉTROSPECTIF" in E.ETIQUETTE and "," not in E.ETIQUETTE


def test_etiqueter_ajoute_la_colonne_sans_changer_les_chiffres_et_se_relance(tmp_path):
    f = tmp_path / "v.csv"
    f.write_bytes("protocole,rmse_d7\nR,0.2596\nS,0.2568\n".encode())
    assert E.main(f) == 0 and E.main(f) == 0
    assert f.read_bytes().decode("utf-8") == f"protocole,rmse_d7,etiquette\nR,0.2596,{E.ETIQUETTE}\nS,0.2568,{E.ETIQUETTE}\n"


def test_etiqueter_une_table():
    assert list(E.etiqueter(pd.DataFrame({"a": [1]})).columns) == ["a", "etiquette"]


def test_run_comparaison_ecrit_la_meme_etiquette():
    assert "etiqueter(v.round(4))" in (RACINE / "scripts" / "run_comparaison.py").read_text(encoding="utf-8")
