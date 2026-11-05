"""Contrôle du retour à la recherche v1 (consigne 27) : l'index servi, reconstruit, redonne-t-il les mesures de la v1 ?

Usage (dans Docker) :  python scripts/controler_index_servi.py
Mesure les 16 questions de corpus de référence et les 6 questions de contrôle sur l'index servi
(artefacts/index_rag), avec la règle de eval-v1 (tous les documents attendus dans les 3 premiers), et compare à
la colonne « v1 » de docs/resultats/recherche_v2_mesures.json. Aucun LLM, aucun réseau.
Sortie : docs/resultats/retour_v1_controle.md ; code 1 au moindre écart.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "scripts"))

import mesurer_recherche_v2 as M  # noqa: E402


def comparer(note: dict[str, dict[str, Any]], mesure: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"id": q, "note_v1": note[q]["trouve"], "index_reconstruit": mesure[q]["trouve"],
             "top3_note": note[q]["top3"], "top3_mesure": mesure[q]["top3"],
             "ecart": note[q]["trouve"] != mesure[q]["trouve"] or note[q]["top3"] != mesure[q]["top3"]}
            for q in note]


def rapport(lignes: dict[str, list[dict[str, Any]]], ingestion: dict[str, Any]) -> str:
    oui = lambda b: "oui" if b else "**non**"  # noqa: E731
    md = ["# Retour à la recherche v1 : contrôle de l'index servi (consigne 27)", "",
          "> Généré par `scripts/controler_index_servi.py`. Index reconstruit hors ligne avec `AGRO_RECHERCHE_VERSION` "
          f"par défaut (v1) : {ingestion['n_passages']} passages, empreinte `{ingestion['empreinte_index_sha256']}`. "
          "Comparé à la colonne v1 notée dans `docs/resultats/recherche_v2_mesures.json` (même règle que eval-v1 : "
          "tous les documents attendus dans les 3 premiers passages).", ""]
    for jeu, titre in (("reference", "Questions de référence (16)"), ("controle", "Questions de contrôle (6)")):
        jeu_l = lignes[jeu]
        md += [f"## {titre}", "",
               f"- Notée en v1 : {sum(x['note_v1'] for x in jeu_l)} ; index reconstruit : "
               f"{sum(x['index_reconstruit'] for x in jeu_l)} ; écarts (résultat ou documents du top 3) : "
               f"{sum(x['ecart'] for x in jeu_l)}.", "",
               "| Question | v1 notée | Index reconstruit | Documents du top 3 (reconstruit) | Écart |", "|---|---|---|---|---|"]
        md += [f"| {x['id']} | {oui(x['note_v1'])} | {oui(x['index_reconstruit'])} | {', '.join(x['top3_mesure'])} | "
               f"{'**oui**' if x['ecart'] else 'non'} |" for x in jeu_l] + [""]
    return "\n".join(md)


def main(racine: Path = RACINE) -> int:  # pragma: no cover - vrai modèle e5-small et vrai index
    from agroprevision.rag.index import EncodeurE5, ouvrir_index, rechercher
    collection, encodeur = ouvrir_index(racine / "artefacts" / "index_rag"), EncodeurE5()
    note = json.loads((racine / "docs" / "resultats" / "recherche_v2_mesures.json").read_text(encoding="utf-8"))["v1"]
    lignes = {}
    for jeu, fichier in (("reference", "questions_reference.csv"), ("controle", "questions_controle_v2.csv")):
        mesure = M.mesurer(M.charger(racine / "docs" / "rag" / fichier),
                           lambda q, c: rechercher(q, collection, encodeur, culture=c))
        lignes[jeu] = comparer(note[jeu], mesure)
    ingestion = json.loads((racine / "docs" / "resultats" / "US23_ingestion.json").read_text(encoding="utf-8"))
    texte = rapport(lignes, ingestion)
    (racine / "docs" / "resultats" / "retour_v1_controle.md").write_bytes(texte.encode("utf-8"))
    print(texte)
    return 1 if any(x["ecart"] for jeu_l in lignes.values() for x in jeu_l) else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
