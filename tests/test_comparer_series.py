"""Comparaison eval-v1 / eval-v2 (consigne 26) : marques de changement, liste prioritaire, eval-v1 jamais modifiée."""

import json
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "scripts"))

import comparer_series as C  # noqa: E402


def q(i, mode="gemini", citations=(("S08", "1-4"),), temps=4.0, **verifs):
    return {"id": i, "mode": mode, "reponse_affichee": "texte", "temps_total_s": temps,
            "citations": [{"doc_id": d, "pages": p} for d, p in citations], "verifications": {"francais": True} | verifs}


def ecrire(racine, serie, questions):
    dossier = racine / "artefacts" / "evaluation_reference" / serie
    dossier.mkdir(parents=True)
    (dossier / "resultats.json").write_text(json.dumps({"questions": questions}), encoding="utf-8")
    return dossier / "resultats.json"


def test_comparaison_et_priorites(tmp_path):
    v1 = [q("Q01"), q("Q02", citations=(("S08", "4-5"),)), q("Q03", mode="refus-llm", citations=())]
    v2 = [q("Q01", citations=(("S08", "1-4"),)), q("Q02", citations=(("S09", "4"),)), q("Q03", citations=(("S06", "3-4"),))]
    chemin_v1 = ecrire(tmp_path, "eval-v1", v1)
    ecrire(tmp_path, "eval-v2", v2)
    avant = chemin_v1.read_bytes()
    (tmp_path / "docs" / "resultats").mkdir(parents=True)
    for f in C.B.FICHES:
        shutil.copyfile(RACINE / "docs" / "resultats" / f, tmp_path / "docs" / "resultats" / f)
    fiche = tmp_path / "docs" / "resultats" / "evaluation_reference_eval-v2_relecture.md"
    fiche.write_text("# Fiche de relecture\n\n## Q01\n", encoding="utf-8")
    assert C.main(tmp_path) == 0
    md = (tmp_path / "docs" / "resultats" / "comparaison_eval-v1_eval-v2.md").read_text(encoding="utf-8")
    assert "| Q01 | gemini | gemini |" in md and "| Q01 |" in md and "résultat optimiste" in md
    assert "Changements de mode : 1 (Q03)" in md and "ne comptent pas) : 2 (Q02, Q03)" in md
    texte = fiche.read_text(encoding="utf-8")
    assert texte.startswith("# Fiche de relecture\n\n## À relire en priorité") and texte.count(C.MARQUE_PRIORITE) == 1
    assert "Q02, Q03, Q05, Q08, Q13, Q14, Q15, Q17, Q19, Q20" in texte
    C.ajouter_priorites(fiche, ["Q01"])
    assert fiche.read_text(encoding="utf-8") == texte                                   # jamais deux fois
    assert chemin_v1.read_bytes() == avant                                              # eval-v1 intacte


def test_formats():
    assert C.mode({"erreur": {"message": "x"}}) == "erreur" and C.mode({}) == "non posée"
    assert C.cites({"citations": []}) == "aucun" and C.temps({}) == "—"
    assert C.echecs({"verifications": {"francais": True, "x": False}}) == "x" and C.echecs({}) == "—"
