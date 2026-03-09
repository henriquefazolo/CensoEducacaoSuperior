from sqlalchemy import Column, String, Integer
from .base import Base


class CineGeneralArea(Base):
    """
    Dimension representing the CINE/UNESCO General Area.
    Based on INEP dictionary items: CO_CINE_AREA_GERAL and NO_CINE_AREA_GERAL.
    """
    __tablename__ = "cine_general_areas"

    # CO_CINE_AREA_GERAL (Primary Key)
    # Using String(2) because codes can be '01', '02', etc.
    id = Column(Integer, primary_key=True, autoincrement=False, name="CO_CINE_AREA_GERAL")

    # NO_CINE_AREA_GERAL
    name = Column(String(120), name="NO_CINE_AREA_GERAL", nullable=False)

    description = Column(String(255), default="Nome da área geral, conforme adaptação da Classificação Internacional "
                                              "Normalizada da Educação Cine Unesco")

    def __repr__(self):
        return f"<CineGeneralArea(id='{self.id}', name='{self.name}')>"