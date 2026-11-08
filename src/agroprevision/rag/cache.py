"""Cache local des réponses de la chaîne documentaire (D-84, consigne 23).

* Clé : SHA-256 de la question pseudonymisée et normalisée (casse, espaces), de la culture du filtre, des identifiants
  des passages retenus, de la version du prompt, du nom du modèle et de l'empreinte de l'index. Si l'un change, le
  cache ne répond pas.
* Contenu : réponse affichée, citations, modèle, date UTC ; rien d'autre. Un fichier JSON par clé dans
  artefacts/cache_reponses/ (ignoré par Git).
* N'y entrent que les réponses de la chaîne RAG données par un LLM sans erreur ni refus ; jamais le mode de secours,
  un refus, une question refusée par D-71/D-73 (elle s'arrête avant), ni une réponse de l'agent sur une parcelle.
* Une réponse tirée du cache porte le mode « cache » : l'interface (US26) dira « réponse mémorisée ».
* D-92 (PROPOSÉE, consigne 25) : une réponse mémorisée expire après AGRO_CACHE_DUREE_JOURS jours (défaut : 7) ;
  au-delà, le cache ne répond plus et la réponse est redemandée. 7 jours est un choix de prudence, pas une mesure.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

DOSSIER_CACHE = Path("artefacts") / "cache_reponses"
DUREE_DEFAUT_JOURS = 7.0                  # D-92 : choix de prudence, pas une mesure
FORMAT_DATE = "%Y-%m-%dT%H:%M:%SZ"


def duree_validite_jours(environ: Any = None) -> float:
    """Durée de validité d'une réponse mémorisée : AGRO_CACHE_DUREE_JOURS (nombre > 0), sinon 7 jours."""
    brut = (os.environ if environ is None else environ).get("AGRO_CACHE_DUREE_JOURS", "")
    try:
        valeur = float(brut)
    except ValueError:
        return DUREE_DEFAUT_JOURS
    return valeur if valeur > 0 else DUREE_DEFAUT_JOURS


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
    duree_jours: float = field(default_factory=duree_validite_jours)
    maintenant: Callable[[], datetime] = lambda: datetime.now(timezone.utc)

    def lire(self, cle: str) -> dict[str, Any] | None:
        """Réponse mémorisée encore valide (D-92), sinon None : elle sera redemandée puis réécrite."""
        chemin = self.dossier / f"{cle}.json"
        if not chemin.exists():
            return None
        entree = dict(json.loads(chemin.read_text(encoding="utf-8")))
        try:
            date = datetime.strptime(entree["date_utc"], FORMAT_DATE).replace(tzinfo=timezone.utc)
        except (KeyError, ValueError):
            return None                                   # date absente ou illisible : jamais servie
        if (self.maintenant() - date).total_seconds() > self.duree_jours * 86400:
            return None
        return entree

    def ecrire(self, cle: str, texte: str, citations: list[dict], modele: str) -> None:
        self.dossier.mkdir(parents=True, exist_ok=True)
        entree = {"texte": texte, "citations": citations, "modele": modele,
                  "date_utc": self.maintenant().strftime(FORMAT_DATE)}
        (self.dossier / f"{cle}.json").write_text(json.dumps(entree, ensure_ascii=False) + "\n", encoding="utf-8",
                                                  newline="\n")
