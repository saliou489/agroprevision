"""Index Chroma local et recherche par similarité (US23, D-51).

* Plongements : `intfloat/multilingual-e5-small` en local (révision figée), avec les préfixes
  « query: » et « passage: » qu'exige E5 ; vecteurs normalisés, similarité cosinus.
* Chroma reçoit les vecteurs calculés ici : il ne télécharge aucun modèle par défaut. Sa télémétrie
  est coupée. Aucun appel à un LLM, aucun envoi de donnée à l'extérieur (ENF-08).
* Refus : si le meilleur score est inférieur au seuil, la recherche renvoie un refus. SEUIL_PROVISOIRE
  n'est PAS réglé : il le sera sur les 20 questions de référence (COR-03), jamais sur les 5 questions
  de la recette.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Protocol

import chromadb
import numpy as np
from chromadb.config import Settings

from agroprevision.rag.corpus import CULTURES, METADONNEES, TRANSVERSAL, Passage

MODELE = "intfloat/multilingual-e5-small"
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"      # téléchargée le 29/10/2026 (493 292 828 octets)
COLLECTION = "corpus_agroprevision"
SEUIL_PROVISOIRE = 0.80                                     # PROVISOIRE : à régler sur les 20 questions de référence


class Encodeur(Protocol):
    nom: str

    def encoder(self, textes: Sequence[str], requete: bool) -> np.ndarray: ...


class EncodeurE5:
    """multilingual-e5-small, chargé localement (aucun téléchargement si le modèle est déjà en cache)."""

    nom = f"{MODELE}@{REVISION[:7]}"

    def __init__(self) -> None:  # pragma: no cover - charge le vrai modèle (≈ 0,5 Go), hors des tests
        from sentence_transformers import SentenceTransformer
        self.modele = SentenceTransformer(MODELE, revision=REVISION, device="cpu")

    def encoder(self, textes: Sequence[str], requete: bool) -> np.ndarray:  # pragma: no cover
        prefixe = "query: " if requete else "passage: "
        return self.modele.encode([prefixe + t for t in textes], normalize_embeddings=True, convert_to_numpy=True)


class EncodeurFaux:
    """Encodeur déterministe pour les tests : sac de mots haché, normalisé (aucun modèle)."""

    nom = "faux-sac-de-mots"

    def __init__(self, dimension: int = 64) -> None:
        self.dimension = dimension

    def encoder(self, textes: Sequence[str], requete: bool) -> np.ndarray:
        v = np.zeros((len(textes), self.dimension))
        for i, texte in enumerate(textes):
            for mot in re.findall(r"\w+", texte.lower()):
                v[i, int(hashlib.sha256(mot.encode()).hexdigest(), 16) % self.dimension] += 1.0
        normes = np.linalg.norm(v, axis=1, keepdims=True)
        return v / np.where(normes == 0, 1.0, normes)


def client(dossier: Path) -> chromadb.ClientAPI:
    return chromadb.PersistentClient(path=str(dossier), settings=Settings(anonymized_telemetry=False))


def texte_encode(p: Passage, titre_en_tete: bool) -> str:
    """Texte dont on calcule le vecteur ; v2 (D-91) : titre du document en tête. Le texte stocké et cité ne change pas."""
    return f"{p.metadonnees['titre']}. {p.texte}" if titre_en_tete else p.texte


def construire_index(passages: Sequence[Passage], encodeur: Encodeur, dossier: Path,
                     titre_en_tete: bool = False) -> chromadb.Collection:
    """(Re)construit la collection à partir de zéro : mêmes passages -> même index."""
    c = client(dossier)
    if COLLECTION in [col.name for col in c.list_collections()]:
        c.delete_collection(COLLECTION)
    collection = c.create_collection(COLLECTION, embedding_function=None,
                                     metadata={"hnsw:space": "cosine", "encodeur": encodeur.nom,
                                               "titre_en_tete": titre_en_tete})
    if passages:
        vecteurs = encodeur.encoder([texte_encode(p, titre_en_tete) for p in passages], requete=False)
        collection.add(ids=[p.identifiant for p in passages], embeddings=vecteurs.tolist(),
                       documents=[p.texte for p in passages],
                       metadatas=[{**{k: p.metadonnees[k] for k in METADONNEES},
                                   "page_debut": p.page_debut, "page_fin": p.page_fin} for p in passages])
    return collection


def ouvrir_index(dossier: Path) -> chromadb.Collection:
    return client(dossier).get_collection(COLLECTION, embedding_function=None)


def rechercher(question: str, collection: chromadb.Collection, encodeur: Encodeur, k: int = 3,
               seuil: float = SEUIL_PROVISOIRE, culture: str | None = None) -> dict:
    """k passages les plus proches avec métadonnées et score (similarité cosinus) ; refus sous le seuil.

    culture (RAG-03) : filtre appliqué AVANT le top-k ; un passage « transversal » passe tous les filtres.
    """
    if collection.metadata.get("encodeur") != encodeur.nom:
        raise ValueError(f"index construit avec {collection.metadata.get('encodeur')}, interrogé avec {encodeur.nom}")
    filtre: Any = None                                       # filtre « where » de Chroma
    if culture is not None:
        if culture not in CULTURES:
            raise ValueError(f"culture inconnue : {culture} (attendu : {', '.join(CULTURES)})")
        filtre = {"culture": {"$in": [culture, TRANSVERSAL]}}
    n = len(collection.get(where=filtre, include=[])["ids"]) if filtre else collection.count()
    if n == 0:
        raison = "index vide" if filtre is None else f"aucun passage pour la culture {culture}"
        return {"refus": True, "raison": raison, "seuil": seuil, "passages": []}
    r = collection.query(query_embeddings=encodeur.encoder([question], requete=True).tolist(), where=filtre,
                         n_results=min(k, n), include=["documents", "metadatas", "distances"])
    documents, metadonnees, distances = r["documents"], r["metadatas"], r["distances"]
    assert documents is not None and metadonnees is not None and distances is not None   # demandés par include
    passages = [{"id": i, "texte": t, "score": round(1.0 - float(d), 6), **m}
                for i, t, m, d in zip(r["ids"][0], documents[0], metadonnees[0], distances[0])]
    meilleur = round(1.0 - float(distances[0][0]), 6)
    if meilleur < seuil:
        return {"refus": True, "raison": f"meilleur score {meilleur:.3f} sous le seuil {seuil}",
                "seuil": seuil, "passages": []}
    return {"refus": False, "raison": "", "seuil": seuil, "passages": passages}
