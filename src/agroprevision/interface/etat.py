"""État partagé des pages Streamlit : client de l'API, session (jeton en mémoire seulement), erreurs, assistant.

Les objets vivent dans `st.session_state` ; les tests (streamlit.testing.v1.AppTest) y injectent un faux client
ou un faux assistant. Le jeton n'est jamais écrit sur disque ni affiché.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, Any

from agroprevision.interface.client_api import ClientAPI, Resultat, Session

if TYPE_CHECKING:
    from agroprevision.interface.assistant import Assistant

RACINE = Path(__file__).resolve().parents[3]
URL_API_DEFAUT = "http://127.0.0.1:8000"
ROLES_LISIBLES = {
    "technicien": "technicien", "responsable_cooperative": "responsable de coopérative", "producteur": "producteur",
    "data_scientist": "data scientist", "administrateur": "administrateur",
}
CONNEXION_REQUISE = "Connectez-vous d'abord"
LIEN_ACCUEIL = "[Aller à l'écran de connexion](/)"


def client(st: Any) -> ClientAPI:
    if "client_api" not in st.session_state:
        st.session_state["client_api"] = ClientAPI(os.environ.get("AGRO_API_URL", URL_API_DEFAUT))
    return st.session_state["client_api"]


def session(st: Any) -> Session:
    """Session courante, ou arrêt de la page avec un message (jamais d'exception visible)."""
    s = st.session_state.get("session")
    if s is None:
        st.info(CONNEXION_REQUISE)
        st.markdown(LIEN_ACCUEIL)
        st.stop()
    return s


def erreur(st: Any, resultat: Resultat, cle: str) -> None:
    """Message français et bouton « Réessayer » ; la page s'arrête proprement."""
    st.error(resultat.message)
    if st.button("Réessayer", key=f"reessayer_{cle}"):
        st.rerun()
    st.stop()


def perimetre(st: Any, s: Session) -> dict[str, Any]:
    r = client(st).get("/perimetre", s)
    if not r.ok:
        erreur(st, r, "perimetre")
    return dict(r.donnees)


def empreinte_index(racine: Path = RACINE) -> str:
    return str(json.loads((racine / "docs" / "resultats" / "US23_ingestion.json").read_text(encoding="utf-8"))
               ["empreinte_index_sha256"])


def construire_assistant(c: ClientAPI, environ: dict[str, str] | None = None) -> Assistant:  # pragma: no cover
    """Vrais modèles (e5-small hors ligne, index Chroma, Gemini) : chargés au premier usage, hors des tests."""
    from agroprevision.interface.assistant import Assistant, CompteurAppels
    from agroprevision.rag.cache import CacheReponses
    from agroprevision.rag.chaine import (
        DELAI_LECTURE_ASSISTANT_S,
        LIMITEUR_PARTAGE,
        ClientGemini,
        ConfigurationLLM,
        creer_transport_httpx,
    )
    from agroprevision.rag.index import EncodeurE5, ouvrir_index, rechercher

    env = dict(os.environ) if environ is None else environ
    env["AGRO_GEMINI_MODELES_RELAIS"] = ""                     # relais désactivé (décision de Saliou du 04/11)
    collection, encodeur = ouvrir_index(RACINE / "artefacts" / "index_rag"), EncodeurE5()
    compteur = CompteurAppels(creer_transport_httpx(DELAI_LECTURE_ASSISTANT_S))
    try:
        llm: Any = ClientGemini(env, transport=compteur)
    except ConfigurationLLM:
        llm = None
    return Assistant(llm, lambda q, culture: rechercher(q, collection, encodeur, culture=culture), c.appel_prevision(),
                     CacheReponses(RACINE / "artefacts" / "cache_reponses"), empreinte_index(),
                     compteur=compteur, limiteur=LIMITEUR_PARTAGE, modele=getattr(llm, "modele", None))


def assistant(st: Any) -> Assistant:
    if "assistant" not in st.session_state:  # pragma: no cover - vrais modèles ; les tests injectent l'assistant
        with st.spinner("Chargement de l'assistant (recherche dans les documents)…"):
            st.session_state["assistant"] = construire_assistant(client(st))
    return st.session_state["assistant"]
