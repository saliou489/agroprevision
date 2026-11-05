"""Contrôle du retour à la v1 (consigne 27) : comparaison à la colonne v1 notée, écart déclaré."""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import controler_index_servi as C  # noqa: E402


def test_comparaison_et_rapport():
    note = {"Q01": {"trouve": True, "top3": ["S08", "S09"]}, "Q08": {"trouve": False, "top3": ["S09"]}}
    pareil = C.comparer(note, {"Q01": {"trouve": True, "top3": ["S08", "S09"]}, "Q08": {"trouve": False, "top3": ["S09"]}})
    assert not any(x["ecart"] for x in pareil)
    autre = C.comparer(note, {"Q01": {"trouve": True, "top3": ["S09", "S08"]}, "Q08": {"trouve": True, "top3": ["S12"]}})
    assert [x["ecart"] for x in autre] == [True, True]
    texte = C.rapport({"reference": autre, "controle": pareil},
                      {"n_passages": 132, "empreinte_index_sha256": "249a3389"})
    assert "132 passages" in texte and "écarts (résultat ou documents du top 3) : 2." in texte
    assert "| Q08 | **non** | oui |" in texte
