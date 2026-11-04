"""Cache local des réponses de la chaîne documentaire (D-84, consigne 23).

* Clé : SHA-256 de la question pseudonymisée et normalisée (casse, espaces), de la culture du filtre, des identifiants
  des passages retenus, de la version du prompt, du nom du modèle et de l'empreinte de l'index. Si l'un change, le
  cache ne répond pas.
* Contenu : réponse affichée, citations, modèle, date UTC ; rien d'autre. Un fichier JSON par clé dans
  artefacts/cache_reponses/ (ignoré par Git).
* N'y entrent que les réponses de la chaîne RAG données par un LLM sans erreur ni refus ; jamais le mode de secours,
  un refus, une question refusée par D-71/D-73 (elle s'arrête avant), ni une réponse de l'agent sur une parcelle.
* Une réponse tirée du cache porte le mode « cache » : l'interface (US26) dira « réponse mémorisée ».
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DOSSIER_CACHE = Path("artefacts") / "cache_reponses"


def version_prompt(consigne: str) -> str:
    """Version du prompt : empreinte de la consigne système elle-même (elle change dès qu'un mot change)."""
    return hashlib.sha256(consigne.encode("utf-8")).hexdigest()[:16]


def normaliser(question: str) -> str:
    return " ".join(question.lower().split())


def cle_cache(question_alias: str, culture: str | None, passages: list[str], version: str, modele: str,
              empreinte_index: str) -> str:
    """Clé stable : rien d'autre que ces six éléments n'y entre."""
    contenu = json.dumps([normaliser(question_alias), culture, list(passages), version, modele, empreinte_index],
                         ensure_ascii=False)
    return hashlib.sha256(contenu.encode("utf-8")).hexdigest()


@dataclass
class CacheReponses:
    """Un fichier par clé ; la question n'est jamais stockée, seulement son empreinte (nom du fichier)."""

    dossier: Path = DOSSIER_CACHE

    def lire(self, cle: str) -> dict[str, Any] | None:
        chemin = self.dossier / f"{cle}.json"
        if not chemin.exists():
            return None
        return dict(json.loads(chemin.read_text(encoding="utf-8")))

    def ecrire(self, cle: str, texte: str, citations: list[dict], modele: str) -> None:
        self.dossier.mkdir(parents=True, exist_ok=True)
        entree = {"texte": texte, "citations": citations, "modele": modele,
                  "date_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        (self.dossier / f"{cle}.json").write_text(json.dumps(entree, ensure_ascii=False) + "\n", encoding="utf-8",
                                                  newline="\n")
