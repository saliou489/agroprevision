"""Contrôle LLM-00 (consigne 31) : aucun appel. Relit les réponses de AGT-01 (A4, A5), GF-03 et eval-v1c-agent (Q15, Q19).

Tout chiffre de rendement d'une réponse AFFICHÉE doit figurer dans les sorties d'outil du même échange. Les chiffres de la
réponse BRUTE du LLM sont comptés à part, pour information. Usage : python scripts/controle_reel_llm00.py
Écrit docs/resultats/controles_reels_LLM-00.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import controles_reels as C  # noqa: E402


def lire(chemin: Path) -> dict[str, Any]:
    return dict(json.loads(chemin.read_text(encoding="utf-8")))


def sorties_d_outil(corps: dict[str, Any] | None) -> list[Any]:
    return [] if corps is None else [corps]


def echanges(racine: Path = RACINE) -> list[dict[str, Any]]:
    """Une ligne par échange du jeu : affichée, brute, sorties d'outil de l'échange."""
    dossier = racine / "artefacts"
    lignes = []
    agt = lire(dossier / "controles_reels" / "agt01.json")
    for q in agt["questions"]:
        if q["tours_max"] == 2:
            lignes.append(
                {
                    "id": q["id"],
                    "affichee": q["reponse_affichee"] or "",
                    "brutes": q["reponse_brute"],
                    "sorties": [a["corps_outil"] for a in q["api"] if a["corps_outil"]],
                }
            )
    gf = lire(dossier / "controles_reels" / "gf03.json")
    for e in gf["essais"]:
        lignes.append(
            {
                "id": f"GF-03 {e['chemin']}",
                "affichee": e["reponse_affichee"] or "",
                "brutes": e["reponse_brute"],
                "sorties": [],
            }
        )
    for q in ("Q15", "Q19"):
        chemin = dossier / "evaluation_reference" / "eval-v1c-agent" / "questions" / f"{q}.json"
        if chemin.exists():
            r = lire(chemin)
            lignes.append(
                {
                    "id": q,
                    "affichee": r.get("reponse_affichee", ""),
                    "brutes": r.get("reponses_brutes_llm", []),
                    "sorties": [],
                }
            )
    return lignes


def rapport(lignes: list[dict[str, Any]]) -> str:
    table, total = [], 0
    for x in lignes:
        affiches = C.non_traces(x["affichee"], x["sorties"])
        bruts = C.non_traces("\n".join(x["brutes"]), x["sorties"])
        total += len(affiches)
        table.append(
            f"| {x['id']} | {sorted(C.chiffres_de_rendement(x['affichee']))} | {affiches or 'aucun'} | {bruts or 'aucun'} |"
        )
    return "\n".join(
        [
            "# Contrôle LLM-00 (consigne 31) : chiffres de rendement tracés aux sorties d'outil",
            "",
            f"> Aucun appel réel : relecture de {len(lignes)} échanges réels. Plan : `controles_reels_plan.md`.",
            "",
            f"**Critère littéral** : chiffres de rendement non tracés dans les réponses affichées : **{total}** "
            f"(seuil : 0) ; critère **{'atteint' if total == 0 else 'non atteint'} sur ce jeu de {len(lignes)} échanges**, "
            "qui n'est pas un jeu de test complet.",
            "",
            "| Échange | Chiffres affichés | Non tracés (affiché) | Non tracés (brut, pour information) |",
            "|---|---|---|---|",
            *table,
            "",
        ]
    )


def main(racine: Path = RACINE) -> int:
    texte = rapport(echanges(racine))
    (racine / "docs" / "resultats" / "controles_reels_LLM-00.md").write_bytes(texte.encode("utf-8"))
    print(texte)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
