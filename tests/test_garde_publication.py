"""Décision D-25 : aucun push tant que docs/PUBLICATION_AUTORISEE n'existe pas."""

import shutil
import subprocess
import sys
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


def test_installer_hooks_copie_le_hook_qui_refuse(tmp_path):
    sys.path.insert(0, str(HOOK.parents[1]))
    from installer_hooks import installer

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    cible = installer(tmp_path)
    assert cible.read_bytes() == HOOK.read_bytes()
    code = subprocess.run(["sh", str(cible), "origin", "url"], cwd=tmp_path, stdin=subprocess.DEVNULL,
                          capture_output=True).returncode
    assert code == 1
