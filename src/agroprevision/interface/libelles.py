"""Libellés français de l'interface (ENF-14) et mise en forme des réponses de l'API (D-88 : aucun calcul).

Seules opérations permises ici : renommer, arrondir à l'affichage, choisir et trier des lignes reçues de l'API.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

NOMS_MODELES = {
    "reference_culture": "Référence : moyenne par culture",
    "reference_departement_culture": "Référence : moyenne par département et culture",
    "ridge": "Régression Ridge",
    "lightgbm_quantile": "LightGBM (quantiles)",
    "gru": "GRU (réseau récurrent)",
}
NOMS_PROTOCOLES = {
    "S": "S : départements jamais vus",
    "D": "D : année sèche (test rétrospectif)",
    "R": "R : découpage aléatoire (optimiste)",
    "ST": "ST : départements et année jamais vus",
}
COL_PARCELLES = {
    "parcelle_id": "Parcelle",
    "culture": "Culture",
    "surface_ha": "Surface (ha)",
    "q50": "Rendement prévu (t/ha)",
    "intervalle": "Intervalle probable (t/ha)",
    "decades_observees": "Décades NDVI observées",
    "raison": "Remarque",
}
COL_PERFORMANCE = {
    "modele": "Modèle",
    "protocole": "Protocole",
    "culture": "Culture",
    "n_test": "Observations testées",
    "rmse": "Erreur quadratique moyenne, RMSE (t/ha)",
    "rmse_moy_plis": "RMSE moyen des plis (t/ha)",
    "mae": "Erreur absolue moyenne, MAE (t/ha)",
    "r2": "Part de variance expliquée (R²)",
    "couverture_80": "Couverture de l'intervalle à 80 %",
    "largeur_80": "Largeur moyenne de l'intervalle (t/ha)",
    "origine": "Origine de la valeur",
}
COL_NDVI = {"decade": "Décade", "parcelle": "NDVI de la parcelle", "moyenne": "NDVI moyen de la culture"}
# Consigne 33 : vert foncé pour la parcelle, gris pour la moyenne ; le trait et le marqueur portent aussi la différence
COULEURS_COURBES = {COL_NDVI["parcelle"]: "#2F5D3A", COL_NDVI["moyenne"]: "#6B7280"}
TRAITS_COURBES = {COL_NDVI["parcelle"]: "solid", COL_NDVI["moyenne"]: "dash"}
MARQUEURS_COURBES = {COL_NDVI["parcelle"]: "circle", COL_NDVI["moyenne"]: "square"}
MENTION_2025 = ("La campagne 2025 n'est pas proposée par l'interface ; elle a été évaluée une seule fois, hors interface "
                "(voir le rapport).")
CULTURE_TOUTES = "toutes"
LIBELLE_TOUTES = "Toutes les cultures"
REMARQUE_SANS_PREVISION = "Pas de prévision : "


def fr(x: float | None, decimales: int = 2) -> str:
    """Nombre à la française (virgule décimale) ; valeur absente : tiret long."""
    if x is None:
        return "—"
    return f"{x:.{decimales}f}".replace(".", ",")


def intervalle(q10: float | None, q90: float | None) -> str:
    if q10 is None or q90 is None:
        return "—"
    return f"de {fr(q10)} à {fr(q90)}"


def tableau_parcelles(corps: dict[str, Any], culture: str | None = None) -> pd.DataFrame:
    """Une ligne par parcelle reçue ; une parcelle sans prévision garde sa ligne et sa raison (D-88)."""
    lignes = [p for p in corps.get("parcelles", []) if culture in (None, "", p["culture"])]
    table = pd.DataFrame([{
        "parcelle_id": p["parcelle_id"], "culture": p["culture"], "surface_ha": p["surface_ha"],
        "q50": p["q50"], "intervalle": intervalle(p["q10"], p["q90"]), "decades_observees": p["decades_observees"],
        "raison": "" if p["raison"] is None else REMARQUE_SANS_PREVISION + p["raison"]} for p in lignes],
        columns=list(COL_PARCELLES))
    return table.rename(columns=COL_PARCELLES)


def cultures(corps: dict[str, Any]) -> list[str]:
    return sorted({p["culture"] for p in corps.get("parcelles", [])})


def tableau_performance(corps: dict[str, Any], protocoles: list[str] | None = None,
                        culture: str | None = None) -> pd.DataFrame:
    lignes = [ligne for ligne in corps.get("lignes", [])
              if (not protocoles or ligne["protocole"] in protocoles) and culture in (None, "", ligne["culture"])]
    table = pd.DataFrame([{
        "modele": NOMS_MODELES.get(ligne["modele"], ligne["modele"]),
        "protocole": NOMS_PROTOCOLES.get(ligne["protocole"], ligne["protocole"]),
        "culture": LIBELLE_TOUTES if ligne["culture"] == CULTURE_TOUTES else ligne["culture"],
        "n_test": ligne["n_test"], "rmse": ligne["rmse"], "rmse_moy_plis": ligne.get("rmse_moy_plis"),
        "mae": ligne["mae"], "r2": ligne["r2"],
        "couverture_80": ligne["couverture_80"], "largeur_80": ligne["largeur_80"],
        "origine": ligne["source"]["origine"]} for ligne in lignes], columns=list(COL_PERFORMANCE))
    return table.rename(columns=COL_PERFORMANCE)


def source_performance(corps: dict[str, Any]) -> str:
    s = corps.get("source", {})
    return (f"Source : {s.get('fichier', '?')} (modifié le {s.get('date_fichier_utc', '?')}, "
            f"empreinte SHA-256 {str(s.get('sha256', '?'))[:12]}…).")


def tableau_ndvi(corps: dict[str, Any]) -> pd.DataFrame:
    """Courbe de la parcelle et moyenne de sa culture, décade par décade, telles que l'API les renvoie."""
    moyenne = {m["decade"]: m["ndvi_moyen"] for m in corps.get("moyenne_culture", [])}
    decades = sorted({p["decade"] for p in corps.get("points", [])} | set(moyenne))
    parcelle = {p["decade"]: p["ndvi"] for p in corps.get("points", [])}
    table = pd.DataFrame({"decade": decades, "parcelle": [parcelle.get(d) for d in decades],
                          "moyenne": [moyenne.get(d) for d in decades]}, columns=list(COL_NDVI))
    return table.rename(columns=COL_NDVI)


DECIMALES_NDVI = 3                              # consigne 36 : même nombre de décimales dans les deux colonnes
VALEUR_ABSENTE = "absent"


def nombre_fr(x: Any, decimales: int = DECIMALES_NDVI) -> str:
    """Nombre au format français (virgule) ; valeur absente (None ou NaN) : « absent »."""
    if x is None or pd.isna(x):
        return VALEUR_ABSENTE
    return f"{float(x):.{decimales}f}".replace(".", ",")


def tableau_ndvi_affiche(table: pd.DataFrame) -> pd.DataFrame:
    """Copie du tableau pour l'affichage seulement : les chiffres de l'API et la courbe ne changent pas."""
    affiche = table.copy()
    for col in (COL_NDVI["parcelle"], COL_NDVI["moyenne"]):
        affiche[col] = [nombre_fr(x) for x in table[col]]
    return affiche


def legende_ndvi(corps: dict[str, Any]) -> str:
    n = corps.get("n_parcelles_culture", 0)
    return (f"Culture : {corps.get('culture', '?')}, campagne {corps.get('campagne', '?')}. Courbe moyenne calculée par "
            f"l'API sur {n} parcelle(s) de la même culture et de la même campagne, chacune arrêtée à la même date ; "
            "une décade n'a de moyenne que si au moins 5 parcelles y contribuent. Courbes arrêtées à la date choisie, "
            f"jamais au-delà de la décade {corps.get('decade_max', 7)}. Valeur absente : décade masquée par les nuages.")


def tous_les_libelles() -> list[str]:
    """Libellés de colonnes et noms affichés : base de la revue ENF-14 (docs/livrables/revue_libelles.md)."""
    return [*COL_PARCELLES.values(), *COL_PERFORMANCE.values(), *COL_NDVI.values(), *NOMS_MODELES.values(),
            *NOMS_PROTOCOLES.values(), LIBELLE_TOUTES]
