"""Nettoyage des deux fichiers bruts AgroSahel (exigences EF-01 à EF-05).

Principe général :
  * on ne corrige que ce qui est CERTAIN (unité, format, doublon, valeur
    reprise d'une autre campagne de la même parcelle) ;
  * tout le reste devient manquant (NaN) et sera imputé PLUS TARD, dans le
    pipeline de modélisation, avec des statistiques calculées sur
    l'apprentissage seulement (sinon : fuite d'information) ;
  * chaque règle écrit une ligne dans le journal (EF-05) : règle, colonne,
    nombre de lignes touchées, exemple avant / après.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

ANNEES_VALIDES = (2022, 2023, 2024, 2025)

MAP_CULTURE = {
    "arachide": "Arachide", "arachides": "Arachide",
    "mil": "Mil", "mil souna": "Mil",
    "mais": "Maïs",
    "sorgho": "Sorgho", "sorgo": "Sorgho",
    "niebe": "Niébé", "cowpea": "Niébé",
}
MAP_REGION = {
    "kaolack": "Kaolack", "kaolak": "Kaolack",
    "fatick": "Fatick", "fatik": "Fatick",
    "kaffrine": "Kaffrine", "kafrine": "Kaffrine",
    "diourbel": "Diourbel",
}
MAP_OUI_NON = {"oui": "Oui", "o": "Oui", "1": "Oui",
               "non": "Non", "n": "Non", "0": "Non"}

# Découpage administratif du Sénégal : région de chaque département (fait vérifiable).
# Le département ne contient aucune faute dans les données ; la région saisie, si (D-20).
DEPARTEMENT_REGION = {
    "bambey": "Diourbel", "diourbel": "Diourbel", "mbacke": "Diourbel",
    "fatick": "Fatick", "foundiougne": "Fatick", "gossas": "Fatick",
    "birkelane": "Kaffrine", "kaffrine": "Kaffrine", "koungheul": "Kaffrine",
    "guinguineo": "Kaolack", "kaolack": "Kaolack", "nioro du rip": "Kaolack",
}
NUAGE_MASQUANT_PCT = 55   # dans le fichier fourni, NDVI vide <=> couverture nuageuse >= 55 %

# Culture à laquelle appartient chaque variété (sert à détecter les incohérences).
VARIETE_CULTURE = {
    "Fleur 11": "Arachide", "55-437": "Arachide", "73-33": "Arachide",
    "Souna 3": "Mil", "Thialack 2": "Mil", "ISMI 9507": "Mil",
    "Early Thai": "Maïs", "Obatanpa": "Maïs", "Swan 1": "Maïs",
    "CE 145-66": "Sorgho", "Faourou": "Sorgho",
    "Mélakh": "Niébé", "Yacine": "Niébé",
}

# Attributs qui ne changent jamais d'une campagne à l'autre pour une parcelle (EF-03).
CONSTANTES_PARCELLE = ["type_sol", "pH_sol", "matiere_organique_pct"]

# Seuils de détection (documentés dans le rapport de qualité).
PH_MIN, PH_MAX = 3.0, 9.0
PLUIE_MIN, PLUIE_MAX = 0.0, 2000.0          # mm, bornes de validité (exclues)
PLUIE_EN_CM_MAX = 100.0                      # en dessous : saisi en cm
REND_MAX_T_HA = 10.0                         # au-dessus : saisi en kg/ha
SURFACE_MAX_HA = 20.0                        # au-dessus : saisi en m²
TEMP_MAX_C = 45.0                            # au-dessus : saisi en °F


# --------------------------------------------------------------------------
# Journal de qualité (EF-05)
# --------------------------------------------------------------------------
@dataclass
class Journal:
    """Liste des règles appliquées, avec leur effet."""

    lignes: list[dict] = field(default_factory=list)

    def noter(self, regle: str, colonne: str, description: str,
              masque: pd.Series, avant: pd.Series, apres: pd.Series) -> None:
        n = int(masque.sum())
        self.lignes.append({
            "regle": regle,
            "colonne": colonne,
            "description": description,
            "lignes_touchees": n,
            "exemple_avant": str(avant[masque].iloc[0]) if n else "",
            "exemple_apres": str(apres[masque].iloc[0]) if n else "",
        })

    def vers_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(self.lignes)


def _corriger(df: pd.DataFrame, journal: Journal, regle: str, colonne: str,
              description: str, masque: pd.Series, nouvelles) -> None:
    """Remplace df[colonne] là où masque est vrai, et note la règle."""
    avant = df[colonne].copy()
    if isinstance(nouvelles, pd.Series):
        df.loc[masque, colonne] = nouvelles[masque]
    else:
        df.loc[masque, colonne] = nouvelles
    journal.noter(regle, colonne, description, masque, avant, df[colonne])


def _cle(valeur) -> str | float:
    """Normalise un libellé : sans accent, sans espace de bord, en minuscules."""
    if pd.isna(valeur):
        return np.nan
    texte = unicodedata.normalize("NFKD", str(valeur))
    return texte.encode("ascii", "ignore").decode().strip().lower()


def _normaliser_libelle(df: pd.DataFrame, journal: Journal, regle: str,
                        colonne: str, table: dict, description: str) -> None:
    cles = df[colonne].map(_cle)
    nouvelles = cles.map(table)
    inconnus = cles.notna() & nouvelles.isna()
    if inconnus.any():  # on préfère échouer plutôt que perdre une valeur en silence
        raise ValueError(f"{colonne} : libellés inconnus {sorted(df.loc[inconnus, colonne].unique())}")
    masque = nouvelles.notna() & (nouvelles != df[colonne])
    _corriger(df, journal, regle, colonne, description, masque, nouvelles)


def _parser_date(texte: pd.Series) -> pd.Series:
    """Accepte AAAA-MM-JJ et JJ/MM/AAAA, renvoie des dates."""
    t = texte.astype("string").str.strip()
    est_iso = t.str.match(r"^\d{4}-\d{2}-\d{2}$").fillna(False)
    est_fr = t.str.match(r"^\d{2}/\d{2}/\d{4}$").fillna(False)
    iso = pd.to_datetime(t.where(est_iso), format="%Y-%m-%d", errors="coerce")
    fr = pd.to_datetime(t.where(est_fr), format="%d/%m/%Y", errors="coerce")
    resultat = iso.fillna(fr)
    inconnus = t.notna() & resultat.isna()
    if inconnus.any():
        raise ValueError(f"date_semis : formats inconnus {t[inconnus].unique()[:5]}")
    return resultat


# --------------------------------------------------------------------------
# Fichier parcelles × campagnes
# --------------------------------------------------------------------------
def nettoyer_parcelles(brut: pd.DataFrame,
                       ndvi_brut: pd.DataFrame | None = None) -> tuple[pd.DataFrame, Journal]:
    """Applique toutes les règles de nettoyage au fichier des parcelles.

    ndvi_brut (facultatif) sert uniquement à reconstruire les dates de semis
    manquantes (R05b) : la décade 1 commence le lendemain du semis.
    """
    journal = Journal()
    df = brut.copy()

    # R01 — doublons exacts (30 lignes dans le fichier fourni)
    doublons = df.duplicated(keep="first")
    journal.noter("R01", "(ligne)", "Suppression des lignes dupliquées à l'identique",
                  doublons, df["id_obs"], df["id_obs"])
    df = df.loc[~doublons].reset_index(drop=True)

    # R02-R04 — libellés (culture, région, Oui/Non)
    _normaliser_libelle(df, journal, "R02", "culture", MAP_CULTURE,
                        "Libellés de culture ramenés à 5 valeurs")
    _normaliser_libelle(df, journal, "R03", "region", MAP_REGION,
                        "Libellés de région ramenés à 4 valeurs")
    # R03b — D-20 : la région se déduit du département (la saisie peut se tromper de région)
    region_attendue = df["departement"].map(_cle).map(DEPARTEMENT_REGION)
    inconnus = df["departement"].notna() & region_attendue.isna()
    if inconnus.any():
        raise ValueError(f"departement : inconnus {sorted(df.loc[inconnus, 'departement'].unique())}")
    m = region_attendue.notna() & (region_attendue != df["region"])  # département manquant : région conservée
    _corriger(df, journal, "R03b", "region",
              "Région incohérente avec le département -> région du département", m, region_attendue)
    for col in ("semence_certifiee", "irrigation", "appui_technique"):
        _normaliser_libelle(df, journal, "R04", col, MAP_OUI_NON,
                            "Variantes Oui/Non ramenées à Oui ou Non")

    # R05 — date de semis : JJ/MM/AAAA -> date
    avant = df["date_semis"].copy()
    est_fr = avant.astype("string").str.match(r"^\d{2}/\d{2}/\d{4}$").fillna(False)
    df["date_semis"] = _parser_date(avant)
    journal.noter("R05", "date_semis", "Dates JJ/MM/AAAA converties en vraies dates",
                  est_fr, avant, df["date_semis"].dt.strftime("%Y-%m-%d"))

    # R06 — année hors 2022-2025 : on reprend l'année de la date de semis
    masque = ~df["annee"].isin(ANNEES_VALIDES) & df["date_semis"].notna()
    _corriger(df, journal, "R06", "annee",
              "Année aberrante remplacée par l'année de date_semis",
              masque, df["date_semis"].dt.year)
    df["annee"] = df["annee"].astype(int)

    # R05b — D-24 : date de semis manquante = date de la décade 1 du NDVI - 1 jour.
    # La relation est d'abord vérifiée sur toutes les dates connues : si elle est
    # contredite une seule fois, on refuse de reconstruire (pas d'imputation statistique).
    df["date_semis_reconstruite"] = False
    if ndvi_brut is not None:
        # Une année encore aberrante (R06 n'a pas pu la corriger faute de date de semis) ferait
        # échouer la jointure sans bruit : on s'arrête avec un message clair.
        aberrantes = ~df["annee"].isin(ANNEES_VALIDES)
        if aberrantes.any():
            raise ValueError("R05b : année aberrante sans date de semis : reconstruction impossible "
                             f"({sorted(df.loc[aberrantes, 'id_obs'])})")
        d1 = ndvi_brut.loc[ndvi_brut["decade"] == 1, ["parcelle_id", "annee", "date"]]
        d1 = d1.assign(semis_ndvi=pd.to_datetime(d1["date"]) - pd.Timedelta(days=1))
        semis_ndvi = df[["parcelle_id", "annee"]].merge(
            d1[["parcelle_id", "annee", "semis_ndvi"]], on=["parcelle_id", "annee"], how="left")["semis_ndvi"]
        semis_ndvi.index = df.index
        connues = df["date_semis"].notna() & semis_ndvi.notna()
        if (df.loc[connues, "date_semis"] != semis_ndvi[connues]).any():
            raise ValueError("R05b : la règle « décade 1 = semis + 1 jour » est contredite ; reconstruction refusée")
        m = df["date_semis"].isna() & semis_ndvi.notna()
        avant = df["date_semis"].dt.strftime("%Y-%m-%d")
        df.loc[m, "date_semis"] = semis_ndvi[m]
        df.loc[m, "date_semis_reconstruite"] = True
        journal.noter("R05b", "date_semis",
                      "Date de semis manquante = date NDVI décade 1 - 1 jour (relation vérifiée sur les dates connues)",
                      m, avant, df["date_semis"].dt.strftime("%Y-%m-%d"))

    # R07 — erreurs d'unité (ordre important : conversion AVANT contrôle de domaine)
    m = df["rendement_t_ha"] > REND_MAX_T_HA
    _corriger(df, journal, "R07a", "rendement_t_ha", "kg/ha -> t/ha (÷1000)",
              m, df["rendement_t_ha"] / 1000)
    m = df["surface_ha"] > SURFACE_MAX_HA
    _corriger(df, journal, "R07b", "surface_ha", "m² -> ha (÷10000)",
              m, df["surface_ha"] / 10000)
    m = df["temp_max_moy_c"] > TEMP_MAX_C
    _corriger(df, journal, "R07c", "temp_max_moy_c", "°F -> °C ((F-32)/1,8)",
              m, ((df["temp_max_moy_c"] - 32) / 1.8).round(1))
    m = (df["pluie_cumul_mm"] > 0) & (df["pluie_cumul_mm"] < PLUIE_EN_CM_MAX)
    _corriger(df, journal, "R07d", "pluie_cumul_mm", "cm -> mm (×10)",
              m, df["pluie_cumul_mm"] * 10)

    # R08 — valeurs hors domaine -> manquant (on ne devine pas)
    m = df["rendement_t_ha"] < 0
    _corriger(df, journal, "R08a", "rendement_t_ha", "Rendement négatif -> manquant", m, np.nan)
    m = (df["pluie_cumul_mm"] <= PLUIE_MIN) | (df["pluie_cumul_mm"] > PLUIE_MAX)
    _corriger(df, journal, "R08b", "pluie_cumul_mm", "Pluie nulle, négative ou > 2000 mm -> manquant", m, np.nan)
    m = (df["pH_sol"] < PH_MIN) | (df["pH_sol"] > PH_MAX)
    _corriger(df, journal, "R08c", "pH_sol", "pH hors [3 ; 9] -> manquant", m, np.nan)

    # R09 — latitude / longitude inversées (le Sénégal a lat > 0 et lon < 0)
    m = (df["latitude"] < 0) & (df["longitude"] > 0)
    avant_lat = df["latitude"].copy()
    lat, lon = df.loc[m, "latitude"].copy(), df.loc[m, "longitude"].copy()  # copies : sinon l'échange s'écrase lui-même
    df.loc[m, "latitude"], df.loc[m, "longitude"] = lon, lat
    journal.noter("R09", "latitude/longitude", "Coordonnées inversées échangées",
                  m, avant_lat, df["latitude"])

    # R10 — variété incompatible avec la culture -> variété manquante
    culture_attendue = df["variete"].map(VARIETE_CULTURE)
    m = culture_attendue.notna() & (culture_attendue != df["culture"])
    _corriger(df, journal, "R10", "variete",
              "Variété d'une autre culture -> manquant (la culture est conservée)", m, np.nan)

    # R11 — EF-03 : attributs constants repris d'une autre campagne de la même parcelle
    # Une parcelle dont les campagnes donnent deux valeurs différentes est en conflit :
    # on ne sait pas laquelle est juste, donc on ne s'en sert pas pour combler (signalé).
    for col in CONSTANTES_PARCELLE:
        en_conflit = df.groupby("parcelle_id")[col].transform("nunique") > 1
        journal.noter("R11c", col, "Conflit : valeurs différentes selon les campagnes (non utilisées pour combler)",
                      en_conflit, df[col], df[col])
        autre_campagne = df.groupby("parcelle_id")[col].transform("first").where(~en_conflit)
        m = df[col].isna() & autre_campagne.notna()
        _corriger(df, journal, "R11", col,
                  "Manquant récupéré depuis une autre campagne de la parcelle", m, autre_campagne)

    # R12 — la cible : lignes utilisables pour l'apprentissage et l'évaluation (jamais imputée)
    df["rendement_exploitable"] = df["rendement_t_ha"].notna()
    journal.noter("R12", "rendement_exploitable",
                  "Indicateur : False si le rendement est manquant (exclue de l'entraînement)",
                  ~df["rendement_exploitable"], df["rendement_t_ha"], df["rendement_exploitable"])
    # R12b — D-22 : rendement nul conservé mais signalé (échec réel possible, à confirmer par le PO)
    df["rendement_suspect"] = df["rendement_t_ha"] == 0
    journal.noter("R12b", "rendement_suspect", "Indicateur : rendement égal à 0 (conservé, à confirmer)",
                  df["rendement_suspect"], df["rendement_t_ha"], df["rendement_suspect"])

    # R13 — D-24 : manquants restants laissés tels quels (imputés plus tard, sur l'apprentissage
    # seulement, dans le pipeline de modèle) mais rendus visibles par un indicateur.
    for col in ("engrais_kg_ha", "variete"):
        df[f"{col}_manquant"] = df[col].isna()
        journal.noter("R13", col, "Indicateur de manquant (imputation dans le pipeline de modèle, sans fuite)",
                      df[f"{col}_manquant"], df[col], df[f"{col}_manquant"])
    return df, journal


# --------------------------------------------------------------------------
# Fichier NDVI
# --------------------------------------------------------------------------
def reconstruire_serie(valeurs, fenetre: int = 5, ordre: int = 2):
    """Comble les trous d'une série (interpolation linéaire) puis la lisse
    (Savitzky-Golay). Renvoie (série_interpolée, série_lissée)."""
    v = np.asarray(valeurs, dtype=float)
    if np.isnan(v).all():
        return v.copy(), v.copy()
    interp = pd.Series(v).interpolate(method="linear", limit_direction="both").to_numpy()
    n = len(interp)
    f = min(fenetre, n if n % 2 == 1 else n - 1)  # fenêtre impaire et <= longueur
    if f <= ordre:
        return interp, interp.copy()
    lisse = savgol_filter(interp, window_length=f, polyorder=ordre, mode="interp")
    return interp, np.clip(lisse, -1, 1)


def ajouter_series_reconstruites(ndvi: pd.DataFrame, jusqu_a_decade: int | None = None) -> pd.DataFrame:
    """Ajoute ndvi_interp et ndvi_lisse pour chaque (parcelle, année).

    jusqu_a_decade=7 simule la prévision à date partielle : les décades 8 à 12
    sont retirées AVANT l'interpolation et le lissage. Sans cela, combler un
    trou à la décade 6 avec la décade 8 ferait fuiter du futur dans le modèle.
    """
    df = ndvi.sort_values(["parcelle_id", "annee", "decade"]).reset_index(drop=True)
    if jusqu_a_decade is not None:
        df = df[df["decade"] <= jusqu_a_decade].reset_index(drop=True)
    valeurs = df["ndvi"].to_numpy()
    interp = np.full(len(df), np.nan)
    lisse = np.full(len(df), np.nan)
    for positions in df.groupby(["parcelle_id", "annee"]).indices.values():
        interp[positions], lisse[positions] = reconstruire_serie(valeurs[positions])
    df["ndvi_interp"] = interp
    df["ndvi_lisse"] = lisse
    return df


def nettoyer_ndvi(brut: pd.DataFrame) -> tuple[pd.DataFrame, Journal]:
    """Règles N01-N03 sur la série NDVI (série complète, 12 décades)."""
    journal = Journal()
    df = brut.copy()

    # N01 — NDVI / EVI impossibles (hors [-1 ; 1], dont le code -9999) -> manquant
    for col in ("ndvi", "evi"):
        m = (df[col] < -1) | (df[col] > 1)
        _corriger(df, journal, "N01", col, f"{col} hors [-1 ; 1] (dont -9999) -> manquant", m, np.nan)

    # N01b — D-21 : NDVI négatif alors que l'EVI est positif et le ciel dégagé :
    # dans [-1 ; 1] mais implausible pour une parcelle cultivée -> manquant
    m = (df["ndvi"] < 0) & (df["evi"] > 0) & (df["couverture_nuageuse_pct"] < NUAGE_MASQUANT_PCT)
    _corriger(df, journal, "N01b", "ndvi", "NDVI < 0 avec EVI > 0 et ciel dégagé (implausible) -> manquant", m, np.nan)

    # N02 — trace des valeurs masquées par les nuages (avant tout comblement)
    df["ndvi_masque"] = df["ndvi"].isna()
    journal.noter("N02", "ndvi_masque", "Indicateur : valeur absente ou invalide avant comblement",
                  df["ndvi_masque"], df["ndvi"], df["ndvi_masque"])

    # N03 — EF-04 : interpolation puis lissage (série complète)
    avant = df.sort_values(["parcelle_id", "annee", "decade"]).reset_index(drop=True)["ndvi"]
    df = ajouter_series_reconstruites(df)
    m = avant.isna()
    journal.noter("N03", "ndvi_interp", "Trous comblés par interpolation linéaire, lissage Savitzky-Golay (fenêtre 5, ordre 2)",
                  m, avant, df["ndvi_interp"])
    return df, journal


def verifier_jointure(parcelles: pd.DataFrame, ndvi: pd.DataFrame) -> dict:
    """Contrôle que la clé (parcelle_id, annee) est la même des deux côtés."""
    cle_p = set(zip(parcelles["parcelle_id"], parcelles["annee"]))
    cle_n = set(zip(ndvi["parcelle_id"], ndvi["annee"]))
    return {"communes": len(cle_p & cle_n),
            "parcelles_sans_ndvi": sorted(cle_p - cle_n),
            "ndvi_sans_parcelle": sorted(cle_n - cle_p)}


# --------------------------------------------------------------------------
# Rapport (EF-05)
# --------------------------------------------------------------------------
def ecrire_rapport(journaux: list[Journal], chemin_csv: str, chemin_md: str) -> pd.DataFrame:
    """Écrit le journal des règles en CSV et en Markdown lisible."""
    rapport = pd.concat([j.vers_dataframe() for j in journaux], ignore_index=True)
    rapport.to_csv(chemin_csv, index=False, encoding="utf-8", lineterminator="\n")
    colonnes = list(rapport.columns)
    lignes = ["# Rapport de qualité des données", "",
              "| " + " | ".join(colonnes) + " |", "|" + "---|" * len(colonnes)]
    for _, r in rapport.iterrows():
        lignes.append("| " + " | ".join(str(r[c]).replace("|", "/") for c in colonnes) + " |")
    with open(chemin_md, "w", encoding="utf-8", newline="\n") as f:  # mêmes octets sous Windows et Linux
        f.write("\n".join(lignes) + "\n")
    return rapport
