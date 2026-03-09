from sqlalchemy import Column, Integer, String
from .base import Base


class TeachingModality(Base):
    """
    Dimension representing the Teaching Modality (Modalidade de Ensino).
    Based on INEP dictionary item: TP_MODALIDADE_ENSINO.
    Values: 1 (Presencial), 2 (Curso a distância).
    """
    __tablename__ = "teaching_modalities"

    # TP_MODALIDADE_ENSINO (Primary Key)
    id = Column(Integer, primary_key=True, autoincrement=False, name="TP_MODALIDADE_ENSINO")

    # Name of the modality (e.g., Presencial)
    name = Column(String(50), name="NO_MODALIDADE_ENSINO", nullable=False)

    # Detailed description from the INEP dictionary
    description = Column(String(255), default="Tipo da modalidade de ensino do curso")

    def __repr__(self):
        return f"<TeachingModality(id={self.id}, name='{self.name}')>"