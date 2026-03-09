from sqlalchemy import Column, Integer, String
from .base import Base


class IES(Base):
    """
    Table representing the Higher Education Institution (IES).
    Based on INEP dictionary items: CO_IES and NO_IES.
    """
    __tablename__ = "ies"

    # CO_IES (Primary Key)
    id = Column(Integer, primary_key=True, autoincrement=False, name="CO_IES")

    # NO_IES
    name = Column(String(200), name="NO_IES", nullable=False)

    description = Column(String(255), default="Nome da IES")

    def __repr__(self):
        return f"<IES(id={self.id}, name='{self.name}')>"