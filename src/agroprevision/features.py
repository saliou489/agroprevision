"""Variables issues des séries NDVI (EF-10, US10), conformes à la décision D-01.

Deux fonctions, deux usages qu'il ne faut jamais mélanger :

* variables_ndvi_d7 : PRÉVISION OPÉRATIONNELLE à la décade 7 (6 à 8 semaines avant récolte).
  La série est coupée à d7 AVANT l'interpolation et le lissage : un trou en d6 est comblé
  avec d5 et d7 seulement, jamais avec d8. Aucune information postérieure à d7 n'entre.
* variables_ndvi_retro : analyse RÉTROSPECTIVE sur les 12 décades. Elle utilise des
  informations futures (fin de saison) : chaque colonne porte le suffixe « _retro » et
  ne doit jamais être présentée comme une prévision.

Pourquoi ces variables : le maximum (de la courbe lissée) et l'aire sous la courbe résument la quantité de
végétation (H1), les pentes décrivent la vitesse de croissance, la couverture nuageuse
d1-d7 est une information OBSERVÉE à d7 (et un indice indirect de pluie).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from agroprevision.cleaning import NUAGE_MASQUANT_PCT, ajouter_series_reconstruites

DECADE_PREVISION = 7
CLES = ["parcelle_id", "annee"]
VARIABLES_NDVI_D7 = ["ndvi_max_d7", "decade_max_d7", "ndvi_aire_d7", "ndvi_pente_d1_d7",
                     "ndvi_pente_d5_d7", "ndvi_d7", "nb_decades_nuageuses_d1_7",
                     "couverture_nuageuse_moy_d1_7"]
VARIABLES_NDVI_RETRO = ["ndvi_max_retro", "decade_max_retro", "ndvi_aire_retro",
                        "ndvi_pente_croissance_retro", "ndvi_pente_d1_d7_retro",
                        "ndvi_pente_d5_d7_retro", "ndvi_d7_retro", "nb_decades_nuageuses_retro",
                        "couverture_nuageuse_moy_retro"]


def pente(decades: np.ndarray, valeurs: np.ndarray) -> float:
    """Pente (NDVI par décade) de la droite des moindres carrés ; NaN s'il y a moins de 2 points."""
    ok = ~np.isnan(valeurs)
    if ok.sum() < 2:
        return float("nan")
    return float(np.polyfit(decades[ok], valeurs[ok], 1)[0])


def maximum_lisse(decades: np.ndarray, lisse: np.ndarray) -> tuple[float, float]:
    """Maximum de la courbe LISSÉE et sa décade (la plus précoce en cas d'égalité).

    Décision de Saliou (consigne 03) : on prend la courbe lissée et non les seules valeurs
    observées. Sinon, un trou nuageux en d7 ramènerait le « pic » à d6 alors que la végétation
    continue de croître ; la courbe lissée (calculée sans le futur à d7) garde cette tendance.
    """
    if np.isnan(lisse).all():
        return float("nan"), float("nan")
    i = int(np.nanargmax(lisse))          # nanargmax renvoie la première décade en cas d'égalité
    return float(lisse[i]), float(decades[i])


def _resumer(g: pd.DataFrame, debut_pente_courte: int = 5, fin: int = DECADE_PREVISION) -> dict:
    """Indicateurs d'une série triée par décade (colonnes decade, ndvi, ndvi_lisse, nuages)."""
    d = g["decade"].to_numpy(float)
    lisse = g["ndvi_lisse"].to_numpy(float)
    nuages = g["couverture_nuageuse_pct"].to_numpy(float)
    jusqu_a_fin = d <= fin
    courte = (d >= debut_pente_courte) & jusqu_a_fin
    vmax, dmax = maximum_lisse(d[jusqu_a_fin], lisse[jusqu_a_fin])
    return {
        "max": vmax, "decade_max": dmax,
        "aire": float(np.trapezoid(lisse, d)),                     # trapèzes, unité = décade
        "pente_d1_d7": pente(d[jusqu_a_fin], lisse[jusqu_a_fin]),
        "pente_d5_d7": pente(d[courte], lisse[courte]),
        "d7": float(lisse[d == fin][0]) if (d == fin).any() else float("nan"),
        "nuageuses": int((nuages >= NUAGE_MASQUANT_PCT).sum()),
        "nuage_moy": float(nuages.mean()),
        # pente de croissance au sens d'EF-10 : de la décade 1 jusqu'au pic de la courbe lissée
        "croissance": pente(d[: int(np.argmax(lisse)) + 1], lisse[: int(np.argmax(lisse)) + 1]),
    }


def _par_serie(series: pd.DataFrame) -> pd.DataFrame:
    lignes = []
    for (parcelle, annee), g in series.groupby(CLES, sort=True):
        lignes.append({"parcelle_id": parcelle, "annee": annee, **_resumer(g.sort_values("decade"))})
    return pd.DataFrame(lignes)


def variables_ndvi_d7(ndvi: pd.DataFrame) -> pd.DataFrame:
    """Variables de PRÉVISION à d7 : une ligne par (parcelle_id, annee).

    `ndvi` est data/clean/ndvi_clean.csv (colonne `ndvi` avec ses trous, règles N01 et N01b
    appliquées). Les colonnes reconstruites du fichier (12 décades) sont IGNORÉES : on
    recalcule l'interpolation et le lissage sur la série tronquée à d7.
    """
    brut = ndvi[["parcelle_id", "annee", "decade", "ndvi", "couverture_nuageuse_pct"]]
    r = _par_serie(ajouter_series_reconstruites(brut, jusqu_a_decade=DECADE_PREVISION))
    return pd.DataFrame({
        "parcelle_id": r["parcelle_id"], "annee": r["annee"],
        "ndvi_max_d7": r["max"], "decade_max_d7": r["decade_max"], "ndvi_aire_d7": r["aire"],
        "ndvi_pente_d1_d7": r["pente_d1_d7"], "ndvi_pente_d5_d7": r["pente_d5_d7"],
        "ndvi_d7": r["d7"], "nb_decades_nuageuses_d1_7": r["nuageuses"],
        "couverture_nuageuse_moy_d1_7": r["nuage_moy"],
    })


def variables_ndvi_retro(ndvi: pd.DataFrame) -> pd.DataFrame:
    """Variables RÉTROSPECTIVES sur 12 décades (informations futures) : suffixe _retro partout.

    Même les indicateurs « d1-d7 » sont ici calculés sur la série lissée sur 12 décades : le
    lissage et l'interpolation utilisent les décades 8 à 12. C'est voulu : comparer ces
    colonnes à celles de variables_ndvi_d7 mesure l'effet de cette fuite.
    """
    brut = ndvi[["parcelle_id", "annee", "decade", "ndvi", "couverture_nuageuse_pct"]]
    series = ajouter_series_reconstruites(brut, jusqu_a_decade=None)
    lignes = []
    for (parcelle, annee), g in series.groupby(CLES, sort=True):
        g = g.sort_values("decade")
        r_saison = _resumer(g, fin=int(g["decade"].max()))   # max, aire, nuages : 12 décades
        r_d7 = _resumer(g)                                   # pentes et valeur d7 sur la série lissée sur 12
        lignes.append({
            "parcelle_id": parcelle, "annee": annee,
            "ndvi_max_retro": r_saison["max"], "decade_max_retro": r_saison["decade_max"],
            "ndvi_aire_retro": r_saison["aire"], "ndvi_pente_croissance_retro": r_saison["croissance"],
            "ndvi_pente_d1_d7_retro": r_d7["pente_d1_d7"], "ndvi_pente_d5_d7_retro": r_d7["pente_d5_d7"],
            "ndvi_d7_retro": r_d7["d7"], "nb_decades_nuageuses_retro": r_saison["nuageuses"],
            "couverture_nuageuse_moy_retro": r_saison["nuage_moy"],
        })
    return pd.DataFrame(lignes)


def correlations_avec_rendement(jeu: pd.DataFrame, variables: list[str]) -> pd.DataFrame:
    """Spearman de chaque variable avec le rendement, PAR culture, plus « toutes cultures centrées ».

    Par culture parce qu'un maïs rend environ 2 t/ha et un niébé 0,7 : mélanger les cultures
    mesurerait surtout l'écart entre cultures. La ligne « toutes cultures » retire d'abord la
    moyenne de chaque culture (variable ET rendement) pour ne garder que les écarts internes.
    Seules les lignes à rendement exploitable sont utilisées.
    """
    d = jeu[jeu["rendement_exploitable"]]
    lignes = []
    for culture, g in d.groupby("culture", sort=True):
        for v in variables:
            lignes.append({"culture": culture, "variable": v, "n": int(g[[v, "rendement_t_ha"]].dropna().shape[0]),
                           "spearman": g[v].corr(g["rendement_t_ha"], method="spearman")})
    centre = lambda s: s - s.groupby(d["culture"]).transform("mean")  # noqa: E731
    for v in variables:
        lignes.append({"culture": "toutes (centrées par culture)", "variable": v,
                       "n": int(d[[v, "rendement_t_ha"]].dropna().shape[0]),
                       "spearman": centre(d[v]).corr(centre(d["rendement_t_ha"]), method="spearman")})
    return pd.DataFrame(lignes).round({"spearman": 3})


CANAUX_SEQUENCE = ("ndvi", "masque", "nuage")
COLONNES_SEQUENCE = [f"seq_{canal}_d{k}" for canal in CANAUX_SEQUENCE for k in range(1, DECADE_PREVISION + 1)]


def sequences_ndvi_d7(ndvi: pd.DataFrame) -> pd.DataFrame:
    """Séquence d'entrée du GRU (US15) : décades 1 à 7, une ligne par (parcelle_id, annee).

    Même troncature que variables_ndvi_d7 : la série est coupée à d7 AVANT interpolation, donc
    aucune valeur ne dépend des décades 8 à 12. Trois canaux par décade : NDVI comblé
    (interpolation causale), indicateur de valeur manquante à l'origine, couverture nuageuse / 100.
    """
    brut = ndvi[["parcelle_id", "annee", "decade", "ndvi", "couverture_nuageuse_pct"]]
    s = ajouter_series_reconstruites(brut, jusqu_a_decade=DECADE_PREVISION)
    s = s.assign(masque=s["ndvi"].isna().astype(float), nuage=s["couverture_nuageuse_pct"] / 100.0)
    larges = []
    for canal, source in (("ndvi", "ndvi_interp"), ("masque", "masque"), ("nuage", "nuage")):
        t = s.pivot(index=CLES, columns="decade", values=source)
        t.columns = [f"seq_{canal}_d{int(k)}" for k in t.columns]
        larges.append(t)
    return pd.concat(larges, axis=1)[COLONNES_SEQUENCE].reset_index()
