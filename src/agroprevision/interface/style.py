"""Présentation commune (consigne 33) : espacements, titres et bandeaux. Aucune donnée, aucun calcul.

Le fichier .streamlit/config.toml porte le thème ; ce style n'ajoute que ce que le thème ne règle pas.
"""

from __future__ import annotations

from typing import Any

ICONE_BANDEAU = ":material/info:"
CSS = """<style>
.stMainBlockContainer { padding-top: 2.5rem; max-width: 72rem; }
h1 { font-size: 2rem; font-weight: 600; }
h2, h3 { font-weight: 600; }
[data-testid="stAlertContainer"] { border-left: 4px solid currentColor; border-radius: 2px; }
</style>"""


def appliquer(st: Any) -> None:
    """Appelé par l'entrée de l'interface : avec st.navigation, elle s'exécute avant chaque page."""
    st.html(CSS)


def bandeau(st: Any, texte: str) -> None:
    """Un seul style pour les bandeaux d'honnêteté : le texte dit l'état, l'icône et la couleur ne font qu'accompagner."""
    st.warning(texte, icon=ICONE_BANDEAU)
