from sqlalchemy import Column, Integer, String, ForeignKey
from .base import Base


class City(Base):
    """
    Dimension representing Cities/Municipalities.
    Based on INEP items: CO_MUNICIPIO and NO_MUNICIPIO.
    """
    __tablename__ = "cities"

    # CO_MUNICIPIO (Primary Key - IBGE Code)
    id = Column(Integer, primary_key=True, autoincrement=False, name="CO_MUNICIPIO")

    # NO_MUNICIPIO
    name = Column(String(150), name="NO_MUNICIPIO", nullable=False)

    # Connection to State (Foreign Key)
    state_id = Column(Integer, ForeignKey("states.CO_UF"), name="CO_UF", nullable=True)
    description = Column(String(255), default="Nome do Município do local de oferta do curso")

    def __repr__(self):
        return f"<City(id={self.id}, name='{self.name}')>"