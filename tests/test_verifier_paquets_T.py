"""Fiche de relecture des paquets pour T : conforme sur un paquet intact, refus si le paquet est altéré,
si la configuration ou les années diffèrent, ou si le marqueur existe. Lecture seule, aucune donnée lue."""

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import verifier_paquets_T as V  # noqa: E402

NOM = "gru-tout-2022-2024-8334c7d"


def interdire_lecture(*args, **kwargs):
    raise AssertionError("la fiche ne doit lire aucune donnée")


@pytest.fixture
def depot(tmp_path):
    """Dépôt Git minimal : métadonnées commitées du paquet principal, faux paquet et empreintes réelles."""
    (tmp_path / "docs" / "modeles").mkdir(parents=True)
    (tmp_path / "docs" / "protocoles").mkdir(parents=True)
    for chemin in list(V.EMPREINTES) + ["docs/protocoles/preenregistrement.md"]:
        shutil.copyfile(RACINE / chemin, tmp_path / chemin)
    octets = b"faux paquet pour le test"
    meta = json.loads((RACINE / "docs" / "modeles" / f"{NOM}.json").read_text(encoding="utf-8"))
    meta["sha256_paquet"] = hashlib.sha256(octets).hexdigest()
    (tmp_path / "docs" / "modeles" / f"{NOM}.json").write_text(json.dumps(meta), encoding="utf-8")
    (tmp_path / "artefacts" / NOM).mkdir(parents=True)
    (tmp_path / "artefacts" / NOM / "paquet.joblib").write_bytes(octets)
    (tmp_path / "artefacts" / NOM / "metadonnees.json").write_text(json.dumps(meta), encoding="utf-8")
    g = ["git", "-c", "user.name=test", "-c", "user.email=test@exemple.invalid", "-C", str(tmp_path)]
    subprocess.run(g + ["init", "-q"], check=True)
    subprocess.run(g + ["add", "docs"], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "init"], check=True)
    return tmp_path


def resultats(lignes):
    return {v: r for v, r, _ in lignes}


def test_paquet_intact_conforme(depot, monkeypatch):
    monkeypatch.setattr(pd, "read_csv", interdire_lecture)
    assert all(resultats(V.verifier_paquet(NOM, "tout", depot)).values())
    assert all(resultats(V.verifier_depot(depot)).values())


def test_refus_si_paquet_altere(depot):
    (depot / "artefacts" / NOM / "paquet.joblib").write_bytes(b"modifie")
    r = resultats(V.verifier_paquet(NOM, "tout", depot))
    assert r["empreinte du paquet (octets, sans chargement)"] is False
    texte = V.fiche({"Paquet": V.verifier_paquet(NOM, "tout", depot)}, "abc")
    assert "REFUS" in texte and "**NON**" in texte


def test_refus_si_configuration_ou_annees_differentes(depot):
    r = resultats(V.verifier_paquet(NOM, "sans_parcelle", depot))
    assert not r["modèle et configuration déclarés"] and not r["variables = déclaration de la configuration"]
    meta = json.loads((depot / "docs" / "modeles" / f"{NOM}.json").read_text(encoding="utf-8"))
    meta["annees_apprentissage"] = [2022, 2023, 2024, 2025]
    (depot / "docs" / "modeles" / f"{NOM}.json").write_text(json.dumps(meta), encoding="utf-8")
    r = resultats(V.verifier_paquet(NOM, "tout", depot))
    assert not r["années d'entraînement 2022 à 2024"] and not r["2025 absente"]
    assert not r["métadonnées commitées et inchangées"] and not r["copie locale des métadonnées identique"]


def test_refus_si_marqueur_ou_preenregistrement_modifie(depot):
    (depot / V.MARQUEUR).write_text("etat: commence\n", encoding="utf-8")
    (depot / "docs" / "protocoles" / "preenregistrement_ablation.md").write_text("modifié\n", encoding="utf-8")
    r = resultats(V.verifier_depot(depot))
    assert not r["T jamais évalué (marqueur absent)"] and not r["empreinte de preenregistrement_ablation.md"]
    assert not r["arbre Git propre (fichiers suivis)"]


def test_paquet_ou_metadonnees_absents(depot):
    assert V.verifier_paquet("inconnu", "tout", depot) == [
        ("métadonnées commitées présentes", False, "docs/modeles/inconnu.json absent")]
    shutil.rmtree(depot / "artefacts")
    r = resultats(V.verifier_paquet(NOM, "tout", depot))
    assert not r["copie locale des métadonnées identique"] and not r["empreinte du paquet (octets, sans chargement)"]


def test_ne_lance_jamais_l_evaluation():
    source = (RACINE / "scripts" / "verifier_paquets_T.py").read_text(encoding="utf-8")
    assert "import evaluer_T_unique" not in source and "read_csv" not in source and "charger(" not in source
