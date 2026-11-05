"""Mesure hors ligne de la recherche « v2 » (consigne 25, D-91). Aucun LLM, aucun réseau.

Usage (dans Docker) :  python scripts/mesurer_recherche_v2.py
Construit un index temporaire par variante dans artefacts/index_v2/<variante>/ (l'index servi n'est pas touché),
puis mesure, pour les 16 questions de corpus de référence et les 6 questions de contrôle, si le document attendu
est dans les 3 premiers passages (métrique de eval-v1, filtre de culture de l'assistant, seuil 0,80 inchangé).
Variantes : v1 ; (a) nettoyage des mots illisibles ; (b) passages de 150 à 250 mots ; (c) titre en tête du texte
encodé ; v2 = a + b + c. Sortie : docs/resultats/recherche_v2_mesures.md et .json.
MESURE OPTIMISTE : les questions Q08, Q13 et Q17 ont servi à choisir les changements.
"""

from __future__ import annotations

import csv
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

from evaluer_questions_reference import culture_de, documents_attendus  # noqa: E402

from agroprevision.rag.corpus import (  # noqa: E402
    PART_ILLISIBLE_MAX,
    RECOUVREMENT,
    Document,
    Passage,
    decouper,
    documents_admis,
    extraire,
    part_illisible,
    sans_mots_illisibles,
)
from agroprevision.rag.index import construire_index, rechercher  # noqa: E402

MOTS_V1 = (300, 500)                                     # découpage de la v1 (eval-v1), figé ici pour la comparaison
VARIANTES: dict[str, dict[str, Any]] = {
    "v1": {"nettoyage": False, "mots": MOTS_V1, "titre": False},
    "a_nettoyage": {"nettoyage": True, "mots": MOTS_V1, "titre": False},
    "b_passages_courts": {"nettoyage": False, "mots": (150, 250), "titre": False},
    "c_titre_en_tete": {"nettoyage": False, "mots": MOTS_V1, "titre": True},
    "v2": {"nettoyage": True, "mots": (150, 250), "titre": True},
}
CIBLES = ("Q08", "Q13", "Q17")
CHOISIE = "b_passages_courts"   # D-91 (PROPOSÉE) : le plus petit changement qui atteint le meilleur score


def passages_de(documents: list[Document], options: dict[str, Any]) -> tuple[list[Passage], int]:
    """Découpage d'une variante ; exclusion des passages illisibles à plus de 10 % (D-81), comme en v1."""
    tous: list[Passage] = []
    for d in documents:
        if d.sans_texte:
            continue
        pages = [sans_mots_illisibles(p) for p in d.pages] if options["nettoyage"] else d.pages
        copie = Document(d.doc_id, d.titre, d.editeur, d.date, d.url, d.culture, d.chemin, pages, d.pages_sans_texte)
        tous += decouper(copie, options["mots"][0], options["mots"][1], RECOUVREMENT)
    gardes = [p for p in tous if part_illisible(p.texte) <= PART_ILLISIBLE_MAX]
    return gardes, len(tous) - len(gardes)


def mesurer(questions: list[dict[str, str]], recherche: Any) -> dict[str, dict[str, Any]]:
    """Trouvée = TOUS les documents attendus dans les 3 premiers, même règle que eval-v1 (corrigé en consigne 26)."""
    resultats = {}
    for q in questions:
        attendus = documents_attendus(q)
        r = recherche(q["question"], culture_de(q))
        trouves = [p["doc_id"] for p in r["passages"]]
        pages = [f"{p['doc_id']} p. {p['page_debut']}-{p['page_fin']}" for p in r["passages"] if p["doc_id"] in attendus]
        resultats[q["id"]] = {"attendus": attendus, "top3": trouves, "refus": r["refus"],
                              "trouve": set(attendus) <= set(trouves), "pages_du_document_attendu": pages,
                              "score_1er": r["passages"][0]["score"] if r["passages"] else None}
    return resultats


def charger(chemin: Path) -> list[dict[str, str]]:
    return [q for q in csv.DictReader(chemin.open(encoding="utf-8")) if documents_attendus(q)]


def rapport(mesures: dict[str, Any]) -> str:
    noms = list(mesures)
    md = ["# Recherche v2 : mesures hors ligne (générées)", "",
          "> Généré par `scripts/mesurer_recherche_v2.py`. **Mesure optimiste : les trois questions Q08, Q13 et Q17 ont "
          "servi à régler.** Métrique de eval-v1 : document attendu dans les 3 premiers passages (filtre de culture de "
          "l'assistant, seuil 0,80). Les questions de contrôle (C01 à C06, à valider par Saliou) n'ont servi à rien choisir.",
          "", "| Variante | Passages | Exclus (illisibles) | Référence (sur 16) | Contrôle (sur 6) |", "|---|---|---|---|---|"]
    for n in noms:
        m = mesures[n]
        md.append(f"| {n} | {m['n_passages']} | {m['exclus']} | {sum(x['trouve'] for x in m['reference'].values())} | "
                  f"{sum(x['trouve'] for x in m['controle'].values())} |")
    for jeu, titre in (("reference", "Questions de référence"), ("controle", "Questions de contrôle (à valider par Saliou)")):
        md += ["", f"## {titre} : document attendu dans les 3 premiers (oui / non)", "",
               "| Question | " + " | ".join(noms) + " |", "|---|" + "---|" * len(noms)]
        for qid in mesures[noms[0]][jeu]:
            cellules = []
            for n in noms:
                x = mesures[n][jeu][qid]
                cellules.append(("oui" if x["trouve"] else "**non**") + (" (refus)" if x["refus"] else ""))
            md.append(f"| {qid} | " + " | ".join(cellules) + " |")
    md += ["", f"## Pages citées du document attendu (v1 puis variante retenue : {CHOISIE})", "",
           f"| Question | v1 | {CHOISIE} |", "|---|---|---|"]
    for qid in mesures["v1"]["reference"]:
        md.append(f"| {qid} | {', '.join(mesures['v1']['reference'][qid]['pages_du_document_attendu']) or '—'} | "
                  f"{', '.join(mesures[CHOISIE]['reference'][qid]['pages_du_document_attendu']) or '—'} |")
    regressions = [(n, q) for n in noms[1:] for q, x in mesures[n]["reference"].items()
                   if mesures["v1"]["reference"][q]["trouve"] and not x["trouve"]]
    md += ["", "## Régressions (réussie en v1, manquée dans la variante)", "",
           "\n".join(f"- {n} : {q}" for n, q in regressions) or "- aucune", ""]
    return "\n".join(md)


def main() -> int:  # pragma: no cover - vrais modèles (e5-small) et vrais PDF
    from agroprevision.rag.index import EncodeurE5
    documents = [extraire(d) for d in documents_admis(RACINE / "docs" / "rag" / "registre_sources.csv",
                                                      RACINE / "docs" / "rag" / "corpus")]
    reference = charger(RACINE / "docs" / "rag" / "questions_reference.csv")
    controle = charger(RACINE / "docs" / "rag" / "questions_controle_v2.csv")
    encodeur = EncodeurE5()
    mesures: dict[str, Any] = {}
    for nom, options in VARIANTES.items():
        passages, exclus = passages_de(documents, options)
        collection = construire_index(passages, encodeur, RACINE / "artefacts" / "index_v2" / nom, options["titre"])

        def recherche(q: str, c: str | None, col: Any = collection) -> dict:
            return rechercher(q, col, encodeur, culture=c)
        mesures[nom] = {"options": options, "n_passages": len(passages), "exclus": exclus,
                        "reference": mesurer(reference, recherche), "controle": mesurer(controle, recherche)}
        print(nom, len(passages), sum(x["trouve"] for x in mesures[nom]["reference"].values()),
              sum(x["trouve"] for x in mesures[nom]["controle"].values()))
    dossier = RACINE / "docs" / "resultats"
    (dossier / "recherche_v2_mesures.json").write_bytes(
        (json.dumps(mesures, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    (dossier / "recherche_v2_mesures.md").write_bytes(rapport(mesures).encode("utf-8"))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
