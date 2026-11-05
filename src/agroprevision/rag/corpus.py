"""Lecture du registre, extraction du texte des PDF page par page, découpage en passages (US23, D-51).

Découpage (D-51, « à valider par mesure ») : passages d'environ MOTS_MIN à MOTS_MAX mots, avec un
recouvrement de RECOUVREMENT mots, coupés de préférence à un titre de section ; chaque passage garde
ses pages de début et de fin. Une page avec moins de CARACTERES_MIN caractères extractibles est
comptée « sans texte » ; un document entièrement sans texte (PDF scanné) est signalé et écarté :
pas d'OCR sans accord de Saliou.
"""

from __future__ import annotations

import csv
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

# Version de la recherche (consigne 27) : D-91 REJETÉE par Saliou le 05/11/2026, v1 par défaut ; v2 = essai documenté.
DECOUPAGES = {"v1": (300, 500), "v2": (150, 250)}
VERSION_DEFAUT = "v1"
MOTS_MIN, MOTS_MAX = DECOUPAGES[VERSION_DEFAUT]
RECOUVREMENT = 50
CARACTERES_MIN = 20
METADONNEES = ("doc_id", "titre", "editeur", "date", "url", "culture")
# D-65 : culture d'un document, lue dans la colonne « culture » du registre (jamais déduite par le code)
CULTURES = ("arachide", "mil", "maïs", "sorgho", "niébé")
TRANSVERSAL = "transversal"
# un titre de section : ligne courte, numérotée (« 1. », « II - », « A) ») ou en capitales
TITRE = re.compile(r"^((\d+|[IVX]+|[A-Z])[.)\-]\s+\S.*|[^a-zà-ÿ]*[A-ZÀ-Ý]{3,}[^a-zà-ÿ]*)$")
# césure invisible (U+00AD) laissée par certains PDF (S08, S09) en fin de ligne, « ger<U+00AD><saut>mination » :
# la césure, le saut de ligne et les blancs qui l'entourent sont retirés pour recoller le mot (consigne 19)
CESURE = re.compile(r"\u00ad[ \t]*\n?[ \t]*")


@dataclass
class Document:
    doc_id: str
    titre: str
    editeur: str
    date: str
    url: str
    culture: str
    chemin: Path
    pages: list[str] = field(default_factory=list)
    pages_sans_texte: list[int] = field(default_factory=list)

    @property
    def sans_texte(self) -> bool:
        return len(self.pages_sans_texte) == len(self.pages)


@dataclass
class Passage:
    doc_id: str
    numero: int
    texte: str
    page_debut: int
    page_fin: int
    metadonnees: dict

    @property
    def identifiant(self) -> str:
        return f"{self.doc_id}-{self.numero:03d}"

    @property
    def mots(self) -> int:
        return len(self.texte.split())


def documents_admis(registre: Path, dossier: Path) -> list[Document]:
    """Documents `admis` du registre dont le PDF est présent (les autres ne sont pas indexés)."""
    with registre.open(encoding="utf-8") as f:
        lignes = [r for r in csv.DictReader(f) if r["statut"] == "admis"]
    for r in lignes:
        if r.get("culture") not in CULTURES + (TRANSVERSAL,):
            raise ValueError(f"{r['id']} : culture « {r.get('culture')} » absente ou inconnue dans le registre (D-65)")
    return [Document(r["id"], r["titre"], r["organisme"], r["date_publication"], r["url"], r["culture"],
                     dossier / f"{r['id']}.pdf") for r in lignes if (dossier / f"{r['id']}.pdf").exists()]


def sans_cesures(texte: str) -> str:
    """Retire les césures invisibles et recolle les mots coupés en fin de ligne."""
    return CESURE.sub("", texte)


# Consigne 21 : passages abîmés. Dans S12, des polices sans table Unicode (Avenir « Identity-H ») sortent décalées
# de deux lettres, en majuscules et souvent sans espaces (« VCVFGUEQPP… » pour « état des connaiss… »). Aucune
# autre extraction (PyMuPDF : text, blocks, words, rawdict ; pdftotext : défaut, -layout, -raw) ne les rend
# lisibles et l'image Docker n'a pas d'OCR. Règle : un mot d'au moins 6 lettres, en majuscules à 80 % au moins,
# est illisible si le décalage inverse (-2) le rend plus prononçable (moins de lettres dans des suites d'au moins
# 3 consonnes). Un passage est exclu de l'index si plus de PART_ILLISIBLE_MAX de ses lettres sont illisibles.
SUITE_DE_CONSONNES = re.compile(r"[bcdfghjklmnpqrstvwxz]{3,}")
PART_ILLISIBLE_MAX = 0.10


def _lettres_en_suites(mot: str) -> int:
    return sum(len(m) for m in SUITE_DE_CONSONNES.findall(mot.lower()))


def mot_illisible(mot: str) -> bool:
    """Mot sorti d'une police mal encodée (décalage de deux lettres) ; un sigle isolé peut être pris à tort."""
    lettres = [c for c in mot if c.isalpha()]
    if len(lettres) < 6 or sum(c.isupper() for c in lettres) < 0.8 * len(lettres):
        return False
    decale = "".join(chr((ord(c) - ord("A") - 2) % 26 + ord("A")) if "A" <= c <= "Z" else c for c in mot)
    return _lettres_en_suites(decale) < _lettres_en_suites(mot)


CONTROLE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sans_mots_illisibles(texte: str) -> str:
    """Recherche v2 (D-91) : mots illisibles et caractères de contrôle retirés, lignes conservées (le PDF ne change pas)."""
    return "\n".join(" ".join(m for m in ligne.split() if not mot_illisible(m))
                     for ligne in CONTROLE.sub(" ", texte).split("\n"))


def part_illisible(texte: str) -> float:
    """Part des caractères d'un texte qui appartiennent à des mots illisibles (0 pour un texte vide)."""
    mots = texte.split()
    total = sum(len(m) for m in mots)
    return sum(len(m) for m in mots if mot_illisible(m)) / total if total else 0.0


def extraire(document: Document) -> Document:
    """Texte de chaque page (numérotées à partir de 1) ; pages sans texte notées."""
    with pymupdf.open(document.chemin) as pdf:
        document.pages = [sans_cesures(page.get_text()) for page in pdf]
    document.pages_sans_texte = [i + 1 for i, t in enumerate(document.pages) if len(t.strip()) < CARACTERES_MIN]
    return document


def _blocs(document: Document) -> list[tuple[int, str, bool]]:
    """(page, texte, est_un_titre) pour chaque bloc non vide, dans l'ordre du document."""
    blocs = []
    for numero, texte in enumerate(document.pages, start=1):
        for bloc in re.split(r"\n\s*\n", texte):
            lignes = [ligne.strip() for ligne in bloc.splitlines() if ligne.strip()]
            if not lignes:
                continue
            titre = len(lignes) == 1 and len(lignes[0].split()) <= 12 and bool(TITRE.match(lignes[0]))
            blocs.append((numero, " ".join(lignes), titre))
    return blocs


def version_recherche(environ: dict[str, str] | None = None) -> str:
    """AGRO_RECHERCHE_VERSION : « v1 » (défaut, système retenu) ou « v2 » (essai non retenu, D-91) ; sinon refus."""
    version = (os.environ if environ is None else environ).get("AGRO_RECHERCHE_VERSION", "") or VERSION_DEFAUT
    if version not in DECOUPAGES:
        raise ValueError(f"AGRO_RECHERCHE_VERSION inconnue : {version!r} (attendu : {', '.join(DECOUPAGES)})")
    return version


def decouper(document: Document, mots_min: int = MOTS_MIN, mots_max: int = MOTS_MAX,
             recouvrement: int = RECOUVREMENT) -> list[Passage]:
    """Passages de mots_max mots au plus, recouvrement de `recouvrement` mots entre passages consécutifs."""
    if not 0 <= recouvrement < mots_min <= mots_max:
        raise ValueError("il faut 0 ≤ recouvrement < mots_min ≤ mots_max")
    meta = {"doc_id": document.doc_id, "titre": document.titre, "editeur": document.editeur,
            "date": document.date, "url": document.url, "culture": document.culture}
    passages: list[Passage] = []
    courant: list[tuple[str, int]] = []                       # (mot, page)

    def emettre() -> None:
        nonlocal courant
        if courant and len(courant) > (recouvrement if passages else 0):
            passages.append(Passage(document.doc_id, len(passages) + 1, " ".join(m for m, _ in courant),
                                    courant[0][1], courant[-1][1], meta))
            courant = courant[-recouvrement:] if recouvrement else []

    for page, texte, titre in _blocs(document):
        if titre and len(courant) >= mots_min:                # coupe à un titre de section si le passage est assez long
            emettre()
        for mot in texte.split():
            courant.append((mot, page))
            if len(courant) >= mots_max:
                emettre()
    emettre()
    return passages
