"""ARC-01 (consigne 32) : seule l'API charge un paquet de modèle ; l'interface et le RAG passent par l'API.

Analyse statique des imports, sans rien exécuter. Voir docs/revue_architecture.md.
"""

import ast
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
INTERDITS = ("agroprevision.final", "agroprevision.prevision", "agroprevision.models", "joblib", "lightgbm", "mlflow")
SANS_MODELE = sorted(p for d in ("src/agroprevision/interface", "src/agroprevision/rag", "dashboard")
                     for p in (RACINE / d).rglob("*.py"))


def imports(chemin: Path) -> set[str]:
    arbre = ast.parse(chemin.read_text(encoding="utf-8"))
    noms: set[str] = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Import):
            noms |= {a.name for a in noeud.names}
        elif isinstance(noeud, ast.ImportFrom) and noeud.module:
            noms.add(noeud.module)
    return noms


def interdit(nom: str) -> bool:
    return any(nom == x or nom.startswith(x + ".") for x in INTERDITS)


def test_le_perimetre_analyse_n_est_pas_vide():
    assert len(SANS_MODELE) >= 10 and any(p.name == "agent.py" for p in SANS_MODELE)
    assert any(p.name == "Accueil.py" for p in SANS_MODELE)


@pytest.mark.parametrize("chemin", SANS_MODELE, ids=lambda p: p.name)
def test_interface_et_rag_ne_chargent_aucun_modele_de_prevision(chemin):
    assert not {n for n in imports(chemin) if interdit(n)}, chemin


def test_dans_src_seule_l_api_charge_un_paquet_pour_un_service():
    """Hors de final.py (qui définit charger) : api/app.py, et la démonstration en ligne de commande de prevision.py."""
    appelants = set()
    for p in (RACINE / "src" / "agroprevision").rglob("*.py"):
        for noeud in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if isinstance(noeud, ast.Call) and getattr(noeud.func, "id", "") == "charger":
                appelants.add(p.relative_to(RACINE / "src" / "agroprevision").as_posix())
    assert appelants == {"api/app.py", "prevision.py"}
    source = (RACINE / "src" / "agroprevision" / "prevision.py").read_text(encoding="utf-8")
    assert source.index("def main(") < source.index("paquet = charger(dossier)")
