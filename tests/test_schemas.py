"""EF-01 (consigne 32) : le schéma brut rejette une colonne manquante et un type invalide, pour les deux fichiers."""

import pandas as pd
import pandera.errors
import pytest

from agroprevision.schemas import COLONNES_NDVI, COLONNES_PARCELLES, SCHEMA_NDVI_BRUT, SCHEMA_PARCELLES_BRUT

ERREURS = (pandera.errors.SchemaError, pandera.errors.SchemaErrors)
CAS = [(SCHEMA_PARCELLES_BRUT, COLONNES_PARCELLES, "rendement_t_ha"), (SCHEMA_NDVI_BRUT, COLONNES_NDVI, "ndvi")]


def valide(colonnes: list[str]) -> pd.DataFrame:
    return pd.DataFrame({c: [1.0, 2.0] for c in colonnes})


def test_nombre_de_colonnes_attendu():
    assert (len(COLONNES_PARCELLES), len(COLONNES_NDVI)) == (24, 7)


@pytest.mark.parametrize("schema,colonnes,numerique", CAS)
def test_fichier_valide_accepte(schema, colonnes, numerique):
    assert len(schema.validate(valide(colonnes))) == 2


@pytest.mark.parametrize("schema,colonnes,numerique", CAS)
def test_schema_brut_rejette_une_colonne_manquante(schema, colonnes, numerique):
    with pytest.raises(ERREURS, match=numerique):
        schema.validate(valide(colonnes).drop(columns=numerique))


@pytest.mark.parametrize("schema,colonnes,numerique", CAS)
def test_schema_brut_rejette_un_type_invalide(schema, colonnes, numerique):
    d = valide(colonnes).astype({numerique: object})
    d.loc[0, numerique] = "pas un nombre"
    with pytest.raises(ERREURS, match=numerique):
        schema.validate(d)
