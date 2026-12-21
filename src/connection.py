from pathlib import Path
from sqlalchemy import create_engine

from src.database.models import Base


def get_database_path(project_root=None):
    """
    Obtiene la ruta de la base de datos SQLite.
    """
    if project_root is None:
        project_root = Path(__file__).resolve().parents[2]

    return project_root / "database" / "egfr_bioactivity.db"


def get_engine(project_root=None, echo=False):
    """
    Crea y devuelve el engine de SQLAlchemy.
    """
    db_file = get_database_path(project_root)

    db_file.parent.mkdir(parents=True, exist_ok=True)

    return create_engine(
        f"sqlite:///{db_file.as_posix()}",
        echo=echo
    )


def create_tables(engine):
    """
    Crea las tablas definidas en los modelos ORM.
    """
    Base.metadata.create_all(engine)
