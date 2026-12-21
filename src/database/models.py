from sqlalchemy import String, Float, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Molecule(Base):
    """
    Modelo ORM para almacenar la actividad molecular
    experimental frente a EGFR.
    """

    __tablename__ = "molecules"

    molecule_chembl_id: Mapped[str] = mapped_column(
        String,
        primary_key=True
    )

    canonical_smiles: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    pIC50: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    n_measurements: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    pIC50_std: Mapped[float | None] = mapped_column(
        Float,
        nullable=True
    )

    pIC50_min: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    pIC50_max: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    n_assays: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
