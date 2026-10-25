"""Décision D-25 : aucun push tant que docs/PUBLICATION_AUTORISEE n'existe pas."""

import shutil
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "scripts" / "hooks" / "pre-push"

pytestmark = pytest.mark.skipif(shutil.which("git") is None or shutil.which("sh") is None,
                                reason="git et sh nécessaires")


def lancer_hook(depot: Path) -> int:
    return subprocess.run(["sh", str(HOOK), "origin", "url"], cwd=depot, stdin=subprocess.DEVNULL,
                          capture_output=True).returncode


def test_push_refuse_sans_autorisation(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    assert lancer_hook(tmp_path) == 1


def test_push_accepte_apres_autorisation(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "PUBLICATION_AUTORISEE").write_text("2026-10-24 : dépôt privé vérifié\n")
    assert lancer_hook(tmp_path) == 0
