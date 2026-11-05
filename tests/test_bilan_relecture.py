"""Bilan de la relecture (consigne 25) : comptes calculés sur les vraies fiches de Saliou, fiches jamais modifiées."""

import hashlib
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import bilan_relecture as B  # noqa: E402


def test_comptes_et_fiches_intactes(tmp_path):
    fiches = [RACINE / "docs" / "resultats" / f for f in B.FICHES]
    avant = [hashlib.sha256(f.read_bytes()).hexdigest() for f in fiches]
    lignes = B.lire()
    texte = B.bilan(lignes)
    assert len(lignes) == 20 and "**Exacte** : oui : 13 ; partielle : 2 ; non : 5." in texte
    non_oui = [r["id"] for r in lignes if r[B.EXACTE] != "oui"]
    assert non_oui == ["Q05", "Q08", "Q13", "Q14", "Q17", "Q19", "Q20"]
    assert [hashlib.sha256(f.read_bytes()).hexdigest() for f in fiches] == avant
    (tmp_path / "docs" / "resultats").mkdir(parents=True)
    for f in fiches:
        (tmp_path / "docs" / "resultats" / f.name).write_bytes(f.read_bytes())
    assert B.main(tmp_path) == 0 and (tmp_path / "docs" / "resultats" / "relecture_eval-v1_bilan.md").exists()
