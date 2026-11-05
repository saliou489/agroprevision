"""US23 : ingestion du corpus RAG et index Chroma local (D-51). Aucun LLM, aucun réseau.

Usage (depuis la racine, dans Docker) :  python scripts/indexer_corpus.py
Lit les documents `admis` de docs/rag/registre_sources.csv présents dans docs/rag/corpus/, extrait le
texte page par page, signale les documents sans texte (pas d'OCR), découpe en passages et reconstruit
l'index dans artefacts/index_rag/ (ignoré par Git). Le modèle multilingual-e5-small doit déjà être en
cache : HF_HUB_OFFLINE=1 interdit tout téléchargement. Écrit docs/resultats/US23_ingestion.json.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")                # aucun accès réseau pendant l'ingestion
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.rag.corpus import (  # noqa: E402
    DECOUPAGES,
    PART_ILLISIBLE_MAX,
    RECOUVREMENT,
    decouper,
    documents_admis,
    extraire,
    part_illisible,
    version_recherche,
)
from agroprevision.rag.index import EncodeurE5, construire_index  # noqa: E402

DOSSIER_INDEX = RACINE / "artefacts" / "index_rag"


def main() -> None:
    documents = [extraire(d) for d in documents_admis(RACINE / "docs" / "rag" / "registre_sources.csv",
                                                      RACINE / "docs" / "rag" / "corpus")]
    sans_texte = [d.doc_id for d in documents if d.sans_texte]
    version = version_recherche()                              # consigne 27 : v1 par défaut (D-91 rejetée)
    mots_min, mots_max = DECOUPAGES[version]
    tous = [p for d in documents if not d.sans_texte for p in decouper(d, mots_min, mots_max)]
    # consigne 21 : passages abîmés (police mal encodée) exclus ; le PDF source n'est pas modifié
    parts = {p.identifiant: round(part_illisible(p.texte), 3) for p in tous}
    illisibles = {i: v for i, v in parts.items() if v > PART_ILLISIBLE_MAX}
    passages = [p for p in tous if p.identifiant not in illisibles]
    encodeur = EncodeurE5()
    collection = construire_index(passages, encodeur, DOSSIER_INDEX)
    mots = [p.mots for p in passages]
    contenu = collection.get(include=["documents", "metadatas", "embeddings"])
    ordre = sorted(range(len(contenu["ids"])), key=lambda i: contenu["ids"][i])
    empreinte = hashlib.sha256(json.dumps(
        [[contenu["ids"][i], contenu["documents"][i], contenu["metadatas"][i],
          [round(float(x), 6) for x in contenu["embeddings"][i]]] for i in ordre],
        ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    sortie = {
        "encodeur": encodeur.nom, "version_recherche": version,
        "decoupage": {"mots_min": mots_min, "mots_max": mots_max, "recouvrement": RECOUVREMENT},
        "documents_admis_presents": [d.doc_id for d in documents], "documents_sans_texte_ecartes": sans_texte,
        "pages_sans_texte": {d.doc_id: d.pages_sans_texte for d in documents if d.pages_sans_texte},
        "n_passages": collection.count(),
        "passages_avant_exclusion": len(tous),
        "passages_illisibles_exclus": {"seuil_part_illisible": PART_ILLISIBLE_MAX, "nombre": len(illisibles),
                                       "passages": illisibles},
        "empreinte_index_sha256": empreinte,
        "passages_par_culture": {c: sum(p.metadonnees["culture"] == c for p in passages)
                                 for c in sorted({p.metadonnees["culture"] for p in passages})},
        "passages_par_document": {d.doc_id: sum(p.doc_id == d.doc_id for p in passages) for d in documents},
        "mots_par_passage": {"min": min(mots), "max": max(mots), "moyenne": round(sum(mots) / len(mots), 1)},
    }
    (RACINE / "docs" / "resultats" / "US23_ingestion.json").write_text(
        json.dumps(sortie, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(sortie, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
