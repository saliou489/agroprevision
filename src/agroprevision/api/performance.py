"""Performance des modèles servie par l'API (D-90) : protocoles S, D, R et ST lus dans le tableau comparatif US16.

Le protocole T (2025, évalué hors API) et les lignes « non évalué » ne sont JAMAIS servis. Chaque valeur porte sa source :
fichier, empreinte SHA-256, date de modification (UTC) et origine indiquée dans le fichier.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from agroprevision.partitions import empreinte

PROTOCOLES_SERVIS = ("S", "D", "R", "ST")
STATUT_EVALUE = "évalué"
METRIQUES = ("rmse", "rmse_moy_plis", "mae", "r2", "couverture_80", "largeur_80")


def _valeur(x: Any) -> Any:
    if isinstance(x, float) and math.isnan(x):
        return None
    return x


def charger_performance(chemin: str | Path) -> dict[str, Any]:
    """Lignes évaluées de S, D, R et ST, avec la source ; lève OSError si le fichier manque."""
    chemin = Path(chemin)
    table = pd.read_csv(chemin)
    table = table[table["protocole"].isin(PROTOCOLES_SERVIS) & (table["statut"] == STATUT_EVALUE)]
    source = {"fichier": f"docs/resultats/{chemin.name}", "sha256": empreinte(chemin),
              "date_fichier_utc": datetime.fromtimestamp(chemin.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    lignes = []
    for r in table.itertuples(index=False):
        origine = _valeur(getattr(r, "source"))
        lignes.append({"modele": r.modele, "protocole": r.protocole, "culture": r.culture,
                       "n_test": None if _valeur(r.n_test) is None else int(r.n_test),
                       **{m: _valeur(float(getattr(r, m))) for m in METRIQUES},
                       "source": source | {"origine": origine or "même calcul que la ligne « toutes » du modèle"}})
    return {"protocoles": list(PROTOCOLES_SERVIS), "lignes": lignes, "source": source,
            "note": "La campagne 2025 n'est pas proposée par l'API ; évaluée une seule fois hors API, voir le rapport."}
