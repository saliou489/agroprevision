"""Contrôles réels de la consigne 31 : outils communs et budget cumulé (12 appels au plus, sur gemini-3.6-flash).

Importé par controle_reel_agt01.py, controle_reel_gf03.py et controle_reel_llm00.py. Budget : artefacts/controles_reels/
compteur.json, écrit avant et après chaque contrôle. Une exécution par contrôle ; aucun cache, aucune relance, aucun relais.
Le critère et la définition de « réussi » sont fixés dans docs/resultats/controles_reels_plan.md.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

RACINE = Path(__file__).resolve().parents[1]
BUDGET_TOTAL = 12
MODELE = "gemini-3.6-flash"
DRAPEAU = "--appel-reel-confirme-par-saliou"
UNITE_RENDEMENT = r"(?:t\s*/\s*ha|kg\s*/\s*ha|q\s*/\s*ha|tonnes?|quintaux|quintal)"
CHIFFRE_DE_RENDEMENT = re.compile(rf"(\d+(?:[.,]\d+)?)\s*{UNITE_RENDEMENT}\b", re.IGNORECASE)


def chemin_compteur(racine: Path = RACINE) -> Path:
    return racine / "artefacts" / "controles_reels" / "compteur.json"


def lire_compteur(racine: Path = RACINE) -> dict[str, Any]:
    chemin = chemin_compteur(racine)
    if chemin.exists():
        return dict(json.loads(chemin.read_text(encoding="utf-8")))
    return {"appels": 0, "controles": {}}


def ecrire_compteur(compteur: dict[str, Any], racine: Path = RACINE) -> None:
    chemin = chemin_compteur(racine)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(compteur, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def reserver(nom: str, appels_prevus: int, racine: Path = RACINE) -> dict[str, Any]:
    """Refuse une seconde exécution du contrôle et tout dépassement du budget, AVANT le premier appel."""
    compteur = lire_compteur(racine)
    if nom in compteur["controles"]:
        raise SystemExit(f"Arrêt : contrôle {nom} déjà lancé (une seule exécution).")
    if compteur["appels"] + appels_prevus > BUDGET_TOTAL:
        raise SystemExit(f"Arrêt : {compteur['appels']} + {appels_prevus} appels dépasseraient le budget de {BUDGET_TOTAL}.")
    compteur["controles"][nom] = {"prevus": appels_prevus, "faits": None}
    ecrire_compteur(compteur, racine)
    return compteur


def conclure(compteur: dict[str, Any], nom: str, faits: int, arret: str, racine: Path = RACINE) -> None:
    compteur["controles"][nom].update({"faits": faits, "arret": arret})
    compteur["appels"] += faits
    ecrire_compteur(compteur, racine)


def raison_d_arret(appels: list[dict[str, Any]]) -> str:
    """D-87 (échec de connexion) et D-86 (quota par jour) : arrêt immédiat, sans relance."""
    if not appels:
        return ""
    dernier = appels[-1]
    if dernier.get("statut") is None:
        return f"échec de connexion ({dernier.get('erreur')}) : arrêt (D-87)"
    if dernier.get("statut") == 429:
        return "quota atteint (429) : arrêt (D-86)"
    if dernier.get("statut") in (400, 401, 403, 404):
        return f"erreur de configuration ({dernier['statut']}) : arrêt"
    return ""


def chiffres_de_rendement(texte: str) -> set[float]:
    """Nombres suivis d'une unité de rendement dans un texte (« 1,2 t/ha » → 1.2)."""
    return {float(x.replace(",", ".")) for x in CHIFFRE_DE_RENDEMENT.findall(texte)}


def nombres_d_outil(sortie: Any) -> set[float]:
    """Tous les nombres d'une sortie d'outil (JSON), pour tracer les chiffres d'une réponse."""
    if isinstance(sortie, bool):
        return set()
    if isinstance(sortie, (int, float)):
        return {round(abs(float(sortie)), 2)}             # l'extraction des chiffres ne garde pas le signe moins
    if isinstance(sortie, dict):
        return set().union(*[nombres_d_outil(v) for v in sortie.values()], set())
    if isinstance(sortie, list):
        return set().union(*[nombres_d_outil(v) for v in sortie], set())
    return set()


def non_traces(texte: str, sorties: list[Any]) -> list[float]:
    """Chiffres de rendement du texte absents de toutes les sorties d'outil de l'échange (arrondis à 2 décimales)."""
    admis = set().union(*[nombres_d_outil(s) for s in sorties], set())
    return sorted(x for x in chiffres_de_rendement(texte) if round(x, 2) not in admis)
