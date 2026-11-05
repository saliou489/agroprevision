"""Comparaison des séries eval-v1 et eval-v2 (consigne 26), question par question, SANS juger le texte des réponses.

Usage (dans Docker) :  python scripts/comparer_series.py
Lit artefacts/evaluation_reference/<série>/resultats.json pour les deux séries (rien n'est modifié dans eval-v1).
Écrit docs/resultats/comparaison_eval-v1_eval-v2.md, puis ajoute en tête de la fiche de relecture eval-v2 la liste
« à relire en priorité » : questions non « exacte : oui » en v1, plus toute question dont le mode ou les documents
cités ont changé. Les textes ne sont pas strictement reproductibles (pas de température) : aucun verdict sur le texte.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import bilan_relecture as B  # noqa: E402

MARQUE_PRIORITE = "## À relire en priorité"
Q15 = "Q15"   # exacte « oui » en v1, mais exemple d'identifiant au mauvais format (liste de la consigne 26)


def charger(racine: Path, serie: str) -> dict[str, dict[str, Any]]:
    chemin = racine / "artefacts" / "evaluation_reference" / serie / "resultats.json"
    return {q["id"]: q for q in json.loads(chemin.read_text(encoding="utf-8"))["questions"]}


def mode(q: dict[str, Any]) -> str:
    if "reponse_affichee" in q:
        return str(q["mode"])
    return "erreur" if q.get("erreur") else "non posée"


def cites(q: dict[str, Any]) -> str:
    return ", ".join(f"{c['doc_id']} p. {c['pages']}" for c in q.get("citations", [])) or "aucun"


def documents(q: dict[str, Any]) -> set[str]:
    """Documents cités (identifiants Snn) : les pages changent avec le découpage v2, le document seul compte ici."""
    return {c["doc_id"] for c in q.get("citations", [])}


def echecs(q: dict[str, Any]) -> str:
    v = q.get("verifications", {})
    return "toutes oui" if v and all(v.values()) else (", ".join(k for k, ok in v.items() if not ok) or "—")


def temps(q: dict[str, Any]) -> str:
    return f"{q['temps_total_s']:.1f} s" if "temps_total_s" in q and "reponse_affichee" in q else "—"


def comparer(v1: dict[str, dict], v2: dict[str, dict]) -> list[dict[str, Any]]:
    lignes = []
    for qid in sorted(v1):
        a, b = v1[qid], v2.get(qid, {})
        lignes.append({"id": qid, "mode_v1": mode(a), "mode_v2": mode(b), "cites_v1": cites(a), "cites_v2": cites(b),
                       "temps_v1": temps(a), "temps_v2": temps(b), "verifs_v1": echecs(a), "verifs_v2": echecs(b),
                       "changement_mode": mode(a) != mode(b), "changement_documents": documents(a) != documents(b)})
    return lignes


def priorites(lignes: list[dict[str, Any]], relecture_v1: list[dict[str, str]]) -> list[str]:
    non_oui = {r["id"] for r in relecture_v1 if r[B.EXACTE].strip() != "oui"}
    return sorted(non_oui | {Q15} | {x["id"] for x in lignes if x["changement_mode"] or x["changement_documents"]})


def rapport(lignes: list[dict[str, Any]]) -> str:
    md = ["# Comparaison des séries eval-v1 et eval-v2", "",
          "> Généré par `scripts/comparer_series.py`. eval-v1 : recherche v1, agent d'avant la consigne 25. eval-v2 : "
          "recherche v2 (D-91) et agent corrigé. **Mesure sur le système v2 ; Q08, Q13, Q17 ont servi à régler la "
          "recherche : résultat optimiste.** Les textes des réponses ne sont pas strictement reproductibles (pas de "
          "température) : ce tableau ne dit pas si un texte est identique ou changé ; c'est à Saliou de juger.", "",
          f"- Changements de mode : {sum(x['changement_mode'] for x in lignes)} "
          f"({', '.join(x['id'] for x in lignes if x['changement_mode']) or 'aucun'}).",
          f"- Changements de documents cités (identifiants des documents, les pages seules ne comptent pas) : "
          f"{sum(x['changement_documents'] for x in lignes)} "
          f"({', '.join(x['id'] for x in lignes if x['changement_documents']) or 'aucun'}).", "",
          "| Question | Mode v1 | Mode v2 | Documents cités v1 | Documents cités v2 | Temps v1 | Temps v2 | "
          "Vérifications v1 | Vérifications v2 | Marques |", "|---|---|---|---|---|---|---|---|---|---|"]
    for x in lignes:
        marques = "; ".join(m for m, ok in (("changement de mode", x["changement_mode"]),
                                            ("changement de documents cités", x["changement_documents"])) if ok)
        md.append(f"| {x['id']} | {x['mode_v1']} | {x['mode_v2']} | {x['cites_v1']} | {x['cites_v2']} | {x['temps_v1']} | "
                  f"{x['temps_v2']} | {x['verifs_v1']} | {x['verifs_v2']} | {marques or '—'} |")
    return "\n".join(md) + "\n"


def ajouter_priorites(fiche: Path, ids: list[str]) -> None:
    """Section en tête de la fiche eval-v2 (après le titre) ; jamais deux fois ; colonnes de jugement intactes."""
    texte = fiche.read_text(encoding="utf-8")
    if MARQUE_PRIORITE in texte:
        return
    titre, _, reste = texte.partition("\n")
    bloc = (f"\n\n{MARQUE_PRIORITE}\n\n{', '.join(ids)} : questions non « exacte : oui » en eval-v1 d'après les "
            "fiches de Saliou (Q05, Q08, Q13, Q14, Q17, Q19, Q20), Q15 (exemple d'identifiant au mauvais format en v1) "
            "et questions dont le mode ou les documents cités ont changé "
            "(`docs/resultats/comparaison_eval-v1_eval-v2.md`).\n")
    fiche.write_bytes((titre + bloc + reste).encode("utf-8"))


def main(racine: Path = RACINE) -> int:
    lignes = comparer(charger(racine, "eval-v1"), charger(racine, "eval-v2"))
    dossier = racine / "docs" / "resultats"
    (dossier / "comparaison_eval-v1_eval-v2.md").write_bytes(rapport(lignes).encode("utf-8"))
    ids = priorites(lignes, B.lire(racine))
    ajouter_priorites(dossier / "evaluation_reference_eval-v2_relecture.md", ids)
    print("à relire en priorité :", ", ".join(ids))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
