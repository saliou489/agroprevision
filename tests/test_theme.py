"""Thème sobre et bandeaux cohérents (consigne 33) : présentation seulement ; les textes d'honnêteté ne changent pas."""

import sys
import tomllib
from pathlib import Path

import yaml
from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "tests"))

from test_assistant_interface import FauxLLM, assistant, page  # noqa: E402

from agroprevision.interface import style  # noqa: E402
from agroprevision.interface.assistant import BANDEAU_FORCE  # noqa: E402
from agroprevision.rag.chaine import BANDEAU_SECOURS  # noqa: E402


def test_theme_clair_force_vert_fonce_blanc_gris():
    theme = tomllib.loads((RACINE / ".streamlit" / "config.toml").read_text(encoding="utf-8"))["theme"]
    assert theme == {"base": "light", "primaryColor": "#2F5D3A", "backgroundColor": "#FFFFFF",
                     "secondaryBackgroundColor": "#F3F5F2", "textColor": "#1F2933", "font": "sans-serif"}


def test_le_service_interface_lit_le_theme_depuis_le_depot_monte():
    """Le service monte le dépôt dans /app et s'y lance : .streamlit/config.toml y est lu, sans copie dans l'image."""
    service = yaml.safe_load((RACINE / "docker-compose.yml").read_text(encoding="utf-8"))["services"]["interface"]
    assert ".:/app" in service["volumes"] and service["working_dir"] == "/app"
    assert ".streamlit" not in (RACINE / ".dockerignore").read_text(encoding="utf-8")


def test_style_applique_avant_chaque_page_et_bordure_des_bandeaux():
    assert "style.appliquer(st)" in (RACINE / "dashboard" / "Accueil.py").read_text(encoding="utf-8")
    assert "border-left" in style.CSS and "stAlertContainer" in style.CSS


def test_bandeau_garde_le_texte_exact(tmp_path):
    at = page(assistant(FauxLLM([]), tmp_path))
    at.toggle[0].set_value(True).run()
    at.chat_input[0].set_value("Quel taux de germination ?").run()
    assert not at.exception and at.warning[0].value == BANDEAU_FORCE and at.warning[0].icon == style.ICONE_BANDEAU
    assert BANDEAU_SECOURS == "Mode de secours : le service de génération est momentanément indisponible."


def test_aucun_autre_appel_direct_a_st_warning_dans_les_pages():
    for chemin in (RACINE / "dashboard").rglob("*.py"):
        assert "st.warning(" not in chemin.read_text(encoding="utf-8"), chemin


def test_menu_jamais_force_a_cache():
    """position="hidden" sans session empêchait le menu d'apparaître après la connexion ; AppTest ne le voit pas."""
    assert 'position="hidden"' not in (RACINE / "dashboard" / "Accueil.py").read_text(encoding="utf-8")


def test_accueil_applique_le_theme_sans_exception():
    assert not AppTest.from_file(str(RACINE / "dashboard" / "Accueil.py"), default_timeout=60).run().exception
