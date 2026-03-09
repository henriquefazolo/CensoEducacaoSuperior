from sqlalchemy import Column, Integer, String
from .base import Base


class Region(Base):
    """
    Geographic Region dimension.
    Based on INEP dictionary items 2 and 3.
    """
    __tablename__ = "regions"

    # Column 3: CO_REGIAO (Primary Key)
    # Description: Code of the geographic region
    id = Column(Integer, primary_key=True, autoincrement=False, name="CO_REGIAO")

    # Column 2: NO_REGIAO
    # Description: Name of the geographic region
    name = Column(String(20), name="NO_REGIAO", nullable=False)

    description = Column(String(100), default="Nome da região geográfica do local de oferta do curso")

    def __repr__(self):
        return f"<Region(id={self.id}, name='{self.name}')>"

