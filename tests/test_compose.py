"""docker-compose.yml (consigne 24, D-89) : clé Gemini à fumee et interface seulement, relais désactivé dans
l'interface, ports hôte par variables avec des défauts hors de 8000 et 8501."""

from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]
SERVICES = yaml.safe_load((RACINE / "docker-compose.yml").read_text(encoding="utf-8"))["services"]


def test_cle_gemini_seulement_fumee_et_interface():
    avec_cle = sorted(n for n, s in SERVICES.items() if "AGRO_GEMINI_CLE" in (s.get("environment") or {}))
    assert avec_cle == ["fumee", "interface"]
    for nom in ("api", "dev"):
        assert not any(k.startswith("AGRO_GEMINI") for k in SERVICES[nom].get("environment") or {})


def test_interface_relais_desactive_et_api_par_le_reseau_interne():
    env = SERVICES["interface"]["environment"]
    assert env["AGRO_GEMINI_MODELES_RELAIS"] == "" and env["AGRO_API_URL"] == "http://api:8000"
    assert "AGRO_JWT_CLE" not in env and "AGRO_COMPTES" not in env               # le service n'a pas les secrets de l'API
    assert SERVICES["interface"]["profiles"] == ["interface"] and "healthcheck" in SERVICES["interface"]


def test_ports_par_variables_sans_collision():
    assert SERVICES["api"]["ports"] == ["127.0.0.1:${AGRO_API_PORT:-8010}:8000"]
    assert SERVICES["interface"]["ports"] == ["127.0.0.1:${AGRO_INTERFACE_PORT:-8511}:8501"]


def test_interface_sans_observateur_de_fichiers_ni_bouton_deploy():
    """Consigne 28 : au démarrage, l'observateur parcourait transformers (105 traces torchvision)."""
    commande = SERVICES["interface"]["command"]
    options = dict(zip(commande[3::2], commande[4::2]))
    assert options["--server.fileWatcherType"] == "none" and options["--client.toolbarMode"] == "minimal"
