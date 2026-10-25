"""Contrôles de schéma Pandera (EF-01) : fichiers bruts puis fichiers nettoyés."""

import pandera.pandas as pa

from agroprevision.cleaning import DEPARTEMENT_REGION, _cle

COLONNES_PARCELLES = [
    "id_obs", "parcelle_id", "cooperative", "region", "departement", "latitude",
    "longitude", "annee", "culture", "variete", "surface_ha", "type_sol", "pH_sol",
    "matiere_organique_pct", "date_semis", "pluie_cumul_mm", "nb_jours_pluie",
    "pause_pluvio_max_j", "temp_max_moy_c", "engrais_kg_ha", "semence_certifiee",
    "irrigation", "appui_technique", "rendement_t_ha",
]
COLONNES_NDVI = ["parcelle_id", "annee", "decade", "date", "ndvi", "evi", "couverture_nuageuse_pct"]

# Brut : on vérifie seulement que les colonnes sont là et que les nombres sont des nombres.
SCHEMA_PARCELLES_BRUT = pa.DataFrameSchema(
    {c: pa.Column(nullable=True) for c in COLONNES_PARCELLES}
    | {c: pa.Column(float, nullable=True, coerce=True) for c in (
        "latitude", "longitude", "surface_ha", "pH_sol", "pluie_cumul_mm",
        "temp_max_moy_c", "engrais_kg_ha", "rendement_t_ha")},
    strict=False,
)
SCHEMA_NDVI_BRUT = pa.DataFrameSchema(
    {c: pa.Column(nullable=True) for c in COLONNES_NDVI}
    | {"ndvi": pa.Column(float, nullable=True, coerce=True)},
    strict=False,
)

# Propre : on vérifie les DOMAINES, c'est-à-dire que les anomalies sont bien parties.
OUI_NON = ["Oui", "Non"]
SCHEMA_PARCELLES_PROPRE = pa.DataFrameSchema(
    {
        "id_obs": pa.Column(str, unique=True),
        "annee": pa.Column(int, pa.Check.isin([2022, 2023, 2024, 2025])),
        "culture": pa.Column(str, pa.Check.isin(["Arachide", "Mil", "Maïs", "Sorgho", "Niébé"])),
        "region": pa.Column(str, pa.Check.isin(["Kaolack", "Fatick", "Kaffrine", "Diourbel"])),
        "latitude": pa.Column(float, pa.Check.in_range(12, 16.5)),
        "longitude": pa.Column(float, pa.Check.in_range(-17.5, -14)),
        "surface_ha": pa.Column(float, pa.Check.in_range(0.1, 20)),
        "pH_sol": pa.Column(float, pa.Check.in_range(3, 9), nullable=True),
        "matiere_organique_pct": pa.Column(float, pa.Check.in_range(0, 5), nullable=True),
        "pluie_cumul_mm": pa.Column(float, pa.Check.in_range(1, 2000), nullable=True),
        "pause_pluvio_max_j": pa.Column(float, pa.Check.in_range(0, 100), coerce=True),
        "temp_max_moy_c": pa.Column(float, pa.Check.in_range(25, 45), nullable=True),
        "engrais_kg_ha": pa.Column(float, pa.Check.ge(0), nullable=True),
        "semence_certifiee": pa.Column(str, pa.Check.isin(OUI_NON)),
        "irrigation": pa.Column(str, pa.Check.isin(OUI_NON)),
        "appui_technique": pa.Column(str, pa.Check.isin(OUI_NON)),
        "rendement_t_ha": pa.Column(float, pa.Check.in_range(0, 10), nullable=True),
        "rendement_exploitable": pa.Column(bool),
        "rendement_suspect": pa.Column(bool),
        "date_semis": pa.Column("datetime64[ns]", nullable=False, coerce=True),
        "date_semis_reconstruite": pa.Column(bool),
        "engrais_kg_ha_manquant": pa.Column(bool),
        "variete_manquant": pa.Column(bool),
    },
    checks=[
        # D-20 : la région est toujours celle du département
        pa.Check(lambda d: d["departement"].map(_cle).map(DEPARTEMENT_REGION) == d["region"],
                 name="region_coherente_avec_departement"),
        # EF-03 : attributs constants identiques sur toutes les campagnes d'une parcelle
        pa.Check(lambda d: (d.groupby("parcelle_id")[["type_sol", "pH_sol", "matiere_organique_pct", "departement"]]
                            .transform("nunique") <= 1).all(axis=1),
                 name="attributs_constants_par_parcelle"),
    ],
    unique=["parcelle_id", "annee"],  # une ligne par parcelle et par campagne
    strict=False,
)
SCHEMA_NDVI_PROPRE = pa.DataFrameSchema(
    {
        "decade": pa.Column(int, pa.Check.in_range(1, 12)),
        "ndvi": pa.Column(float, pa.Check.in_range(-1, 1), nullable=True),
        "evi": pa.Column(float, pa.Check.in_range(-1, 1), nullable=True),
        "ndvi_interp": pa.Column(float, pa.Check.in_range(-1, 1)),
        "ndvi_lisse": pa.Column(float, pa.Check.in_range(-1, 1)),
    },
    unique=["parcelle_id", "annee", "decade"],
    strict=False,
)
