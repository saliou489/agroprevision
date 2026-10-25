"""Installe le garde-fou de publication (décision D-25) dans .git/hooks/.

Le dossier .git/hooks n'est pas versionné : après un clone, ou si le hook a disparu,
relancer :  python scripts/installer_hooks.py
"""

import shutil
import stat
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SOURCE = RACINE / "scripts" / "hooks" / "pre-push"


def installer(racine: Path = RACINE) -> Path:
    """Copie le hook pre-push dans le dossier de hooks du dépôt et le rend exécutable."""
    dossier = subprocess.run(["git", "rev-parse", "--git-path", "hooks"], cwd=racine,
                             capture_output=True, text=True, check=True).stdout.strip()
    cible = (racine / dossier).resolve() / "pre-push"
    cible.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, cible)
    cible.chmod(cible.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return cible


if __name__ == "__main__":
    chemin = installer(Path(sys.argv[1]) if len(sys.argv) > 1 else RACINE)
    print(f"Hook pre-push installé : {chemin}")
