from pathlib import Path

import duckdb
import polars as pl
import requests


def load_raw_activities(file_path):
    """
    Carga los registros originales de actividad desde JSONL
    utilizando Polars.
    """
    return pl.read_ndjson(
        file_path,
        infer_schema_length=None
    )


def summarize_raw_activities(df_raw):
    """
    Realiza una auditoría inicial de los registros utilizando DuckDB.
    """
    con = duckdb.connect()

    try:
        con.register("activities", df_raw)

        summary = con.execute("""
            SELECT
                COUNT(*) AS total_records,
                COUNT(DISTINCT molecule_chembl_id) AS unique_molecules,
                COUNT(DISTINCT assay_chembl_id) AS unique_assays,
                COUNT(DISTINCT document_chembl_id) AS unique_documents
            FROM activities
        """).fetchdf()

    finally:
        con.close()

    return summary


def fetch_assay_metadata(base_url, target_id, page_size=1000):
    """
    Recupera los metadatos de los ensayos asociados al target
    mediante la API pública de ChEMBL.
    """
    session = requests.Session()

    all_assays = []
    offset = 0
    total_assays = None

    while total_assays is None or offset < total_assays:

        response = session.get(
            f"{base_url}/assay.json",
            params={
                "target_chembl_id": target_id,
                "limit": page_size,
                "offset": offset
            },
            timeout=60
        )

        response.raise_for_status()
        data = response.json()

        if total_assays is None:
            total_assays = data["page_meta"]["total_count"]

        assays = data["assays"]
        all_assays.extend(assays)

        offset += len(assays)

        if not assays:
            break

    session.close()

    df_assays_raw = pl.DataFrame(
        all_assays,
        infer_schema_length=None,
        strict=False
    )

    assay_columns = [
        "assay_chembl_id",
        "relationship_type",
        "confidence_score"
    ]

    return df_assays_raw.select(assay_columns)


def build_molecular_dataset(df_raw, df_assays):
    """
    Aplica los criterios de selección, normalización y
    consolidación definidos en el notebook 02.
    """

    # Crear una copia de trabajo
    df_candidate = df_raw.clone()

    # Convertir standard_value a tipo numérico
    df_candidate = df_candidate.with_columns(
        pl.col("standard_value")
        .cast(pl.Float64, strict=False)
        .alias("standard_value")
    )

    # Selección inicial de registros
    df_candidate = df_candidate.filter(
        (pl.col("standard_units") == "nM") &
        (pl.col("standard_relation") == "=") &
        (pl.col("standard_value") > 0) &
        (pl.col("canonical_smiles").is_not_null()) &
        (pl.col("canonical_smiles").str.strip_chars() != "") &
        (
            pl.col("data_validity_comment").is_null() |
            (
                pl.col("data_validity_comment")
                != "Potential transcription error"
            )
        )
    )

    # Calcular pIC50 a partir de IC50 en nM
    df_candidate = df_candidate.with_columns(
        (
            9 - pl.col("standard_value").log10()
        ).alias("pIC50")
    )

    # Excluir registros Outside typical range sin unidad original
    df_candidate = df_candidate.filter(
        ~(
            (pl.col("data_validity_comment") == "Outside typical range") &
            pl.col("units").is_null()
        )
    )

    # Integrar metadatos de los ensayos
    df_candidate = df_candidate.join(
        df_assays.select(
            "assay_chembl_id",
            "relationship_type",
            "confidence_score"
        ),
        on="assay_chembl_id",
        how="left",
        suffix="_right"
    )

    # Conservar relaciones directas con EGFR
    df_candidate = df_candidate.filter(
        pl.col("relationship_type") == "D"
    )

    # Consolidar mediciones por molécula
    df_molecular = (
        df_candidate
        .group_by("molecule_chembl_id")
        .agg(
            pl.col("canonical_smiles").first().alias("canonical_smiles"),
            pl.col("pIC50").median().alias("pIC50"),
            pl.len().alias("n_measurements"),
            pl.col("pIC50").std().alias("pIC50_std"),
            pl.col("pIC50").min().alias("pIC50_min"),
            pl.col("pIC50").max().alias("pIC50_max"),
            pl.col("assay_chembl_id").n_unique().alias("n_assays")
        )
        .sort("molecule_chembl_id")
    )

    return df_molecular


def save_molecular_dataset(df_molecular, output_path):
    """
    Guarda el dataset molecular procesado en formato Parquet.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df_molecular.write_parquet(output_path)

    return output_path
