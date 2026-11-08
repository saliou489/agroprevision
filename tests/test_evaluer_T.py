"""Le script d'évaluation finale refuse de tourner sans confirmation, ou une seconde fois, AVANT de lire
quoi que ce soit (aucune donnée n'est lue dans ces tests ; 2025 n'est jamais touchée). Le marqueur
« commence » est écrit avant la première lecture de données, « termine » à la fin."""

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


@pytest.mark.parametrize("etat", ["commence", "termine"])
def test_refus_si_marqueur_present_quel_que_soit_l_etat(tmp_path, monkeypatch, etat):
    marqueur = tmp_path / "T_deja_evalue.txt"
    T.verifier_autorisation(True, marqueur)                       # autorisé tant que le marqueur n'existe pas
    T.ecrire_marqueur(etat, {"commit": "abc"}, marqueur)
    assert marqueur.read_text(encoding="utf-8").startswith(f"etat: {etat}\n")
    assert "décision écrite de Saliou" in marqueur.read_text(encoding="utf-8")
    with pytest.raises(SystemExit, match=f"déjà été évalué.*{etat}"):
        T.verifier_autorisation(True, marqueur)
    monkeypatch.setattr(T, "MARQUEUR", marqueur)
    monkeypatch.setattr(T.pd, "read_csv", interdire_lecture)
    with pytest.raises(SystemExit, match="déjà été évalué"):
        T.main([T.DRAPEAU])


def test_commence_ne_remplace_jamais_un_marqueur(tmp_path):
    marqueur = tmp_path / "T_deja_evalue.txt"
    T.ecrire_marqueur("commence", {}, marqueur)
    with pytest.raises(FileExistsError):
        T.ecrire_marqueur("commence", {}, marqueur)               # création exclusive


def test_refus_sans_paquets_explicites(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "MARQUEUR", tmp_path / "absent.txt")
    monkeypatch.setattr(T.pd, "read_csv", interdire_lecture)
    monkeypatch.setattr(T, "charger", interdire_lecture)
    with pytest.raises(SystemExit, match="explicitement"):
        T.main([T.DRAPEAU])
    assert not (tmp_path / "absent.txt").exists()                 # refus avant le début : aucun marqueur


def test_marqueur_commence_ecrit_avant_la_premiere_lecture(tmp_path, monkeypatch):
    marqueur = tmp_path / "T_deja_evalue.txt"
    vu = []

    def faux_lecteur(*args, **kwargs):                            # faux lecteur de données : rien n'est lu
        vu.append(marqueur.read_text(encoding="utf-8") if marqueur.exists() else None)
        raise RuntimeError("arrêt simulé après le début")

    monkeypatch.setattr(T, "MARQUEUR", marqueur)
    monkeypatch.setattr(T, "charger", lambda chemin: object())
    monkeypatch.setattr(T, "verifier_paquet", lambda paquet, configuration: None)
    monkeypatch.setattr(T, "commit_git", lambda: "abcdef0")
    monkeypatch.setattr(T.pd, "read_csv", faux_lecteur)
    with pytest.raises(RuntimeError, match="arrêt simulé"):
        T.main([T.DRAPEAU, "--principal", "p", "--secondaire", "s"])
    assert vu and vu[0].startswith("etat: commence\n") and "principal: p" in vu[0] and "commit: abcdef0" in vu[0]
    with pytest.raises(SystemExit, match="commence"):              # échec après le début : pas de relance
        T.main([T.DRAPEAU, "--principal", "p", "--secondaire", "s"])


def test_marqueur_termine_et_seconde_execution_refusee():
    """Depuis le 06/11/2026 (consigne 30), T est évaluée : le marqueur dit « termine » et bloque toute relance."""
    assert T.MARQUEUR.read_text(encoding="utf-8").splitlines()[0] == "etat: termine"
    with pytest.raises(SystemExit, match="déjà été évalué"):
        T.verifier_autorisation(True)
