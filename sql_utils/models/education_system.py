from sqlalchemy import Column, Integer, String
from .base import Base


class EducationSystem(Base):
    """
    Dimension representing the EducationSystem (Rede de Ensino).
    Based on INEP dictionary item: TP_REDE
    Values: 1 (Public), 2 (Private)
    """
    __tablename__ = "education_system"

    # TP_REDE (Primary Key)
    id = Column(Integer, primary_key=True, autoincrement=False, name="TP_REDE")

    # Name of the network (Pública or Privada)
    name = Column(String(20), name="NO_REDE", nullable=False)

    description = Column(String(100), default="Rede de Ensino")

    def __repr__(self):
        return f"<EducationSystem(id={self.id}, name='{self.name}')>"