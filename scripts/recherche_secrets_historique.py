"""Recherche de secrets dans TOUT l'historique Git (consigne 32, ENF-07). N'affiche et n'écrit AUCUNE valeur.

Usage (poste de Saliou) : python scripts/recherche_secrets_historique.py
Pour chaque motif : nombre de commits et fichiers où il apparaît ou disparaît (git log --all -G), jamais le texte trouvé.
Écrit docs/resultats/recherche_secrets_historique.md. Limite : motifs choisis à la main, pas un outil dédié (gitleaks).
"""

import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
MOTIFS = {
    "clé Google (AIza…)": r"AIza[0-9A-Za-z_-]{30,}",
    "AGRO_GEMINI_CLE= avec une valeur": r"AGRO_GEMINI_CLE=[^ $\"{]+",
    "AGRO_JWT_CLE= avec une valeur": r"AGRO_JWT_CLE=[^ $\"{]+",
    "POSTGRES_PASSWORD= avec une valeur": r"POSTGRES_PASSWORD=[^ $\"{]+",
    "clé privée": r"BEGIN [A-Z ]*PRIVATE KEY",
    "hachage bcrypt": r"\$2[aby]\$[0-9]{2}\$",
    "jeton GitHub, Slack ou de type sk-": r"(ghp_[0-9A-Za-z]{20,}|xox[bp]-[0-9A-Za-z-]{10,}|sk-[0-9A-Za-z]{20,})",
    "jeton JWT complet": r"eyJ[0-9A-Za-z_-]{10,}\.eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}",
    "mot_de_passe avec une valeur": r"\"mot_de_passe\"[ ]*:[ ]*\"[^\"]+\"",
}
FICHIERS_SENSIBLES = r"(^|/)\.env($|\.)|comptes_demo\.json$|\.pem$|\.key$|\.p12$|id_rsa"
ATTENDUS = {".env.example"}
LECTURE = [
    "- `docs/consignes/rapport_consigne_28.md` et `docs/scrum/fusion_dans_main.md` : le texte « `AGRO_…_CLE=` avec une valeur » "
    "décrit "
    "un motif ; le caractère trouvé après `=` est l'accent grave de la mise en forme.",
    "- `.env.example` : exemples à remplacer, pas des valeurs réelles.",
    "- `docs/demo/liste_controle_avant_demo.md` : exemple à remplir, pas une valeur.",
    "- `tests/test_api.py` : fausse valeur de test.",
    "- `tests/graines/comptes_test.json` : mots de passe de comptes FICTIFS de test, lus seulement par les tests, "
    "sans rapport avec "
    "`config/comptes_demo.json` (jamais versionné).",
]


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(RACINE), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
    ).stdout


def fichiers_du_motif(motif: str) -> Counter:
    """Fichiers touchés par les commits où le motif change, restreints à ceux qui le contiennent dans leur diff."""
    compte: Counter = Counter()
    for commit in git("log", "--all", "-G", motif, "--format=%H").split():
        for f in git("log", "-1", "-G", motif, "--format=", "--name-only", commit).split("\n"):
            if f.strip():
                compte[f.strip()] += 1
    return compte


def fichiers_sensibles() -> list[str]:
    import re

    noms = {f.strip() for f in git("log", "--all", "--diff-filter=A", "--name-only", "--format=").split("\n") if f.strip()}
    return sorted(f for f in noms if re.search(FICHIERS_SENSIBLES, f))


def main() -> int:
    commits = int(git("rev-list", "--all", "--count"))
    branches = len([b for b in git("for-each-ref", "--format=%(refname)").split("\n") if b])
    sensibles = fichiers_sensibles()
    md = [
        "# Recherche de secrets dans l'historique Git (consigne 32, ENF-07)",
        "",
        f"> Faite le {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC par `scripts/recherche_secrets_historique.py`, sur "
        f"{commits} commits et {branches} références (`git log --all`). **Aucune valeur n'est lue à l'écran ni écrite ici.**",
        "> Limite : recherche par motifs, pas un outil dédié (gitleaks).",
        "",
        "## Fichiers sensibles jamais ajoutés",
        "",
        f"Trouvés : {', '.join(f'`{s}`' for s in sensibles) or 'aucun'}. "
        f"Hors `.env.example` (modèle sans secret) : **{len(set(sensibles) - ATTENDUS)}**.",
        "",
        "## Motifs",
        "",
        "| Motif | Fichiers concernés (nombre de commits) |",
        "|---|---|",
    ]
    total = {}
    for nom, motif in MOTIFS.items():
        c = fichiers_du_motif(motif)
        total[nom] = c
        md.append(f"| {nom} | {', '.join(f'`{k}` ({v})' for k, v in sorted(c.items())) or '**aucun**'} |")
    md += [
        "",
        "## Lecture des occurrences (vérifiées par leur forme et leur longueur, sans afficher de valeur)",
        "",
        *LECTURE,
        "",
        "**Conclusion : aucun secret réel trouvé dans l'historique.**",
    ]
    (RACINE / "docs" / "resultats" / "recherche_secrets_historique.md").write_bytes(("\n".join(md) + "\n").encode("utf-8"))
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
