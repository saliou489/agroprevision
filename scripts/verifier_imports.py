"""Test d'import et de démarrage de l'environnement de référence (décision D-18).

Usage : docker compose --profile dev run --rm dev python scripts/verifier_imports.py [--db]
Code de sortie non nul si un module ne s'importe pas ou si la base est injoignable.
"""

import argparse
import importlib
import os
import platform
import sys

# (module importé, nom affiché) — une ligne par technologie de la pile (CdC §10.2)
MODULES = [
    ("pandas", "pandas"), ("numpy", "numpy"), ("scipy", "scipy"), ("pandera", "pandera"),
    ("geopandas", "geopandas"), ("yaml", "pyyaml"), ("sqlalchemy", "sqlalchemy"), ("psycopg", "psycopg"),
    ("sklearn", "scikit-learn"), ("lightgbm", "lightgbm"), ("torch", "torch"), ("mapie", "mapie"),
    ("shap", "shap"), ("mlflow", "mlflow"), ("fastapi", "fastapi"), ("uvicorn", "uvicorn"),
    ("pydantic", "pydantic"), ("jwt", "pyjwt"), ("bcrypt", "bcrypt"), ("httpx", "httpx"),
    ("streamlit", "streamlit"), ("plotly", "plotly"), ("chromadb", "chromadb"),
    ("sentence_transformers", "sentence-transformers"), ("pymupdf", "pymupdf"),
    ("nbconvert", "nbconvert"), ("pytest", "pytest"), ("mypy", "mypy"),
]


def verifier_modules() -> list[str]:
    echecs = []
    for module, nom in MODULES:
        try:
            m = importlib.import_module(module)
            print(f"OK    {nom:<22} {getattr(m, '__version__', '?')}")
        except Exception as e:  # on veut la liste complète des échecs, pas le premier
            print(f"ÉCHEC {nom:<22} {type(e).__name__}: {e}")
            echecs.append(nom)
    return echecs


def verifier_calculs() -> None:
    """Démarrage minimal : chaque bibliothèque de calcul exécute une opération."""
    import lightgbm as lgb
    import numpy as np
    import torch

    x = np.random.default_rng(0).normal(size=(200, 3))
    y = x[:, 0] * 2 + 1
    lgb.LGBMRegressor(objective="quantile", alpha=0.5, n_estimators=10, verbose=-1).fit(x, y)
    torch.nn.GRU(input_size=3, hidden_size=4, num_layers=2, batch_first=True)(torch.zeros(1, 12, 3))
    print(f"OK    calculs LightGBM quantile + GRU 2 couches (torch CUDA disponible : {torch.cuda.is_available()})")


def verifier_base() -> None:
    import sqlalchemy as sa

    with sa.create_engine(os.environ["DATABASE_URL"]).connect() as c:
        version = c.execute(sa.text("select version()")).scalar_one()
        postgis = c.execute(sa.text("select default_version from pg_available_extensions where name='postgis'")).scalar()
    print(f"OK    PostgreSQL : {version.split(',')[0]} ; PostGIS disponible : {postgis}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", action="store_true", help="vérifie aussi la connexion PostgreSQL")
    args = parser.parse_args()
    print(f"Python {platform.python_version()} ({sys.executable})")
    echecs = verifier_modules()
    verifier_calculs()
    if args.db:
        verifier_base()
    if echecs:
        sys.exit(f"{len(echecs)} module(s) en échec : {', '.join(echecs)}")


if __name__ == "__main__":
    main()
