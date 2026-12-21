import numpy as np

from rdkit import Chem, DataStructs
from rdkit.Chem import (
    Descriptors,
    Lipinski,
    rdMolDescriptors,
    rdFingerprintGenerator
)


# Descriptores fisicoquímicos utilizados
DESCRIPTOR_NAMES = [
    "MolWt",
    "LogP",
    "TPSA",
    "HBD",
    "HBA",
    "RotatableBonds",
    "RingCount",
    "HeavyAtomCount"
]


def smiles_to_molecules(smiles_list):
    """
    Convierte una lista de SMILES en moléculas RDKit.

    Raises:
        ValueError: si algún SMILES no puede convertirse.
    """
    molecules = []
    invalid_indices = []

    for i, smiles in enumerate(smiles_list):
        mol = Chem.MolFromSmiles(smiles)

        if mol is None:
            invalid_indices.append(i)
        else:
            molecules.append(mol)

    if invalid_indices:
        raise ValueError(
            f"Se encontraron SMILES inválidos en las posiciones: "
            f"{invalid_indices[:10]}"
        )

    return molecules


def generate_morgan_fingerprints(molecules, radius=2, n_bits=2048):
    """
    Genera fingerprints Morgan y los devuelve como matriz binaria.
    """
    generator = rdFingerprintGenerator.GetMorganGenerator(
        radius=radius,
        fpSize=n_bits
    )

    fingerprints = np.zeros(
        (len(molecules), n_bits),
        dtype=np.uint8
    )

    for i, mol in enumerate(molecules):
        if mol is None:
            raise ValueError(f"Molécula inválida en la posición {i}.")

        fingerprint = generator.GetFingerprint(mol)

        DataStructs.ConvertToNumpyArray(
            fingerprint,
            fingerprints[i]
        )

    return fingerprints


def generate_descriptors(molecules):
    """
    Calcula los ocho descriptores fisicoquímicos utilizados
    en el proyecto.
    """
    descriptors = []

    for i, mol in enumerate(molecules):
        if mol is None:
            raise ValueError(f"Molécula inválida en la posición {i}.")

        values = [
            Descriptors.MolWt(mol),
            Descriptors.MolLogP(mol),
            Descriptors.TPSA(mol),
            Lipinski.NumHDonors(mol),
            Lipinski.NumHAcceptors(mol),
            Lipinski.NumRotatableBonds(mol),
            Lipinski.RingCount(mol),
            Lipinski.HeavyAtomCount(mol)
        ]

        descriptors.append(values)

    return np.array(descriptors, dtype=np.float64)
