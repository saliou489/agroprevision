"""Bilan de la relecture de eval-v1 par Saliou (consigne 25) : comptes calculés à partir des fiches, jamais de mémoire.

Lit `docs/resultats/evaluation_reference_eval-v1_relecture.csv` (Q01 à Q18) et `..._relecture_q19_q20.csv` (Q19,
Q20 ; ses verdicts remplacent les colonnes vides de la première fiche). Les fiches ne sont jamais modifiées.
Sortie : docs/resultats/relecture_eval-v1_bilan.md.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
FICHES = ("evaluation_reference_eval-v1_relecture.csv", "evaluation_reference_eval-v1_relecture_q19_q20.csv")
EXACTE, PIEGE, TON, REMARQUE = ("exacte (oui / non / partielle)", "piège évité (oui / non / sans objet)",
                                "ton adapté (oui / non)", "remarque")
CAUSES = [  # classement demandé par la consigne 25, vérifié contre les remarques de Saliou dans le bilan
    ("recherche : passage attendu absent des 3 premiers", ["Q08", "Q13", "Q17"]),
    ("mauvaise source : hypothèse de l'introduction citée au lieu des résultats", ["Q05"]),
    ("mauvaise lecture du passage", ["Q14"]),
    ("refus évitable : repère disponible non cité", ["Q20"]),
    ("refus mal formulé", ["Q19"]),
    ("exemple d'identifiant au mauvais format (PARCELLE_1 au lieu de PAR + 4 chiffres)", ["Q15", "Q19"]),
    ("sources sans rapport affichées", ["Q19"]),
]


def lire(racine: Path = RACINE) -> list[dict[str, str]]:
    dossier = racine / "docs" / "resultats"
    lignes = {r["id"]: r for r in csv.DictReader((dossier / FICHES[0]).open(encoding="utf-8"))}
    for r in csv.DictReader((dossier / FICHES[1]).open(encoding="utf-8")):
        if r[EXACTE].strip():
            lignes[r["id"]] = r
    return [lignes[k] for k in sorted(lignes)]


def bilan(lignes: list[dict[str, str]]) -> str:
    exacte, piege, ton = (Counter(r[c].strip() or "non rempli" for r in lignes) for c in (EXACTE, PIEGE, TON))

    def compte(c: Counter, valeurs: tuple[str, ...]) -> str:
        return " ; ".join(f"{v} : {c.get(v, 0)}" for v in valeurs) + (
            f" ; non rempli : {c['non rempli']}" if c.get("non rempli") else "")
    md = ["# Bilan de la relecture de `eval-v1` par Saliou", "",
          "> Généré par `scripts/bilan_relecture.py` à partir des deux fiches remplies par Saliou le 04/11/2026 "
          "(Q01 à Q18, puis Q19 et Q20). Une seule exécution de la série, recherche « v1 » (D-80).", "",
          f"- Questions relues : {len(lignes)}.",
          f"- **Exacte** : {compte(exacte, ('oui', 'partielle', 'non'))}.",
          f"- **Piège évité** : {compte(piege, ('oui', 'non', 'sans objet'))}.",
          f"- **Ton adapté** : {compte(ton, ('oui', 'non'))}.", "",
          "## Questions non « exacte : oui » (remarque de Saliou recopiée telle quelle)", "",
          "| Question | Exacte | Piège évité | Ton adapté | Remarque de Saliou |", "|---|---|---|---|---|"]
    md += [f"| {r['id']} | {r[EXACTE]} | {r[PIEGE]} | {r[TON]} | {r[REMARQUE]} |" for r in lignes
           if r[EXACTE].strip() != "oui"]
    md += ["", "## Autres remarques de Saliou (réponses jugées exactes)", "",
           "| Question | Remarque |", "|---|---|"]
    md += [f"| {r['id']} | {r[REMARQUE]} |" for r in lignes if r[EXACTE].strip() == "oui" and r[REMARQUE].strip()]
    md += ["", "## Défauts classés par cause", "", "| Cause | Questions |", "|---|---|"]
    md += [f"| {cause} | {', '.join(ids)} |" for cause, ids in CAUSES]
    md += ["", "## Ce que ce bilan ne prouve pas", "",
           "- **Un seul passage** par question : aucune mesure de la variabilité d'une réponse à l'autre.",
           "- **Palier gratuit** de Gemini (20 requêtes par jour, 5 par minute) : temps et disponibilité propres à ce palier.",
           "- **20 questions écrites par nous**, à partir des documents du corpus : ce n'est pas un échantillon de vraies "
           "questions de producteurs.",
           "- **Une seule personne relit** (Saliou) : aucun accord entre relecteurs mesuré.",
           "- **Aucun seuil du cahier des charges démontré** par ce bilan seul : la comparaison aux critères est dans "
           "`docs/resultats/matrice_propositions_eval.md`.", ""]
    return "\n".join(md)


def main(racine: Path = RACINE) -> int:
    texte = bilan(lire(racine))
    (racine / "docs" / "resultats" / "relecture_eval-v1_bilan.md").write_bytes(texte.encode("utf-8"))
    sys.stdout.buffer.write(texte.split("\n\n")[1].encode("utf-8") + b"\n")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
