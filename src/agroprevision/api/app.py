"""API REST AgroPrévision (EF-20) : prévision d'une parcelle à une date, parcelles d'une coopérative.

Démarrage (variables d'environnement, jamais de secret dans le dépôt, ENF-07) :
    AGRO_JWT_CLE        clé de signature des jetons (au moins 32 caractères) ; OBLIGATOIRE
    AGRO_COMPTES        fichier JSON des comptes (mots de passe hachés) ; OBLIGATOIRE
    AGRO_PAQUET         dossier du paquet de modèle, désigné EXPLICITEMENT (sinon les prévisions répondent 503)
    AGRO_DONNEES        dossier des fichiers nettoyés (défaut : data/clean)
    AGRO_JWT_DUREE_MIN  durée de vie d'un jeton, en minutes (défaut : 30)
    AGRO_PERFORMANCE    tableau comparatif servi par /performance (défaut : docs/resultats/US16_comparaison.csv)
    uvicorn agroprevision.api.app:creer_app --factory --no-access-log --host 0.0.0.0 --port 8000

Confidentialité (ENF-08) : le fond de 100 lignes d'apprentissage du paquet ne sort jamais (ni réponse,
ni erreur, ni journal) ; les journaux ne portent que la méthode, le gabarit de route, le statut et la durée.
"""

import logging
import os
import time
from datetime import date
from pathlib import Path
from typing import Annotated, Any

import jwt
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi import Path as Path_
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from agroprevision.api.donnees import RequeteImpossible, charger_donnees, verifier_campagne
from agroprevision.api.performance import charger_performance
from agroprevision.api.securite import (
    DUREE_DEFAUT_MIN,
    ROLES_DONNEES,
    ROLES_PREVISION,
    Compte,
    authentifier,
    charger_comptes,
    creer_jeton,
    lire_cle,
    lire_jeton,
)
from agroprevision.features import DECADE_PREVISION
from agroprevision.final import PaquetModele, charger
from agroprevision.prevision import SerieInexploitable, entrees_depuis_fichiers, prevoir

RACINE = Path(__file__).resolve().parents[3]
journal = logging.getLogger("agroprevision.api")
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/jeton", auto_error=False)
NON_AUTHENTIFIE = {"WWW-Authenticate": "Bearer"}
INTERVALLE = "intervalle de prévision à 80 % (q10-q90), calibré par conformal (CQR) ; q50 = médiane du modèle"


def _refus(code: int, message: str, entetes: dict | None = None) -> HTTPException:
    return HTTPException(status_code=code, detail=message, headers=entetes)


def charger_paquet(dossier: str | None) -> tuple[PaquetModele | None, str]:
    """Paquet désigné explicitement (aucun choix « dernier » ni alphabétique) ; sinon (None, raison)."""
    if not dossier:
        return None, "aucun paquet de modèle désigné (variable AGRO_PAQUET)"
    try:
        return charger(Path(dossier)), ""
    except (OSError, ValueError, KeyError):
        return None, "paquet de modèle désigné introuvable ou altéré (empreinte)"


def creer_app(environ: dict[str, str] | None = None) -> FastAPI:
    env = dict(os.environ) if environ is None else environ
    cle = lire_cle(env)                                         # refus de démarrer sans clé
    comptes = charger_comptes(env.get("AGRO_COMPTES"))
    duree = int(env.get("AGRO_JWT_DUREE_MIN", DUREE_DEFAUT_MIN))
    donnees = charger_donnees(env.get("AGRO_DONNEES") or RACINE / "data" / "clean")
    paquet, raison_paquet = charger_paquet(env.get("AGRO_PAQUET"))
    try:                                                        # D-90 : lu une fois, au démarrage
        performance_servie: dict[str, Any] | None = charger_performance(
            env.get("AGRO_PERFORMANCE") or RACINE / "docs" / "resultats" / "US16_comparaison.csv")
    except (OSError, KeyError, ValueError):
        performance_servie = None
    if not journal.handlers:                                    # journal des requêtes visible sous uvicorn
        gestionnaire = logging.StreamHandler()
        gestionnaire.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s : %(message)s"))
        journal.addHandler(gestionnaire)
        journal.setLevel(logging.INFO)

    app = FastAPI(title="AgroPrévision — API de prévision des rendements", version="0.1.0",
                  description="Prévision probabiliste à la décade 7 (US21). Authentification JWT (ENF-06). "
                              "La campagne 2025 n'est pas proposée par l'API ; évaluée une seule fois hors API, "
                              "voir le rapport.")

    @app.middleware("http")
    async def journaliser(request: Request, call_next):
        debut = time.perf_counter()
        try:
            reponse = await call_next(request)
        except Exception as erreur:
            # Arrêtée ici : sinon Starlette la relance et uvicorn journalise la trace AVEC son message,
            # qui peut contenir des données (parcelle, fond). On ne journalise que le type.
            journal.error("erreur interne %s", type(erreur).__name__)
            reponse = JSONResponse(status_code=500, content={"detail": "erreur interne"})
        route = request.scope.get("route")
        gabarit = getattr(route, "path", "inconnue")             # gabarit, jamais le chemin réel ni la requête
        journal.info("%s %s %s %.1f ms", request.method, gabarit, reponse.status_code,
                     1000 * (time.perf_counter() - debut))
        return reponse

    @app.exception_handler(RequestValidationError)
    async def entree_invalide(request: Request, erreur: RequestValidationError) -> JSONResponse:
        detail = [{"loc": list(e.get("loc", ())), "msg": e.get("msg", ""), "type": e.get("type", "")}
                  for e in erreur.errors()]                     # sans « input » ni « ctx »
        return JSONResponse(status_code=422, content={"detail": detail})

    def compte_courant(jeton: Annotated[str | None, Depends(oauth2)]) -> Compte:
        if not jeton:
            raise _refus(401, "authentification requise (jeton Bearer)", NON_AUTHENTIFIE)
        try:
            charge = lire_jeton(jeton, cle)
        except jwt.ExpiredSignatureError:
            raise _refus(401, "jeton expiré", NON_AUTHENTIFIE) from None
        except jwt.InvalidTokenError:
            raise _refus(401, "jeton invalide", NON_AUTHENTIFIE) from None
        compte = comptes.get(charge["sub"])
        if compte is None or compte.role != charge["role"]:
            raise _refus(401, "jeton invalide", NON_AUTHENTIFIE)
        return compte

    def acces_donnees(compte: Annotated[Compte, Depends(compte_courant)]) -> Compte:
        if compte.role not in ROLES_DONNEES:                    # producteur : jamais de liste (D-59)
            raise _refus(403, f"rôle « {compte.role} » sans accès aux listes de parcelles")
        return compte

    def acces_prevision(compte: Annotated[Compte, Depends(compte_courant)]) -> Compte:
        if compte.role not in ROLES_PREVISION:
            raise _refus(403, f"rôle « {compte.role} » sans accès aux prévisions")
        return compte

    def parametres_connus(*noms: str):
        def verifier(request: Request) -> None:
            inconnus = sorted(set(request.query_params) - set(noms))
            if inconnus:
                raise RequestValidationError([{"loc": ["query", n], "msg": "paramètre inconnu",
                                               "type": "extra_forbidden"} for n in inconnus])
        return Depends(verifier)

    @app.get("/sante", tags=["service"])
    def sante() -> dict[str, Any]:
        return {"statut": "ok", "paquet_charge": paquet is not None,
                "version_modele": paquet.metadonnees.get("version") if paquet else None}

    @app.post("/auth/jeton", tags=["authentification"])
    def jeton(formulaire: Annotated[OAuth2PasswordRequestForm, Depends()]) -> dict[str, Any]:
        compte = authentifier(comptes, formulaire.username, formulaire.password)
        if compte is None:
            raise _refus(401, "identifiant ou mot de passe incorrect", NON_AUTHENTIFIE)
        return {"access_token": creer_jeton(compte, cle, duree), "token_type": "bearer",
                "expire_dans_s": duree * 60, "role": compte.role}

    @app.get("/cooperatives/{cooperative}/parcelles", tags=["parcelles"],
             dependencies=[parametres_connus()])
    def parcelles_cooperative(cooperative: str, compte: Annotated[Compte, Depends(acces_donnees)]) -> dict[str, Any]:
        if not compte.voit_cooperative(cooperative):
            raise _refus(403, "coopérative hors de votre périmètre")
        if cooperative not in donnees.cooperatives():
            raise _refus(404, "coopérative inconnue")
        p = donnees.parcelles_de(cooperative)
        return {"cooperative": cooperative, "campagnes": sorted(int(a) for a in p["annee"].unique()),
                "n_lignes": len(p), "parcelles": p.to_dict(orient="records")}

    @app.get("/previsions", tags=["prévision"], dependencies=[parametres_connus("parcelle_id", "date", "expliquer")])
    def prevision(compte: Annotated[Compte, Depends(acces_prevision)],
                  parcelle_id: Annotated[str, Query(min_length=1, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")],
                  jour: Annotated[date, Query(alias="date", description="date de la demande (AAAA-MM-JJ), D-19")],
                  expliquer: bool = True) -> dict[str, Any]:
        if paquet is None:
            raise _refus(503, raison_paquet)
        try:
            verifier_campagne(jour, donnees.annees)
        except RequeteImpossible as erreur:
            raise _refus(422, str(erreur)) from None
        if compte.role == "producteur" and parcelle_id not in compte.parcelles:
            raise _refus(403, "parcelle hors de votre périmètre")  # avant la recherche : pas d'indice d'existence
        ligne = donnees.ligne(parcelle_id, jour.year)
        if ligne.empty:
            raise _refus(404, "parcelle inconnue pour cette campagne")
        if not compte.voit_parcelle(parcelle_id, str(ligne["cooperative"].iloc[0])):
            raise _refus(403, "parcelle hors de votre périmètre")
        try:
            ndvi, n_observees = donnees.ndvi_a_la_date(parcelle_id, jour)
            entrees, refus = entrees_depuis_fichiers(ligne, ndvi)
            if refus:
                raise RequeteImpossible(f"entrée refusée par le schéma : {next(iter(refus.values()))}")
            sortie = prevoir(paquet, entrees, expliquer=expliquer)[0]
        except (RequeteImpossible, SerieInexploitable) as erreur:
            raise _refus(422, str(erreur)) from None
        return sortie | {
            "date_demandee": jour.isoformat(), "decades_observees": n_observees,
            "decade_du_modele": DECADE_PREVISION, "intervalle": INTERVALLE,
            "versions": {"modele": paquet.metadonnees.get("version"), "commit_modele": paquet.metadonnees.get("commit_git"),
                         "donnees_sha256": donnees.versions}}

    def campagne_valide(jour: date) -> None:
        try:
            verifier_campagne(jour, donnees.annees)
        except RequeteImpossible as erreur:
            raise _refus(422, str(erreur)) from None

    @app.get("/cooperatives/{cooperative}/previsions", tags=["prévision"], dependencies=[parametres_connus("date")],
             summary="Prévisions de toutes les parcelles d'une coopérative (D-88)")
    def previsions_cooperative(cooperative: str, compte: Annotated[Compte, Depends(acces_donnees)],
                               jour: Annotated[date, Query(alias="date", description="date de la demande (AAAA-MM-JJ)")]
                               ) -> dict[str, Any]:
        """q10, q50 et q90 calibrés de chaque parcelle ; une parcelle sans prévision possible est listée avec sa raison."""
        if not compte.voit_cooperative(cooperative):
            raise _refus(403, "coopérative hors de votre périmètre")
        if cooperative not in donnees.cooperatives():
            raise _refus(404, "coopérative inconnue")
        if paquet is None:
            raise _refus(503, raison_paquet)
        campagne_valide(jour)
        liste = donnees.parcelles_de(cooperative)
        liste = liste[liste["annee"] == jour.year]
        lignes: list[dict[str, Any]] = []
        pretes: list[tuple[int, Any]] = []
        for p in liste.itertuples(index=False):
            ligne_ = {"parcelle_id": p.parcelle_id, "culture": p.culture, "surface_ha": float(p.surface_ha),
                      "q10": None, "q50": None, "q90": None, "decades_observees": None, "raison": None}
            try:
                ndvi, n_observees = donnees.ndvi_a_la_date(p.parcelle_id, jour)
                entrees, refus = entrees_depuis_fichiers(donnees.ligne(p.parcelle_id, jour.year), ndvi)
                if refus:
                    raise RequeteImpossible(f"entrée refusée par le schéma : {next(iter(refus.values()))}")
                ligne_["decades_observees"] = n_observees
                pretes.append((len(lignes), entrees[0]))
            except (RequeteImpossible, SerieInexploitable) as erreur:
                ligne_["raison"] = str(erreur)
            lignes.append(ligne_)
        if pretes:
            for (i, _), s in zip(pretes, prevoir(paquet, [e for _, e in pretes], expliquer=False), strict=True):
                lignes[i].update({q: float(s[q]) for q in ("q10", "q50", "q90")})
        return {"cooperative": cooperative, "campagne": jour.year, "date_demandee": jour.isoformat(),
                "unite": "t/ha", "intervalle": INTERVALLE, "decade_du_modele": DECADE_PREVISION,
                "version_modele": paquet.metadonnees.get("version"), "parcelles": lignes}

    @app.get("/parcelles/{parcelle_id}/ndvi", tags=["parcelles"], dependencies=[parametres_connus("date")],
             summary="Courbe NDVI d'une parcelle arrêtée à la date, et moyenne de sa culture (D-88)")
    def ndvi_parcelle(parcelle_id: Annotated[str, Path_(min_length=1, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")],
                      compte: Annotated[Compte, Depends(acces_prevision)],
                      jour: Annotated[date, Query(alias="date", description="date de la demande (AAAA-MM-JJ)")]
                      ) -> dict[str, Any]:
        """NDVI brut aux décades observées à la date, jamais au-delà de la décade 7 ; nuages : valeur absente."""
        campagne_valide(jour)
        if compte.role == "producteur" and parcelle_id not in compte.parcelles:
            raise _refus(403, "parcelle hors de votre périmètre")
        ligne = donnees.ligne(parcelle_id, jour.year)
        if ligne.empty:
            raise _refus(404, "parcelle inconnue pour cette campagne")
        if not compte.voit_parcelle(parcelle_id, str(ligne["cooperative"].iloc[0])):
            raise _refus(403, "parcelle hors de votre périmètre")
        culture = str(ligne["culture"].iloc[0])
        serie = donnees.ndvi_jusqua(parcelle_id, jour)
        moyenne, n_parcelles = donnees.ndvi_moyen(culture, jour.year, jour)
        return {"parcelle_id": parcelle_id, "culture": culture, "campagne": jour.year, "date_demandee": jour.isoformat(),
                "decade_max": DECADE_PREVISION,
                "points": [{"decade": int(r.decade), "date": r.date.date().isoformat(),
                            "ndvi": None if r.ndvi != r.ndvi else float(r.ndvi)} for r in serie.itertuples()],
                "moyenne_culture": moyenne, "n_parcelles_culture": n_parcelles,
                "note": "NDVI brut (sans interpolation ni lissage, qui utiliseraient des décades futures) ; "
                        "valeur absente : décade masquée par les nuages"}

    @app.get("/perimetre", tags=["authentification"], dependencies=[parametres_connus()],
             summary="Périmètre du compte connecté : coopératives, parcelles et campagnes servies (D-88)")
    def perimetre(compte: Annotated[Compte, Depends(compte_courant)]) -> dict[str, Any]:
        """Relu dans les comptes (D-59) ; sert aux listes de l'interface, jamais de donnée d'autrui."""
        if compte.role == "producteur":
            cooperatives: list[str] = []
        else:
            cooperatives = sorted(c for c in donnees.cooperatives() if compte.voit_cooperative(c))
        return {"identifiant": compte.identifiant, "role": compte.role, "cooperatives": cooperatives,
                "parcelles": sorted(compte.parcelles) if compte.role == "producteur" else [],
                "campagnes": donnees.annees}

    @app.get("/performance", tags=["performance"], dependencies=[parametres_connus()],
             summary="Métriques par modèle, protocole (S, D, R, ST) et culture ; jamais T (D-90)")
    def performance(compte: Annotated[Compte, Depends(compte_courant)]) -> dict[str, Any]:
        if performance_servie is None:
            raise _refus(503, "tableau de résultats des modèles introuvable")
        return performance_servie

    return app
