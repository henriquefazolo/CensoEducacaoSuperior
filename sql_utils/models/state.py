from sqlalchemy import Column, Integer, String, ForeignKey
from .base import Base


class State(Base):
    """
    State (UF) dimension for the course offering location.
    Based on INEP dictionary items 4, 5, and 6.
    """
    __tablename__ = "states"

    # Column 6: CO_UF (Primary Key)
    # Description: IBGE code for the State
    id = Column(Integer, primary_key=True, autoincrement=False, name="CO_UF")

    #states.id (CO_UF)

    # Column 5: SG_UF
    # Description: State Initials (e.g., PR, SP, RJ)
    initials = Column(String(2), name="SG_UF", nullable=False)

    # Column 4: NO_UF
    # Description: Name of the State
    name = Column(String(50), name="NO_UF", nullable=False)

    # Relationship with Region (Column 3: CO_REGIAO)
    # This establishes the hierarchy: Region -> State
    region_id = Column(Integer, ForeignKey("regions.CO_REGIAO"), name="CO_REGIAO")

    description = Column(String(100), default="Nome da Unidade da Federação do local de oferta do curso")

    def __repr__(self):
        return f"<State(id={self.id}, initials='{self.initials}', name='{self.name}')>"