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

from agroprevision.rag.corpus import (  # noqa: E402
    METADONNEES,
    PART_ILLISIBLE_MAX,
    Document,
    decouper,
    documents_admis,
    extraire,
    mot_illisible,
    part_illisible,
    sans_cesures,
)
from agroprevision.rag.index import (  # noqa: E402
    EncodeurFaux,
    construire_index,
    ouvrir_index,
    rechercher,
)

ENTETE = ["id", "titre", "organisme", "url", "licence_ou_conditions", "date_acces", "langue", "theme", "statut",
          "date_publication", "culture"]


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
    ecrire_pdf(dossier / "D06.pdf", ["bulletin pluies semis hivernage " * 40])
    registre = tmp_path / "registre.csv"
    with registre.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(ENTETE)
        w.writerow(["D01", "Fiche mil et sorgho", "ISRA", "https://exemple.invalid/d01", "non trouvée", "2026-10-29",
                    "fr", "mil", "admis", "2020", "mil"])
        w.writerow(["D02", "Bulletin scanné", "ANACIM", "https://exemple.invalid/d02", "non trouvée", "2026-10-29",
                    "fr", "pluies", "admis", "", "transversal"])
        w.writerow(["D03", "Fiche arachide", "IFDC", "https://exemple.invalid/d03", "non trouvée", "2026-10-29",
                    "fr", "arachide", "admis", "2019", "arachide"])
        w.writerow(["D06", "Bulletin décadaire", "ANACIM", "https://exemple.invalid/d06", "non trouvée", "2026-10-30",
                    "fr", "pluies", "admis", "2020", "transversal"])
        w.writerow(["D04", "Absent du dossier", "X", "https://exemple.invalid/d04", "", "", "fr", "x", "admis", "", "mil"])
        w.writerow(["D05", "Non admis", "X", "https://exemple.invalid/d05", "", "", "fr", "x", "a_verifier", "", ""])
    return [extraire(d) for d in documents_admis(registre, dossier)]


def test_registre_seulement_admis_et_presents(corpus):
    assert [d.doc_id for d in corpus] == ["D01", "D02", "D03", "D06"]
    assert [d.culture for d in corpus] == ["mil", "transversal", "arachide", "transversal"]


def test_document_sans_texte_signale(corpus):
    d01, d02 = corpus[:2]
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
    doc = Document("D", "t", "e", "", "u", "mil", Path("x"), pages=[mots("a", 120) + "\n\nII. FERTILISATION\n\n" + mots("b", 60)])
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
    # seule exception : « culture », culture du DOCUMENT lue dans le registre (D-65), pas une donnée de parcelle
    assert colonnes_jeu & {k for m in contenu["metadatas"] for k in m} == {"culture"}
    identifiants = re.compile(r"\b(PAR\d{4}|OBS\d{5}|COOP-[A-Z]{3}-\d{2})\b")
    assert not any(identifiants.search(t) for t in contenu["documents"])
    assert not any(identifiants.search(str(v)) for m in contenu["metadatas"] for v in m.values())


def test_culture_absente_ou_inconnue_refusee(tmp_path):
    for valeur in ("", "riz"):
        registre = tmp_path / f"r{valeur}.csv"
        with registre.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(ENTETE)
            w.writerow(["X1", "t", "e", "https://exemple.invalid", "", "", "fr", "x", "admis", "", valeur])
        with pytest.raises(ValueError, match="D-65"):
            documents_admis(registre, tmp_path)


def test_filtre_par_culture(corpus, tmp_path):
    """RAG-03 : 0 passage d'une autre culture ; un passage « transversal » passe tous les filtres."""
    passages = [p for d in corpus if not d.sans_texte for p in decouper(d)]
    collection = construire_index(passages, EncodeurFaux(), tmp_path / "index")
    assert {m["culture"] for m in collection.get(include=["metadatas"])["metadatas"]} == {"mil", "arachide", "transversal"}
    for culture in ("mil", "arachide"):
        r = rechercher("arachide fumure engrais mil", collection, EncodeurFaux(), k=10, seuil=0.0, culture=culture)
        assert r["passages"] and {p["culture"] for p in r["passages"]} <= {culture, "transversal"}
        assert culture in {p["culture"] for p in r["passages"]}
    sans = rechercher("arachide fumure engrais", collection, EncodeurFaux(), k=3, seuil=0.0, culture="sorgho")
    assert sans["passages"] and {p["culture"] for p in sans["passages"]} == {"transversal"}   # seulement le transversal
    a = rechercher("pluies semis", collection, EncodeurFaux(), k=3, seuil=0.0, culture="mil")
    assert a == rechercher("pluies semis", collection, EncodeurFaux(), k=3, seuil=0.0, culture="mil")   # déterministe
    with pytest.raises(ValueError, match="culture inconnue"):
        rechercher("x", collection, EncodeurFaux(), culture="riz")


def test_filtre_sans_resultat_liste_vide(corpus, tmp_path):
    passages = [p for d in corpus if d.culture == "arachide" for p in decouper(d)]
    collection = construire_index(passages, EncodeurFaux(), tmp_path / "index")
    r = rechercher("mil", collection, EncodeurFaux(), culture="mil")
    assert r["refus"] and r["passages"] == [] and "aucun passage pour la culture mil" in r["raison"]


SHY = chr(0xAD)                                                        # césure invisible U+00AD


@pytest.mark.parametrize("brut,attendu", [
    (f"taux de ger{SHY}\nmination", "taux de germination"),           # cas relevé dans S08 et S09
    (f"culti{SHY} \n  vée", "cultivée"),
    (f"adop{SHY}tion", "adoption"),                                    # césure sans saut de ligne
    ("ligne 1\nligne 2 - fin", "ligne 1\nligne 2 - fin"),              # texte sans césure : inchangé
    (f"a{SHY}\n\nb", "a\nb"),                                          # un seul saut de ligne absorbé
])
def test_sans_cesures(brut, attendu):
    assert sans_cesures(brut) == attendu and SHY not in sans_cesures(brut)


def test_extraction_sans_cesures(monkeypatch, tmp_path):
    class Page:
        def __init__(self, texte):
            self.texte = texte

        def get_text(self):
            return self.texte

    class Pdf(list):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

    import agroprevision.rag.corpus as corpus
    monkeypatch.setattr(corpus.pymupdf, "open", lambda chemin: Pdf([Page(f"La moyenne des taux de ger{SHY}\nmination "
                                                                         "est d'au moins 85 %.")]))
    d = extraire(Document("D09", "t", "e", "2020", "u", "arachide", tmp_path / "D09.pdf"))
    assert d.pages == ["La moyenne des taux de germination est d'au moins 85 %."]
    assert "germination" in decouper(d, 1, 50, 0)[0].texte.split()


# --- consigne 21 : passages abîmés (police mal encodée de S12) ------------------------------------------

@pytest.mark.parametrize("mot,attendu", [
    ("VCVFGUEQPPCKUUCPEGUUWTNGRTGOKGTDNQQOCNICNGOCUUKHFGN", True),     # « tatdesconnaissancessurlepremier… »
    ("UGOGPEGUGPRCTVKEWNKGTNQTUSWG", True), ("RTQURGEVKXG", True), ("KPHTCUVTWEVWTGU", True),
    ("DEVELOPPEMENT", False), ("D’INSCRIPTION", False), ("TRIMESTRIELLE", False), ("germination", False),
    ("JKMH-45", False), ("7PG", False), ("Strengthening", False),
])
def test_mot_illisible(mot, attendu):
    assert mot_illisible(mot) is attendu


def test_part_illisible_d_un_passage():
    lisible = "SARCLAGES " + "Le sarclage de l'arachide se fait 15 jours après le semis. " * 20   # titre une fois
    assert part_illisible(lisible) < PART_ILLISIBLE_MAX == 0.10           # un sigle isolé pris à tort reste négligeable
    abime = "Dans le cadre du projet, UGOGPEGUGPRCTVKEWNKGTNQTUSWG QDVGPWGGUVEQPUGTXÅG la variété."
    assert part_illisible(abime) > PART_ILLISIBLE_MAX and part_illisible("") == 0.0
