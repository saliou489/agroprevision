"""US23 : extraction page par page, document sans texte signalé, découpage (tailles, recouvrement, pages),
métadonnées complètes, index Chroma et recherche déterministes avec un faux encodeur, seuil de refus,
aucune donnée de parcelle dans l'index. Aucun modèle téléchargé, aucun réseau."""

import csv
import re
import sys
from pathlib import Path

import pandas as pd
import pymupdf
import pytest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))

from agroprevision.rag.corpus import METADONNEES, Document, decouper, documents_admis, extraire  # noqa: E402
from agroprevision.rag.index import (  # noqa: E402
    EncodeurFaux,
    construire_index,
    ouvrir_index,
    rechercher,
)

ENTETE = ["id", "titre", "organisme", "url", "licence_ou_conditions", "date_acces", "langue", "theme", "statut",
          "date_publication"]


def ecrire_pdf(chemin: Path, pages: list[str]) -> None:
    pdf = pymupdf.open()
    for texte in pages:
        page = pdf.new_page()
        if texte:
            page.insert_textbox(pymupdf.Rect(40, 40, 560, 800), texte, fontsize=6)
    pdf.save(chemin)


def mots(prefixe: str, n: int) -> str:
    return " ".join(f"{prefixe}{i}" for i in range(n))


@pytest.fixture
def corpus(tmp_path):
    dossier = tmp_path / "corpus"
    dossier.mkdir()
    ecrire_pdf(dossier / "D01.pdf", [mots("mil", 400), "SEMIS DU SORGHO\n\n" + mots("sorgho", 400)])
    ecrire_pdf(dossier / "D02.pdf", ["", ""])                         # PDF « scanné » : aucun texte
    ecrire_pdf(dossier / "D03.pdf", ["arachide fumure engrais " * 50])
    registre = tmp_path / "registre.csv"
    with registre.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(ENTETE)
        w.writerow(["D01", "Fiche mil et sorgho", "ISRA", "https://exemple.invalid/d01", "non trouvée", "2026-10-29",
                    "fr", "mil", "admis", "2020"])
        w.writerow(["D02", "Bulletin scanné", "ANACIM", "https://exemple.invalid/d02", "non trouvée", "2026-10-29",
                    "fr", "pluies", "admis", ""])
        w.writerow(["D03", "Fiche arachide", "IFDC", "https://exemple.invalid/d03", "non trouvée", "2026-10-29",
                    "fr", "arachide", "admis", "2019"])
        w.writerow(["D04", "Absent du dossier", "X", "https://exemple.invalid/d04", "", "", "fr", "x", "admis", ""])
        w.writerow(["D05", "Non admis", "X", "https://exemple.invalid/d05", "", "", "fr", "x", "a_verifier", ""])
    return [extraire(d) for d in documents_admis(registre, dossier)]


def test_registre_seulement_admis_et_presents(corpus):
    assert [d.doc_id for d in corpus] == ["D01", "D02", "D03"]


def test_document_sans_texte_signale(corpus):
    d01, d02, d03 = corpus
    assert d02.sans_texte and d02.pages_sans_texte == [1, 2]
    assert not d01.sans_texte and d01.pages_sans_texte == [] and len(d01.pages) == 2


def test_decoupage_tailles_recouvrement_et_pages(corpus):
    d01 = corpus[0]
    p = decouper(d01, mots_min=100, mots_max=150, recouvrement=20)
    assert all(x.mots <= 150 for x in p) and len(p) >= 5
    for a, b in zip(p, p[1:]):
        assert a.texte.split()[-20:] == b.texte.split()[:20]           # recouvrement exact
    assert p[0].page_debut == 1 and p[-1].page_fin == 2
    assert any(x.page_debut == 1 and x.page_fin == 2 for x in p) or any(x.page_debut == 2 for x in p)
    assert all("sorgho" not in x.texte for x in p if x.page_fin == 1)  # les pages suivent le texte
    total = sum(x.mots for x in p) - 20 * (len(p) - 1)
    assert total == len(" ".join(d01.pages).split())                    # aucun mot perdu ni ajouté


def test_coupe_au_titre_de_section():
    doc = Document("D", "t", "e", "", "u", Path("x"), pages=[mots("a", 120) + "\n\nII. FERTILISATION\n\n" + mots("b", 60)])
    p = decouper(doc, mots_min=100, mots_max=500, recouvrement=10)
    assert len(p) == 2 and p[0].texte.split()[-1] == "a119" and "FERTILISATION" in p[1].texte


def test_parametres_de_decoupage_invalides(corpus):
    with pytest.raises(ValueError):
        decouper(corpus[0], mots_min=100, mots_max=50, recouvrement=10)


def test_metadonnees_completes(corpus, tmp_path):
    passages = [p for d in corpus if not d.sans_texte for p in decouper(d)]
    collection = construire_index(passages, EncodeurFaux(), tmp_path / "index")
    meta = collection.get(include=["metadatas"])["metadatas"]
    assert len(meta) == len(passages) == collection.count()
    for m in meta:
        assert set(METADONNEES) | {"page_debut", "page_fin"} <= set(m)
        assert m["doc_id"] and m["titre"] and m["editeur"] and m["url"].startswith("https://") and m["page_debut"] >= 1


def test_recherche_deterministe_et_seuil(corpus, tmp_path):
    passages = [p for d in corpus if not d.sans_texte for p in decouper(d)]
    construire_index(passages, EncodeurFaux(), tmp_path / "index")
    collection = ouvrir_index(tmp_path / "index")
    r1 = rechercher("arachide fumure engrais", collection, EncodeurFaux(), k=3, seuil=0.5)
    r2 = rechercher("arachide fumure engrais", collection, EncodeurFaux(), k=3, seuil=0.5)
    assert r1 == r2 and not r1["refus"] and len(r1["passages"]) == 3
    assert r1["passages"][0]["doc_id"] == "D03" and r1["passages"][0]["score"] == pytest.approx(1.0)
    assert [p["score"] for p in r1["passages"]] == sorted((p["score"] for p in r1["passages"]), reverse=True)
    refus = rechercher("billet avion Paris", collection, EncodeurFaux(), k=3, seuil=0.5)
    assert refus["refus"] and refus["passages"] == [] and "sous le seuil" in refus["raison"]
    # index reconstruit à l'identique
    construire_index(passages, EncodeurFaux(), tmp_path / "index")
    assert rechercher("arachide fumure engrais", ouvrir_index(tmp_path / "index"), EncodeurFaux(), k=3, seuil=0.5) == r1


def test_index_vide_et_mauvais_encodeur(tmp_path):
    vide = construire_index([], EncodeurFaux(), tmp_path / "vide")
    assert rechercher("mil", vide, EncodeurFaux())["refus"]

    class Autre(EncodeurFaux):
        nom = "autre"

    with pytest.raises(ValueError, match="interrogé avec"):
        rechercher("mil", vide, Autre())


def test_aucune_donnee_de_parcelle_dans_l_index(corpus, tmp_path):
    """L'index ne contient que le corpus documentaire : aucune variable ni identifiant de parcelle (ENF-08)."""
    passages = [p for d in corpus if not d.sans_texte for p in decouper(d)]
    collection = construire_index(passages, EncodeurFaux(), tmp_path / "index")
    contenu = collection.get(include=["metadatas", "documents"])
    colonnes_jeu = set(pd.read_csv(RACINE / "data" / "features" / "jeu_d7.csv", nrows=0).columns)
    assert not colonnes_jeu & {k for m in contenu["metadatas"] for k in m}
    identifiants = re.compile(r"\b(PAR\d{4}|OBS\d{5}|COOP-[A-Z]{3}-\d{2})\b")
    assert not any(identifiants.search(t) for t in contenu["documents"])
    assert not any(identifiants.search(str(v)) for m in contenu["metadatas"] for v in m.values())
