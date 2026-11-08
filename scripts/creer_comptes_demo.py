"""Crée les comptes FICTIFS de démonstration de l'API (D-14) : un compte par rôle (ROL-01 à ROL-05).

Aucune affectation technicien, producteur ou coopérative n'existe dans les données : celles-ci sont
INVENTÉES pour la démonstration et signalées comme telles. Les mots de passe sont tirés au hasard,
affichés UNE seule fois, et seul leur hachage bcrypt est écrit, dans config/comptes_demo.json
(ignoré par Git, jamais versionné). Usage : python scripts/creer_comptes_demo.py [--forcer]
"""

import argparse
import json
import secrets
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.api.securite import hacher  # noqa: E402

SORTIE = RACINE / "config" / "comptes_demo.json"
AVERTISSEMENT = "COMPTES FICTIFS DE DÉMONSTRATION (D-14) : affectations inventées, aucune personne réelle"
# Affectations fictives (exemple de D-14) : technicien -> 2 coopératives, responsable -> COOP-KAO-02,
# producteur -> 2 parcelles de COOP-KAO-02 (prévisions de SES parcelles seulement, jamais de liste : D-59).
COMPTES = [
    {"identifiant": "demo.technicien", "role": "technicien", "cooperatives": ["COOP-KAO-02", "COOP-NIO-01"]},
    {"identifiant": "demo.responsable", "role": "responsable_cooperative", "cooperatives": ["COOP-KAO-02"]},
    {"identifiant": "demo.producteur", "role": "producteur", "parcelles": ["PAR0223", "PAR0239"]},
    {"identifiant": "demo.datascientist", "role": "data_scientist"},
    {"identifiant": "demo.admin", "role": "administrateur"},
]


def main(argv: list[str] | None = None) -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--forcer", action="store_true", help="remplace un fichier de comptes existant")
    args = a.parse_args(argv)
    if SORTIE.exists() and not args.forcer:
        raise SystemExit(f"{SORTIE.relative_to(RACINE)} existe déjà (--forcer pour le remplacer)")
    mots = {c["identifiant"]: secrets.token_urlsafe(12) for c in COMPTES}
    sortie = {"avertissement": AVERTISSEMENT,
              "comptes": [c | {"hash": hacher(mots[c["identifiant"]])} for c in COMPTES]}
    SORTIE.write_text(json.dumps(sortie, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(AVERTISSEMENT)
    print(f"Écrit : {SORTIE.relative_to(RACINE)} (hachages seulement). Mots de passe, affichés une seule fois :")
    for c in COMPTES:
        print(f"  {c['identifiant']:<22} {c['role']:<24} {mots[c['identifiant']]}")


if __name__ == "__main__":
    main()
