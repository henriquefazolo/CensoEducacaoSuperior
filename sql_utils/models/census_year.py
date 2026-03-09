from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base
from .base import Base



class CensusYear(Base):
    """
    Temporal dimension representing the Census reference year.
    This table must be populated before the fact tables to maintain integrity.
    """
    __tablename__ = "census_years"

    # Column 1: NU_ANO_CENSO
    # Using the year itself as the Primary Key (Natural Key)
    year = Column(Integer, primary_key=True, autoincrement=False, name="NU_ANO_CENSO")

    # Optional metadata to describe the census edition
    description = Column(String(100), default="Ano de referência do Censo da Educação Superior")

    def __repr__(self):
        return f"<CensusYear(year={self.year})>"