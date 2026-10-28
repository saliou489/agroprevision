"""US21 : temps de réponse de l'API de prévision (partie prévision d'ENF-02 ; ENF-01 indicatif).

Usage (depuis la racine, dans Docker) :  python scripts/mesurer_api.py artefacts/gru-tout-2022-2024-<commit> [n]
Requêtes locales EN PROCESSUS (client de test FastAPI, sans réseau) : n parcelles-campagnes DISTINCTES de
2022-2024 (jamais 2025), à la date de leur décade 7, d'abord sans explication puis avec. Compte et clé
TEMPORAIRES, fictifs, créés pour la mesure et détruits ensuite. Ce n'est PAS la mesure de l'assistant
(ENF-02 porte sur Gemini) : son statut ne change pas. Écrit docs/resultats/US21_api_temps.json.
"""

import json
import os
import platform
import secrets
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from fastapi.testclient import TestClient  # noqa: E402

from agroprevision.api.app import creer_app  # noqa: E402
from agroprevision.api.securite import hacher  # noqa: E402
from agroprevision.partitions import ANNEE_TEST_FINAL  # noqa: E402


def requetes(n: int) -> list[str]:
    ndvi = pd.read_csv(RACINE / "data" / "clean" / "ndvi_clean.csv")
    d7 = ndvi[(ndvi["decade"] == 7) & (ndvi["annee"] < ANNEE_TEST_FINAL)].sort_values(["annee", "parcelle_id"])
    return [f"/previsions?parcelle_id={r.parcelle_id}&date={r.date}" for r in d7.head(n).itertuples()]


def chronometrer(client: TestClient, urls: list[str], entetes: dict) -> dict:
    temps, statuts = [], {}
    for url in urls:
        debut = time.perf_counter()
        r = client.get(url, headers=entetes)
        temps.append(time.perf_counter() - debut)
        statuts[r.status_code] = statuts.get(r.status_code, 0) + 1
    t = np.array(temps) * 1000
    return {"n_requetes": len(urls), "statuts": statuts, "mediane_ms": round(float(np.median(t)), 1),
            "p90_ms": round(float(np.percentile(t, 90)), 1), "p95_ms": round(float(np.percentile(t, 95)), 1),
            "max_ms": round(float(t.max()), 1)}


def main() -> None:
    paquet = Path(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    with tempfile.TemporaryDirectory() as dossier:
        mot = secrets.token_urlsafe(12)
        comptes = Path(dossier) / "comptes.json"
        comptes.write_text(json.dumps({"comptes": [{"identifiant": "mesure", "role": "data_scientist",
                                                    "hash": hacher(mot, tours=4)}]}), encoding="utf-8")
        app = creer_app({"AGRO_JWT_CLE": secrets.token_urlsafe(48), "AGRO_COMPTES": str(comptes),
                         "AGRO_PAQUET": str(paquet)})
        client = TestClient(app)
        jeton = client.post("/auth/jeton", data={"username": "mesure", "password": mot}).json()["access_token"]
        entetes = {"Authorization": f"Bearer {jeton}"}
        urls = requetes(n)
        client.get(urls[0], headers=entetes)                       # échauffement (non compté)
        sortie = {
            "objet": "temps de l'API de prévision, requêtes locales en processus ; PAS la mesure de l'assistant",
            "paquet": paquet.name, "machine": f"{platform.system()} {platform.machine()}, {os.cpu_count()} cœurs (Docker)",
            "conditions": "client de test FastAPI (sans réseau), un seul client, séquentiel, CPU",
            "prevision_seule": chronometrer(client, [u + "&expliquer=false" for u in urls], entetes),
            "prevision_et_explication": chronometrer(client, urls, entetes)}
    (RACINE / "docs" / "resultats" / "US21_api_temps.json").write_text(
        json.dumps(sortie, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(sortie, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
