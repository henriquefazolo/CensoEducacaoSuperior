from sqlalchemy import Column, Integer, String
from .base import Base


class AcademicOrganization(Base):
    """
    Dimension representing the Type of Academic Organization.
    Based on INEP dictionary item: TP_ORGANIZACAO_ACADEMICA
    """
    __tablename__ = "academic_organizations"

    # TP_ORGANIZACAO_ACADEMICA (Primary Key)
    id = Column(Integer, primary_key=True, autoincrement=False, name="TP_ORGANIZACAO_ACADEMICA")

    # Description of the type (e.g., Universidade, Faculdade)
    name = Column(String(100), name="NO_ORGANIZACAO_ACADEMICA", nullable=False)

    description = Column(String(100), default="Tipo da Organização Acadêmica da IES")

    def __repr__(self):
        return f"<AcademicOrganization(id={self.id}, name='{self.name}')>"
