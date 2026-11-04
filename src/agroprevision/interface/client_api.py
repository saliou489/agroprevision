"""Client de l'API pour l'interface (US22, D-88) : jeton de l'utilisateur, erreurs en français, sans trace technique.

Le jeton n'est jamais écrit ailleurs qu'en mémoire de session (Streamlit) ; il n'apparaît ni dans un message
d'erreur ni dans un journal. Une API arrêtée donne un message et non une exception.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

# (méthode, url, params, données de formulaire, en-têtes) -> (statut, corps JSON)
TransportAPI = Callable[[str, str, dict[str, Any] | None, dict[str, str] | None, dict[str, str]], tuple[int, Any]]

API_INJOIGNABLE = "L'API de prévision ne répond pas. Vérifiez qu'elle est démarrée, puis cliquez sur « Réessayer »."
MESSAGES = {
    401: "Votre session a expiré ou vos identifiants sont incorrects. Reconnectez-vous.",
    403: "Accès refusé : ces données sont hors de votre périmètre.",
    404: "Élément introuvable pour cette campagne.",
    503: "Le service de prévision n'est pas prêt (modèle ou fichier de résultats absent). Prévenez l'administrateur.",
}
ERREUR_INATTENDUE = "Erreur inattendue du service. Réessayez ; si elle persiste, prévenez l'administrateur."


@dataclass
class Resultat:
    ok: bool
    donnees: Any = None
    message: str = ""
    statut: int | None = None


@dataclass
class Session:
    identifiant: str
    role: str
    jeton: str

    def __repr__(self) -> str:                      # le jeton ne s'affiche jamais, même en débogage
        return f"Session(identifiant={self.identifiant!r}, role={self.role!r}, jeton=***)"


def transport_httpx(delai_s: float = 30.0) -> TransportAPI:  # pragma: no cover - réseau local vers l'API
    import httpx

    def envoyer(methode: str, url: str, params: dict[str, Any] | None, donnees: dict[str, str] | None,
                entetes: dict[str, str]) -> tuple[int, Any]:
        r = httpx.request(methode, url, params=params, data=donnees, headers=entetes, timeout=delai_s)
        try:
            return r.status_code, r.json()
        except ValueError:
            return r.status_code, None
    return envoyer


def message_d_erreur(statut: int, corps: Any) -> str:
    """Message français : le détail de l'API s'il est une phrase (422, déjà en français), sinon le message type."""
    detail = corps.get("detail") if isinstance(corps, dict) else None
    if statut == 422:
        if isinstance(detail, str):
            return f"Demande impossible : {detail}."
        return "Demande invalide : vérifiez la date (AAAA-MM-JJ) et les filtres."
    return MESSAGES.get(statut, ERREUR_INATTENDUE)


class ClientAPI:
    def __init__(self, base: str, transport: TransportAPI | None = None) -> None:
        self.base = base.rstrip("/")
        self._transport = transport or transport_httpx()

    def _envoyer(self, methode: str, chemin: str, params: dict[str, Any] | None = None,
                 donnees: dict[str, str] | None = None, jeton: str | None = None) -> Resultat:
        entetes = {"Authorization": f"Bearer {jeton}"} if jeton else {}
        try:
            statut, corps = self._transport(methode, f"{self.base}{chemin}", params, donnees, entetes)
        except Exception:                            # API arrêtée, réseau, délai : jamais de trace ni de jeton
            return Resultat(False, message=API_INJOIGNABLE)
        if statut == 200:
            return Resultat(True, corps, statut=200)
        return Resultat(False, message=message_d_erreur(statut, corps), statut=statut)

    def connexion(self, identifiant: str, mot_de_passe: str) -> tuple[Session | None, str]:
        r = self._envoyer("POST", "/auth/jeton", donnees={"username": identifiant, "password": mot_de_passe})
        if not r.ok:
            if r.statut == 401:
                return None, "Identifiant ou mot de passe incorrect."
            return None, r.message
        return Session(identifiant, str(r.donnees["role"]), str(r.donnees["access_token"])), ""

    def sante(self) -> Resultat:
        return self._envoyer("GET", "/sante")

    def get(self, chemin: str, session: Session, **params: Any) -> Resultat:
        return self._envoyer("GET", chemin, params=params or None, jeton=session.jeton)

    def appel_prevision(self) -> Callable[[str, str, str], tuple[int, dict]]:
        """Outil de prévision de l'agent (D-70) : /previsions avec le jeton de l'utilisateur (ses droits, D-59)."""
        def appeler(parcelle_id: str, jour: str, jeton: str) -> tuple[int, dict]:
            try:
                statut, corps = self._transport("GET", f"{self.base}/previsions",
                                                {"parcelle_id": parcelle_id, "date": jour}, None,
                                                {"Authorization": f"Bearer {jeton}"})
            except Exception:
                return 503, {"detail": "API injoignable"}
            return statut, corps if isinstance(corps, dict) else {}
        return appeler
