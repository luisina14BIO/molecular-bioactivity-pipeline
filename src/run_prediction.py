import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "random_forest_morgan.joblib"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.modeling.prediction import (
    load_trained_model,
    predict_from_smiles
)


def run_prediction(smiles_list, output_path=None):
    """
    Carga el modelo entrenado y predice la actividad
    inhibitoria estimada frente a EGFR.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "\nNo se encontró el modelo entrenado.\n"
            f"Ruta esperada: {MODEL_PATH}\n\n"
            "Para generar el modelo, ejecutar el proceso de "
            "entrenamiento documentado en el notebook "
            "'04_representacion_molecular_modelado.ipynb'.\n"
            "El archivo generado debe guardarse en la carpeta 'models/'."
        )

    model = load_trained_model(MODEL_PATH)

    predictions = predict_from_smiles(
        smiles_list,
        model=model
    )

    if output_path is not None:
        output_path = Path(output_path)

        if not output_path.is_absolute():
            output_path = PROJECT_ROOT / output_path

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        predictions.write_csv(output_path)
        print(f"\nPredicciones guardadas en: {output_path}")

    return predictions


def main():
    parser = argparse.ArgumentParser(
        description="Predicción de actividad inhibitoria frente a EGFR"
    )

    parser.add_argument(
        "--smiles",
        nargs="+",
        required=True,
        help="Uno o más SMILES de moléculas"
    )

    parser.add_argument(
        "--output",
        default=None,
        help="Ruta opcional para guardar las predicciones en CSV"
    )

    args = parser.parse_args()

    predictions = run_prediction(
        args.smiles,
        output_path=args.output
    )

    print("\nResultados de predicción:")
    print(predictions)


if __name__ == "__main__":
    main()
