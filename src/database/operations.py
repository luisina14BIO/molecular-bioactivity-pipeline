import polars as pl

from sqlalchemy import delete, insert
from sqlalchemy.orm import Session

from src.database.models import Molecule
from src.database.connection import create_tables


def save_molecular_dataset(df_molecular, engine):
    """
    Guarda el dataset molecular en SQLite.
    Reemplaza los registros existentes de la tabla molecules.
    """

    create_tables(engine)

    records = df_molecular.to_dicts()

    with Session(engine) as session:
        try:
            session.execute(delete(Molecule))

            session.execute(
                insert(Molecule),
                records
            )

            session.commit()

        except Exception:
            session.rollback()
            raise

    print(f"Registros guardados en SQLite: {len(records)}")


def load_molecular_dataset(engine):
    """
    Lee el dataset molecular directamente desde SQLite.
    """

    with engine.connect() as connection:
        df = pl.read_database(
            query="SELECT * FROM molecules",
            connection=connection
        )

    return df