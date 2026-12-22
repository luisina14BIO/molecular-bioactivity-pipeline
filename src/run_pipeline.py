import sys
from pathlib import Path

import polars as pl


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.processing.etl import (
    load_raw_activities,
    build_molecular_dataset,
    save_molecular_dataset as save_parquet
)

from src.database.connection import get_engine
from src.database.operations import (
    save_molecular_dataset,
    load_molecular_dataset
)


# Rutas de entrada
RAW_DATA_PATH = (
    PROJECT_ROOT / "data" / "raw" / "egfr_ic50_raw.jsonl"
)

ASSAY_METADATA_PATH = (
    PROJECT_ROOT / "data" / "processed" / "egfr_assay_metadata.parquet"
)

# Ruta de salida
MOLECULAR_DATASET_PATH = (
    PROJECT_ROOT / "data" / "processed" / "egfr_molecular_dataset.parquet"
)


def validate_input_files():
    """Verifica que los archivos necesarios estén disponibles."""

    required_files = [
        RAW_DATA_PATH,
        ASSAY_METADATA_PATH
    ]

    missing_files = [
        path for path in required_files
        if not path.exists()
    ]

    if missing_files:
        missing_paths = "\n".join(
            f"- {path}" for path in missing_files
        )

        raise FileNotFoundError(
            "\nNo se encontraron todos los archivos necesarios "
            "para ejecutar el pipeline:\n"
            f"{missing_paths}\n\n"
            "El archivo egfr_ic50_raw.jsonl debe obtenerse "
            "ejecutando el proceso de ingesta documentado en "
            "'01_ingesta_chembl.ipynb'.\n"
            "Verificá también que los metadatos de ensayos estén "
            "disponibles en data/processed/."
        )


def run_pipeline():

    validate_input_files()

    print("1. Cargando actividades originales...")
    df_raw = load_raw_activities(RAW_DATA_PATH)
    print("Registros originales:", df_raw.height)

    print("\n2. Cargando metadatos de ensayos...")
    df_assays = pl.read_parquet(ASSAY_METADATA_PATH)
    print("Ensayos recuperados:", df_assays.height)

    print("\n3. Construyendo dataset molecular...")
    df_molecular = build_molecular_dataset(df_raw, df_assays)
    print("Dataset molecular:", df_molecular.shape)

    print("\n4. Guardando dataset Parquet...")
    save_parquet(df_molecular, MOLECULAR_DATASET_PATH)

    print("\n5. Guardando datos en SQLite...")
    engine = get_engine(PROJECT_ROOT)
    save_molecular_dataset(df_molecular, engine)

    print("\n6. Verificando lectura desde SQLite...")
    df_db = load_molecular_dataset(engine)
    print("Registros recuperados:", df_db.height)

    print("\nPipeline finalizado correctamente.")


if __name__ == "__main__":
    run_pipeline()

