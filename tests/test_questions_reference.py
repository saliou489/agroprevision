"""Les 20 questions de référence de Saliou (consigne 21) : format seulement, aucune question n'est modifiée."""

import csv
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
FICHIER = RACINE / "docs" / "rag" / "questions_reference.csv"
COLONNES = ["id", "question", "type", "culture", "document_attendu", "reponse_attendue_resume", "a_refuser"]


def test_vingt_questions_sept_colonnes_utf8_lf():
    brut = FICHIER.read_bytes()
    assert b"\r\n" not in brut and not brut.startswith(b"\xef\xbb\xbf") and brut.endswith(b"\n")
    with FICHIER.open(encoding="utf-8", newline="") as f:
        lecteur = csv.DictReader(f)
        lignes = list(lecteur)
    assert lecteur.fieldnames == COLONNES and len(lignes) == 20
    assert [r["id"] for r in lignes] == [f"Q{i:02d}" for i in range(1, 21)]
    assert all(None not in r and all(r[c].strip() for c in COLONNES) for r in lignes)
    assert {r["a_refuser"] for r in lignes} <= {"oui", "non", "partiel"}
    assert sum(r["a_refuser"] == "oui" for r in lignes) == 5
    assert not any("2025" in r["question"] for r in lignes)            # protocole T scellé
