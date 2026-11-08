"""Configuration commune des tests.

D-77 : le limiteur de débit partagé de la chaîne RAG est remplacé, pour chaque test, par un limiteur sans limite ;
aucun test n'attend une vraie minute. Les tests du limiteur injectent le leur (horloge et pause simulées)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agroprevision.rag import chaine  # noqa: E402


@pytest.fixture(autouse=True)
def limiteur_sans_attente(monkeypatch):
    monkeypatch.setattr(chaine, "LIMITEUR_PARTAGE", chaine.Limiteur(limite=10**9))
