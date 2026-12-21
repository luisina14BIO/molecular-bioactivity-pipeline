from pathlib import Path

import joblib
import numpy as np
import polars as pl

from src.modeling.molecular_features import (
    smiles_to_molecules,
    generate_morgan_fingerprints
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MODEL_PATH = (
    PROJECT_ROOT / "models" / "random_forest_morgan.joblib"
)


def load_trained_model(model_path=DEFAULT_MODEL_PATH):
    """
    Carga el modelo Random Forest previamente entrenado.
    """
    model_path = Path(model_path)

    if not model_path.exists():
        raise FileNotFoundError(
            f"No se encontró el modelo: {model_path}"
        )

    return joblib.load(model_path)


def predict_from_smiles(smiles_list, model=None):
    """
    Predice pIC50 e IC50 estimado para una lista de SMILES.
    """

    if isinstance(smiles_list, str):
        smiles_list = [smiles_list]

    if not smiles_list:
        raise ValueError("La lista de SMILES está vacía.")

    molecules = smiles_to_molecules(smiles_list)

    fingerprints = generate_morgan_fingerprints(
        molecules,
        radius=2,
        n_bits=2048
    )

    if model is None:
        model = load_trained_model()

    predicted_pIC50 = model.predict(fingerprints)

    predicted_IC50_nM = np.power(
        10,
        9 - predicted_pIC50
    )

    return pl.DataFrame({
        "SMILES": smiles_list,
        "predicted_pIC50": predicted_pIC50,
        "predicted_IC50_nM": predicted_IC50_nM
    })
