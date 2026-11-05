"""Logique de la page « Assistant » (EF-34, US26) : chaîne RAG ou agent, et états d'honnêteté affichés en texte.

* Aucun état ne passe par la seule couleur : chaque état produit une phrase (`Affichage.mentions`).
* La question n'est jamais écrite dans un journal : le journal des prompts reste en mémoire (`Journal()` sans
  fichier) et n'est pas conservé après la réponse.
* Le cache (D-84) reçoit toujours l'empreinte de l'index (obligatoire depuis la consigne 23).
* « Forcer le mode de secours » remplace le LLM par un fournisseur qui n'envoie rien : le bandeau D-75 s'affiche.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable

from agroprevision.interface.libelles import fr
from agroprevision.rag.agent import BANDEAU_PREVISION, PARCELLE_REELLE, AppelAPI, executer
from agroprevision.rag.cache import CacheReponses
from agroprevision.rag.chaine import (
    BANDEAU_PASSAGES,
    BANDEAU_SECOURS,
    RAISON_REPLI,
    ErreurConfiguration,
    ErreurDisponibilite,
    ErreurLLM,
    FournisseurLLM,
    Journal,
    Limiteur,
    ModeMinimal,
    repondre,
)

Recherche = Callable[[str, str | None], dict]

QUESTION_DE_PREVISION = re.compile(r"\b(rendement|prévision|prevision|prévoir|prevoir|récolte prévue)s?\b", re.IGNORECASE)
MENTION_RELAIS = "Réponse d'un modèle de relais ({modele}), non évalué sur les 20 questions de référence."
MENTION_MEMORISEE = "Réponse mémorisée : réponse d'origine du {date} (aucun nouvel appel au service de génération)."
# Consigne 29 : en répétition, le bandeau de panne de D-75 (« momentanément indisponible ») serait faux : il est
# REMPLACÉ par ce bandeau, en tête. La vraie panne garde BANDEAU_SECOURS, inchangé.
BANDEAU_FORCE = ("Mode de secours FORCÉ pour la répétition (choix de l'utilisateur, pas une panne) : "
                 "aucune requête n'est envoyée à Google.")
MENTION_PREVISION = ("Chiffre calculé par le modèle de prévision (gabarit), pas par le modèle de langue : intervalle "
                     "probable de {q10} à {q90} t/ha (80 %).")
MENTION_MINIMAL = ("Mode minimal : aucun service de génération n'est configuré ; voici les passages les plus proches, "
                   "sans rédaction.")
REFUS = {
    "refus-donnees-personnelles": "Refus volontaire, pas une panne : la question contient une donnée personnelle "
                                  "(téléphone, adresse électronique ou longue suite de chiffres) ; elle n'a pas été envoyée.",
    "refus-seuil": "Refus volontaire, pas une panne : aucun passage des documents n'est assez proche de la question.",
    "refus-llm": "Refus volontaire, pas une panne : les documents disponibles ne contiennent pas la réponse.",
    "refus-forme": "Refus volontaire, pas une panne : la réponse rédigée a été écartée parce qu'elle n'était pas fiable "
                   "(chiffre ou citation non vérifiable).",
    "tours-epuises": "Réponse incomplète, pas une panne : l'assistant n'a pas pu terminer sa recherche.",
}
PANNE_CONFIGURATION = ("Panne : le service de génération a refusé la requête (configuration : clé, modèle ou format). "
                       "Prévenez l'administrateur ; ce n'est pas un refus de l'assistant.")
PANNE_AUTRE = "Panne : le service de génération a échoué. Réessayez ; ce n'est pas un refus de l'assistant."


@dataclass
class Affichage:
    texte: str
    sources: list[str]
    mentions: list[str]
    etat: str                                       # reponse, secours, memorisee, refus, panne, minimal
    chemin: str                                     # chaine ou agent
    modele: str | None = None


class SecoursForce:
    """Fournisseur de répétition : simule l'indisponibilité sans rien envoyer (D-75 affiché, aucun appel)."""

    nom = "secours-force"
    externe = True                                  # mêmes refus D-71 et D-73 qu'avec le vrai service

    def generer(self, systeme: str, messages: list[dict[str, str]]) -> str:
        raise ErreurDisponibilite("mode de secours forcé (répétition)")


@dataclass
class CompteurAppels:
    """Transport compté : nombre d'appels HTTP réellement partis vers Google pendant la session."""

    transport: Callable[..., Any]
    appels: int = 0

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.appels += 1
        return self.transport(*args, **kwargs)


def chemin_de(question: str) -> str:
    """Agent si la question nomme une parcelle ou parle de rendement ou de prévision ; sinon la chaîne documentaire."""
    return "agent" if PARCELLE_REELLE.search(question) or QUESTION_DE_PREVISION.search(question) else "chaine"


def _sources(citations: list[dict]) -> list[str]:
    return [f"{c['titre']} ({c['doc_id']}), pages {c['pages']}" for c in citations]


def _sans_bandeau(texte: str) -> tuple[str, bool]:
    for prefixe in (BANDEAU_PASSAGES, BANDEAU_PREVISION, BANDEAU_SECOURS):
        if texte.startswith(prefixe):
            return texte[len(prefixe):].strip(), True
    return texte, False


def _date_lisible(date_utc: str | None) -> str:
    if not date_utc:
        return "date inconnue"
    jour, _, heure = date_utc.partition("T")
    a, m, j = jour.split("-")
    return f"{j}/{m}/{a} à {heure[:5]} UTC"


@dataclass
class Assistant:
    llm: FournisseurLLM | None
    recherche: Recherche
    appeler_api: AppelAPI
    cache: CacheReponses | None = None
    empreinte_index: str = ""
    compteur: CompteurAppels | None = None
    limiteur: Limiteur | None = None
    modele: str | None = None
    historique: list[tuple[str, Affichage]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.cache is not None and not self.empreinte_index.strip():   # consigne 23 : empreinte obligatoire
            raise ValueError("cache sans empreinte de l'index : refusé")

    def etat_quota(self) -> str:
        """Compteur discret pour la démonstration : appels partis vers Google et places libres du limiteur."""
        if self.llm is None:
            return "Aucun service de génération configuré : aucun appel à Google."
        faits = self.compteur.appels if self.compteur else 0
        places = (f"{self.limiteur.places_libres(self.modele)} sur {self.limiteur.limite}"
                  if self.limiteur and self.modele else "inconnu")
        return (f"Appels réels à Google cette session : {faits}. Places libres du limiteur dans la minute : {places}. "
                "Quota gratuit lu chez Google : 20 requêtes par jour et par modèle.")

    def poser(self, question: str, jeton: str, forcer_secours: bool = False) -> Affichage:
        question = question.strip()
        llm: Any = SecoursForce() if forcer_secours else self.llm
        chemin = chemin_de(question)
        try:
            affichage = (self._agent(question, llm, jeton) if chemin == "agent" else self._chaine(question, llm))
        except ErreurConfiguration:
            affichage = Affichage("", [], [PANNE_CONFIGURATION], "panne", chemin)
        except ErreurLLM:
            affichage = Affichage("", [], [PANNE_AUTRE], "panne", chemin)
        if forcer_secours:
            affichage.mentions = [BANDEAU_FORCE] + [m for m in affichage.mentions if m != BANDEAU_SECOURS]
        self.historique.append((question, affichage))
        return affichage

    def _chaine(self, question: str, llm: Any) -> Affichage:
        if llm is None:                                       # aucune clé : mode minimal, jamais de cache
            r = repondre(question, self.recherche, ModeMinimal(), Journal())
            return Affichage(r.texte, _sources(r.citations), [MENTION_MINIMAL], "minimal", "chaine")
        cache = None if isinstance(llm, SecoursForce) else self.cache
        r = repondre(question, self.recherche, llm, Journal(), cache=cache, empreinte_index=self.empreinte_index)
        texte, secours = _sans_bandeau(r.texte)
        mentions, etat = [], "reponse"
        if secours or r.raison == RAISON_REPLI:
            mentions.append(BANDEAU_SECOURS)
            etat = "secours"
        elif r.mode == "cache":
            mentions.append(MENTION_MEMORISEE.format(date=_date_lisible(r.date_origine)))
            etat = "memorisee"
        elif r.mode in REFUS:
            mentions.append(REFUS[r.mode])
            etat = "refus"
        if r.relais and r.modele:
            mentions.append(MENTION_RELAIS.format(modele=r.modele))
        return Affichage(texte, _sources(r.citations), mentions, etat, "chaine", r.modele)

    def _agent(self, question: str, llm: Any, jeton: str) -> Affichage:
        if llm is None:
            return self._chaine(question, None)
        previsions: list[dict] = []

        def appeler(parcelle_id: str, jour: str, jeton_: str) -> tuple[int, dict]:
            statut, corps = self.appeler_api(parcelle_id, jour, jeton_)
            if statut == 200:
                previsions.append(corps)
            return statut, corps

        r = executer(question, llm, jeton, appeler, self.recherche, Journal())
        texte, secours = _sans_bandeau(r.texte)
        mentions, etat = [], "reponse"
        if secours or r.raison == RAISON_REPLI:
            mentions.append(BANDEAU_SECOURS)
            etat = "secours"
        elif r.mode in REFUS:
            mentions.append(REFUS[r.mode])
            etat = "refus"
        if previsions and (r.mode.startswith("gabarit") or secours):
            p = previsions[-1]
            mentions.append(MENTION_PREVISION.format(q10=fr(p.get("q10")), q90=fr(p.get("q90"))))
        if r.relais and r.modele:
            mentions.append(MENTION_RELAIS.format(modele=r.modele))
        return Affichage(texte, _sources(r.citations), mentions, etat, "agent", r.modele)
