"""Le script d'évaluation finale refuse de tourner sans confirmation, ou une seconde fois, AVANT de lire
quoi que ce soit (aucune donnée n'est lue dans ces tests ; 2025 n'est jamais touchée)."""

import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import evaluer_T_unique as T  # noqa: E402


def interdire_lecture(*args, **kwargs):
    raise AssertionError("aucune donnée ne doit être lue avant les garde-fous")


def test_refus_sans_drapeau_avant_toute_lecture(monkeypatch):
    monkeypatch.setattr(T.pd, "read_csv", interdire_lecture)
    monkeypatch.setattr(T, "charger", interdire_lecture)
    with pytest.raises(SystemExit, match="non confirmée"):
        T.main([])


def test_refus_si_t_deja_evalue(tmp_path, monkeypatch):
    marqueur = tmp_path / "T_deja_evalue.txt"
    T.verifier_autorisation(True, marqueur)                       # autorisé tant que le marqueur n'existe pas
    marqueur.write_text("déjà fait\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="déjà été évalué"):
        T.verifier_autorisation(True, marqueur)
    monkeypatch.setattr(T, "MARQUEUR", marqueur)
    monkeypatch.setattr(T.pd, "read_csv", interdire_lecture)
    with pytest.raises(SystemExit, match="déjà été évalué"):
        T.main([T.DRAPEAU])


def test_refus_sans_paquets_explicites(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "MARQUEUR", tmp_path / "absent.txt")
    monkeypatch.setattr(T.pd, "read_csv", interdire_lecture)
    monkeypatch.setattr(T, "charger", interdire_lecture)
    with pytest.raises(SystemExit, match="explicitement"):
        T.main([T.DRAPEAU])


def test_marqueur_absent_dans_le_depot():
    assert not T.MARQUEUR.exists()                                # T n'a jamais été évalué
