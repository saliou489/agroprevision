"""Fiche de relecture des paquets désignés pour l'évaluation unique (D-57). LECTURE SEULE.

Usage (depuis la racine, dans Docker) :  python scripts/verifier_paquets_T.py
Lit UNIQUEMENT les métadonnées commitées (docs/modeles/<paquet>.json), la copie locale des métadonnées
et l'empreinte SHA-256 des octets de paquet.joblib (le modèle n'est PAS chargé), l'état Git, le marqueur
T_deja_evalue.txt et les empreintes des préenregistrements. Ne lit AUCUNE donnée (ni 2025 ni autre) et
ne lance JAMAIS evaluer_T_unique.py. Écrit docs/resultats/fiche_relecture_paquets_T.md ; code de sortie
1 si une vérification échoue.
"""

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.final import variables_du_modele  # noqa: E402

PAQUETS = {"gru-tout-2022-2024-8334c7d": "tout", "gru-sans_parcelle-2022-2024-8334c7d": "sans_parcelle"}  # D-57
EMPREINTES = {  # consignées dans CLAUDE.md et docs/protocoles/addendum_empreintes.md
    "docs/protocoles/partitions.csv": "a01ff80a5ef15edf074cd2373fbe068b28e4f976a805f332310057c10a2f2058",
    "docs/protocoles/preenregistrement_calibration.md": "0d837e12bbfef13f670783d64ce8416ef0f70e6f184930c7ed238f1f56ecf0fb",
    "docs/protocoles/preenregistrement_choix_modele.md": "fdefa30920695ff6b0f0c0af31f3a6b5e6f3f504fee35efbe553e5b65faefa77",
    "docs/protocoles/preenregistrement_ablation.md": "b3a2ed8e914c86639dcba6e1567bbfeb1237c7c92147bab5227646714cf9be94",
    "docs/protocoles/preenregistrement_variante_sans_parcelle.md":
        "8addda1d577b139a21f4a776b434708eeee009765d3999fcd93313669b73092b",
}
MARQUEUR = "docs/protocoles/T_deja_evalue.txt"
ANNEES = [2022, 2023, 2024]


def sha256(chemin: Path) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def git(racine: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-c", "safe.directory=*", "-C", str(racine), *args], capture_output=True, text=True)


def verifier_paquet(nom: str, configuration: str, racine: Path = RACINE) -> list[tuple[str, bool, str]]:
    """(vérification, résultat, détail) pour un paquet désigné ; le modèle n'est jamais chargé."""
    lignes: list[tuple[str, bool, str]] = []
    commite = racine / "docs" / "modeles" / f"{nom}.json"
    if not commite.exists():
        return [("métadonnées commitées présentes", False, f"{commite.relative_to(racine)} absent")]
    meta = json.loads(commite.read_text(encoding="utf-8"))
    suivi = git(racine, "ls-files", "--error-unmatch", str(commite.relative_to(racine))).returncode == 0
    inchange = git(racine, "diff", "--quiet", "HEAD", "--", str(commite.relative_to(racine))).returncode == 0
    lignes.append(("métadonnées commitées et inchangées", suivi and inchange, f"docs/modeles/{nom}.json"))
    local = racine / "artefacts" / nom
    copie = local / "metadonnees.json"
    lignes.append(("copie locale des métadonnées identique",
                   copie.exists() and json.loads(copie.read_text(encoding="utf-8")) == meta,
                   "présente" if copie.exists() else "artefacts absents sur ce poste"))
    paquet = local / "paquet.joblib"
    sha = sha256(paquet) if paquet.exists() else "absent"
    lignes.append(("empreinte du paquet (octets, sans chargement)", sha == meta.get("sha256_paquet"),
                   f"{sha[:16]}… attendu {str(meta.get('sha256_paquet'))[:16]}…"))
    lignes.append(("modèle et configuration déclarés",
                   (meta.get("modele"), meta.get("configuration"), meta.get("version")) == ("gru", configuration, nom),
                   f"{meta.get('modele')} « {meta.get('configuration')} », version {meta.get('version')}"))
    lignes.append(("variables = déclaration de la configuration",
                   meta.get("variables") == variables_du_modele("gru", configuration),
                   f"{len(meta.get('variables', []))} variables"))
    annees = meta.get("annees_apprentissage")
    lignes.append(("années d'entraînement 2022 à 2024", annees == ANNEES and meta.get("jusqu_a_annee") is None,
                   f"{annees}, jusqu_a_annee = {meta.get('jusqu_a_annee')}"))
    lignes.append(("2025 absente", 2025 not in (annees or []) and "2025" not in json.dumps(meta.get("params", {})),
                   "aucune trace de 2025 dans les années ni les paramètres"))
    manifeste = "docs/protocoles/partitions.csv"
    lignes.append(("manifeste de l'entraînement = préenregistré",
                   meta.get("empreintes_entrees", {}).get(manifeste) == EMPREINTES[manifeste],
                   "empreinte notée à l'entraînement"))
    return lignes


def verifier_depot(racine: Path = RACINE) -> list[tuple[str, bool, str]]:
    lignes: list[tuple[str, bool, str]] = []
    modifies = git(racine, "status", "--porcelain", "--untracked-files=no").stdout.strip()
    lignes.append(("arbre Git propre (fichiers suivis)", modifies == "", modifies.replace("\n", " ; ") or "aucune modification"))
    lignes.append(("T jamais évalué (marqueur absent)", not (racine / MARQUEUR).exists(), MARQUEUR))
    for chemin, attendu in EMPREINTES.items():
        reel = sha256(racine / chemin) if (racine / chemin).exists() else "absent"
        lignes.append((f"empreinte de {Path(chemin).name}", reel == attendu, f"{reel[:16]}…"))
    base = "docs/protocoles/preenregistrement.md"
    inchange = git(racine, "diff", "--quiet", "HEAD", "--", base).returncode == 0
    dernier = git(racine, "log", "-1", "--format=%h %ad", "--date=short", "--", base).stdout.strip()
    lignes.append(("preenregistrement.md identique à sa version commitée", inchange,
                   f"aucune empreinte consignée ; dernier commit qui le touche : {dernier or 'inconnu'}"))
    return lignes


def fiche(resultats: dict[str, list[tuple[str, bool, str]]], commit: str) -> str:
    ok = all(r for lignes in resultats.values() for _, r, _ in lignes)
    texte = ["# Fiche de relecture des paquets pour l'évaluation unique (D-57)", "",
             f"> Produite le {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC par `python scripts/verifier_paquets_T.py`, "
             f"commit `{commit}`. **Lecture seule** : aucune donnée lue, aucun modèle chargé, `evaluer_T_unique.py` non lancé.",
             "", f"**Verdict : {'TOUT EST CONFORME' if ok else 'REFUS : au moins une vérification échoue'}.** "
             "À relire par Saliou juste avant de donner l'ordre de l'évaluation unique.", ""]
    for titre, lignes in resultats.items():
        texte += [f"## {titre}", "", "| Vérification | Résultat | Détail |", "|---|---|---|"]
        texte += [f"| {v} | {'oui' if r else '**NON**'} | {d} |" for v, r, d in lignes] + [""]
    return "\n".join(texte)


def main() -> int:
    resultats = {f"Paquet {nom}": verifier_paquet(nom, conf) for nom, conf in PAQUETS.items()}
    resultats["Dépôt, marqueur et préenregistrements"] = verifier_depot()
    commit = git(RACINE, "rev-parse", "--short", "HEAD").stdout.strip()
    sortie = RACINE / "docs" / "resultats" / "fiche_relecture_paquets_T.md"
    sortie.write_text(fiche(resultats, commit), encoding="utf-8", newline="\n")
    echecs = [(t, v) for t, lignes in resultats.items() for v, r, _ in lignes if not r]
    print(sortie.read_text(encoding="utf-8"))
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
