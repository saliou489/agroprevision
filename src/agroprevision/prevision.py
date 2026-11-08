"""Chaîne de prévision d'une parcelle à la décade 7 (US21, consigne 12, étape D).

Entrée : les attributs d'une parcelle et sa série NDVI (décades 1 à 7 ; les décades suivantes,
si elles sont fournies, sont IGNORÉES : la série est coupée à d7 AVANT interpolation et lissage,
exactement comme à l'entraînement). Validation stricte par schéma ; une série inexploitable
(décade manquante entre d1 et d7, ou moins de 2 NDVI observés) est refusée explicitement.

Sortie : q10, q50, q90 CALIBRÉS (CQR, Q du paquet), bornés à 0 et non croisés, version du modèle,
et les 3 facteurs qui pèsent le plus, par joueurs regroupés (D-54), avec un nom lisible et un sens.
L'explication porte sur la sortie BRUTE q50 du modèle, pas sur l'intervalle calibré.

Exemple lisible :  python -m agroprevision.prevision [dossier_du_paquet]
"""

from __future__ import annotations

import sys
import time
from datetime import date
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, model_validator

from agroprevision.explain import joueurs_gru, shap_lgbm, shapley_permutations, top_k
from agroprevision.features import DECADE_PREVISION, sequences_ndvi_d7, variables_ndvi_d7
from agroprevision.final import PaquetModele
from agroprevision.models.calibration import intervalle_calibre
from agroprevision.models.ridge import preparer_X

OuiNon = Literal["Oui", "Non"]
ARRONDI_JEU = 6               # jeu_d7.csv est écrit arrondi à 6 décimales (scripts/run_dataset.py)
MIN_NDVI_OBSERVES = 2          # minimum observé dans l'apprentissage 2022-2024 (1 série sur 1 123)
N_PERMUTATIONS = 100           # comme US18 (0,041 s par explication)
NOTE_EXPLICATION = ("Les facteurs expliquent la prévision médiane brute du modèle (q50 avant bornage), "
                    "pas la largeur de l'intervalle calibré.")

# D-54 : regroupements pour la présentation (le modèle ne change pas) ; contribution = somme
REGROUPEMENTS = {"culture et variété": ["culture", "variete"],
                 "NDVI de fin de période": ["ndvi_d7", "ndvi_seq_d7"]}
NOMS_LISIBLES = {
    "culture et variété": "Culture et variété",
    "NDVI de fin de période": "Verdure à la décade 7 (NDVI de fin de période)",
    "ndvi_aire_d7": "Vigueur cumulée de la végétation (décades 1 à 7)",
    "ndvi_pente_d1_d7": "Vitesse de croissance de la végétation (décades 1 à 7)",
    "ndvi_pente_d5_d7": "Croissance récente de la végétation (décades 5 à 7)",
    "nb_decades_nuageuses_d1_7": "Nombre de décades nuageuses",
    "couverture_nuageuse_moy_d1_7": "Couverture nuageuse moyenne",
    "variete_manquant": "Variété non renseignée",
    "latitude": "Latitude", "longitude": "Longitude", "surface_ha": "Surface de la parcelle",
    "type_sol": "Type de sol", "pH_sol": "pH du sol", "matiere_organique_pct": "Matière organique du sol",
    "jour_semis": "Date de semis", "engrais_kg_ha": "Dose d'engrais", "engrais_kg_ha_manquant": "Engrais non renseigné",
    "semence_certifiee": "Semence certifiée", "irrigation": "Irrigation", "appui_technique": "Appui technique",
} | {f"ndvi_seq_d{k}": f"Verdure à la décade {k}" for k in range(1, DECADE_PREVISION)}


class SerieInexploitable(ValueError):
    """La série NDVI d1-d7 ne permet pas de prévoir (refus explicite, pas d'imputation silencieuse)."""


class DecadeNdvi(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decade: int = Field(ge=1, le=12)
    ndvi: float | None = Field(default=None, ge=-1, le=1)
    couverture_nuageuse_pct: float = Field(ge=0, le=100)


class EntreeParcelle(BaseModel):
    """Données d'une parcelle connues à la décade 7. `parcelle_id` est un identifiant pseudonyme ;
    `cooperative` ne sert qu'à l'agrégat et n'est jamais une variable du modèle."""

    model_config = ConfigDict(extra="forbid")
    parcelle_id: str = Field(min_length=1, max_length=32)
    cooperative: str | None = Field(default=None, max_length=32)
    annee: int = Field(ge=2022, le=2100)
    culture: Literal["Arachide", "Mil", "Maïs", "Sorgho", "Niébé"]
    variete: str | None = Field(default=None, max_length=40)
    latitude: float = Field(ge=12, le=16.5)
    longitude: float = Field(ge=-17.5, le=-14)
    surface_ha: float = Field(ge=0.1, le=20)
    type_sol: Literal["Dior (sableux)", "Deck-Dior", "Deck (argilo-sableux)", "Ferrugineux tropical"]
    pH_sol: float | None = Field(default=None, ge=3, le=9)
    matiere_organique_pct: float | None = Field(default=None, ge=0, le=5)
    date_semis: date
    engrais_kg_ha: float | None = Field(default=None, ge=0)
    semence_certifiee: OuiNon
    irrigation: OuiNon
    appui_technique: OuiNon
    ndvi: list[DecadeNdvi] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def _coherence(self) -> EntreeParcelle:
        decades = [d.decade for d in self.ndvi]
        if len(set(decades)) != len(decades):
            raise ValueError("décade NDVI en double")
        if self.date_semis.year != self.annee:
            raise ValueError("la date de semis n'est pas dans l'année de la campagne")
        return self


def verifier_serie(entree: EntreeParcelle) -> None:
    """Refus explicite : il faut les 7 décades d1-d7 et au moins 2 NDVI observés parmi elles."""
    d7 = {d.decade: d for d in entree.ndvi if d.decade <= DECADE_PREVISION}
    manquantes = sorted(set(range(1, DECADE_PREVISION + 1)) - set(d7))
    if manquantes:
        raise SerieInexploitable(f"{entree.parcelle_id} : décades absentes {manquantes} (d1 à d7 requises)")
    observes = sum(d.ndvi is not None for d in d7.values())
    if observes < MIN_NDVI_OBSERVES:
        raise SerieInexploitable(f"{entree.parcelle_id} : {observes} NDVI observé(s) entre d1 et d7 "
                                 f"(au moins {MIN_NDVI_OBSERVES} requis)")


def construire_entree(entree: EntreeParcelle) -> pd.DataFrame:
    """Une ligne de variables, calculées comme dans jeu_d7 (dataset.py) et la séquence du GRU."""
    verifier_serie(entree)
    serie = pd.DataFrame([{"parcelle_id": entree.parcelle_id, "annee": entree.annee, "decade": d.decade,
                           "ndvi": np.nan if d.ndvi is None else d.ndvi,
                           "couverture_nuageuse_pct": d.couverture_nuageuse_pct}
                          for d in entree.ndvi if d.decade <= DECADE_PREVISION])     # troncature AVANT tout calcul
    # résumés NDVI arrondis comme dans jeu_d7.csv (vus ainsi à l'entraînement) ; la séquence ne l'est pas
    ndvi = variables_ndvi_d7(serie).round(ARRONDI_JEU).merge(sequences_ndvi_d7(serie), on=["parcelle_id", "annee"])
    statiques = {
        "culture": entree.culture, "variete": entree.variete if entree.variete is not None else np.nan,
        "variete_manquant": entree.variete is None, "latitude": entree.latitude, "longitude": entree.longitude,
        "surface_ha": entree.surface_ha, "type_sol": entree.type_sol,
        "pH_sol": np.nan if entree.pH_sol is None else entree.pH_sol,
        "matiere_organique_pct": np.nan if entree.matiere_organique_pct is None else entree.matiere_organique_pct,
        "jour_semis": entree.date_semis.timetuple().tm_yday,
        "engrais_kg_ha": np.nan if entree.engrais_kg_ha is None else entree.engrais_kg_ha,
        "engrais_kg_ha_manquant": entree.engrais_kg_ha is None, "semence_certifiee": entree.semence_certifiee,
        "irrigation": entree.irrigation, "appui_technique": entree.appui_technique,
    }
    return ndvi.assign(**statiques).drop(columns=["parcelle_id", "annee"])


def entrees_depuis_fichiers(parcelles: pd.DataFrame, ndvi: pd.DataFrame) -> tuple[list[EntreeParcelle], dict]:
    """Entrées de la chaîne à partir des fichiers nettoyés (parcelles_clean, ndvi_clean), toutes décades.

    Renvoie (entrées valides, refus {id_obs: raison}) : une ligne hors schéma ou une série inexploitable
    est refusée et comptée, jamais corrigée en silence.
    """
    def val(x):
        return None if pd.isna(x) else x
    series = {cle: g for cle, g in ndvi.groupby(["parcelle_id", "annee"])}
    entrees, refus = [], {}
    for p in parcelles.itertuples():
        s = series.get((p.parcelle_id, p.annee), ndvi.iloc[:0])
        try:
            e = EntreeParcelle(
                parcelle_id=p.parcelle_id, cooperative=p.cooperative, annee=int(p.annee), culture=p.culture,
                variete=val(p.variete), latitude=p.latitude, longitude=p.longitude, surface_ha=p.surface_ha,
                type_sol=p.type_sol, pH_sol=val(p.pH_sol), matiere_organique_pct=val(p.matiere_organique_pct),
                date_semis=pd.Timestamp(p.date_semis).date(), engrais_kg_ha=val(p.engrais_kg_ha),
                semence_certifiee=p.semence_certifiee, irrigation=p.irrigation, appui_technique=p.appui_technique,
                ndvi=[DecadeNdvi(decade=int(r.decade), ndvi=val(r.ndvi), couverture_nuageuse_pct=r.couverture_nuageuse_pct)
                      for r in s.itertuples()])
            verifier_serie(e)
            entrees.append(e)
        except (ValueError, SerieInexploitable) as erreur:      # ValidationError hérite de ValueError
            refus[p.id_obs] = str(erreur).splitlines()[0]
    return entrees, refus


def regrouper(contributions: pd.DataFrame, regroupements: dict[str, list[str]] = REGROUPEMENTS) -> pd.DataFrame:
    """Somme des contributions des joueurs regroupés (l'additivité est conservée)."""
    c = contributions.copy()
    for nom, membres in regroupements.items():
        presents = [m for m in membres if m in c.columns]
        if presents:
            c[nom] = c[presents].sum(axis=1)
            c = c.drop(columns=presents)
    return c


def contributions(paquet: PaquetModele, X: pd.DataFrame, graine: int = 42) -> tuple[pd.DataFrame, np.ndarray]:
    """Contributions (par joueur, avant regroupement) et base, pour la sortie brute q50."""
    if paquet.nom_modele == "gru":
        return shapley_permutations(lambda D: paquet.sortie_brute(D)[:, 1], X, paquet.fond[paquet.variables],
                                    joueurs_gru(paquet.variables), N_PERMUTATIONS, graine,
                                    predire_hybrides=lambda x, f, s, d: paquet.modele.sortie_brute_hybrides(x, f, s, d)[:, 1])
    c, base = shap_lgbm(paquet.modele.modeles_[1], X)
    return c, np.full(len(X), base)


def quantiles_calibres(paquet: PaquetModele, X: pd.DataFrame) -> pd.DataFrame:
    """q10, q50, q90 calibrés, ≥ 0 et non croisés ; q50 est la médiane du modèle (inchangée par la CQR)."""
    brut = paquet.predict(X)
    bas, haut = intervalle_calibre(brut[:, 0], brut[:, -1], paquet.Q)
    q50 = brut[:, 1]
    # l'intervalle contient toujours la médiane (garde-fou si Q < 0 rétrécissait trop l'intervalle)
    return pd.DataFrame({"q10": np.minimum(bas, q50), "q50": q50, "q90": np.maximum(haut, q50),
                         "q10_brut": brut[:, 0], "q90_brut": brut[:, -1]}, index=X.index)


def prevoir(paquet: PaquetModele, entrees: list[EntreeParcelle], expliquer: bool = True, k: int = 3) -> list[dict]:
    """Prévision calibrée (et explication) d'une ou plusieurs parcelles."""
    X = preparer_X(pd.concat([construire_entree(e) for e in entrees], ignore_index=True), paquet.variables)
    q = quantiles_calibres(paquet, X)
    if expliquer:
        c, base = contributions(paquet, X)
        c = regrouper(c)
    sorties = []
    for i, e in enumerate(entrees):
        s = {"parcelle_id": e.parcelle_id, "annee": e.annee, "culture": e.culture, "cooperative": e.cooperative,
             "surface_ha": e.surface_ha, "unite": "t/ha"} | {col: float(q.iloc[i][col]) for col in q.columns} | {
             "version_modele": paquet.metadonnees.get("version", "non sauvegardé"), "Q": paquet.Q}
        if expliquer:
            top = top_k(c.iloc[i], k)
            s["explication"] = {
                "note": NOTE_EXPLICATION, "base": float(base[i]),
                "q50_brut": float(base[i] + c.iloc[i].sum()),
                "facteurs": [{"facteur": r.variable, "nom": NOMS_LISIBLES.get(r.variable, r.variable),
                              "contribution_t_ha": float(r.contribution), "sens": r.sens}
                             for r in top.itertuples()]}
        sorties.append(s)
    return sorties


def agreger_cooperatives(previsions: list[dict]) -> pd.DataFrame:
    """Production prévue par coopérative et campagne, en tonnes, avec deux estimateurs.

    * somme des médianes : Σ q50 × surface ;
    * estimateur de type moyenne : Σ (q10 + q50 + q90) / 3 × surface, sur les quantiles BRUTS (comme US16).
    La somme de médianes n'est pas la médiane de la somme (docs/resultats/US16_comparaison.md, MET-06).
    """
    d = pd.DataFrame(previsions)
    d["somme_medianes_t"] = d["q50"] * d["surface_ha"]
    d["estimateur_moyenne_t"] = (d["q10_brut"] + d["q50"] + d["q90_brut"]) / 3 * d["surface_ha"]
    g = d.groupby(["cooperative", "annee"], as_index=False).agg(
        n_parcelles=("parcelle_id", "size"), surface_ha=("surface_ha", "sum"),
        somme_medianes_t=("somme_medianes_t", "sum"), estimateur_moyenne_t=("estimateur_moyenne_t", "sum"))
    g["note"] = "la somme des médianes n'est pas la médiane de la somme"
    return g


def mesurer(fonction, n: int = 100) -> dict:
    """Médiane et 90e centile du temps d'appel, en secondes, sur n appels."""
    temps = []
    for _ in range(n):
        debut = time.perf_counter()
        fonction()
        temps.append(time.perf_counter() - debut)
    return {"n_appels": n, "mediane_s": float(np.median(temps)), "p90_s": float(np.percentile(temps, 90))}


EXEMPLE = EntreeParcelle(
    parcelle_id="PAR-EXEMPLE", cooperative="COOP-EXEMPLE", annee=2024, culture="Mil", variete=None,
    latitude=14.1, longitude=-16.1, surface_ha=1.5, type_sol="Dior (sableux)", pH_sol=6.0,
    matiere_organique_pct=0.9, date_semis=date(2024, 7, 5), engrais_kg_ha=50.0, semence_certifiee="Oui",
    irrigation="Non", appui_technique="Oui",
    ndvi=[DecadeNdvi(decade=k, ndvi=v, couverture_nuageuse_pct=n) for k, v, n in
          [(1, 0.12, 10), (2, 0.15, 5), (3, None, 80), (4, 0.24, 20), (5, 0.30, 0), (6, 0.35, 15), (7, 0.41, 5)]])


def main(argv: list[str] | None = None) -> None:  # pragma: no cover - démonstration en ligne de commande
    from agroprevision.final import charger, dernier_paquet
    argv = sys.argv[1:] if argv is None else argv
    dossier = Path(argv[0]) if argv else dernier_paquet("gru-tout-2022-2024-*")
    paquet = charger(dossier)
    s = prevoir(paquet, [EXEMPLE])[0]
    print(f"Parcelle {s['parcelle_id']} ({s['culture']}, {s['annee']}) — modèle {s['version_modele']}")
    print(f"  rendement prévu : {s['q50']:.2f} t/ha ; intervalle à 80 % (calibré) : "
          f"[{s['q10']:.2f} ; {s['q90']:.2f}] t/ha")
    for f in s["explication"]["facteurs"]:
        print(f"  - {f['nom']} : {f['sens']} ({f['contribution_t_ha']:+.3f} t/ha)")
    print(f"  ({s['explication']['note']})")


if __name__ == "__main__":  # pragma: no cover
    main()
