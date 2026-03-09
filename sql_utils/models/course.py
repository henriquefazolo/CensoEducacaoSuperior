from sqlalchemy import Column, Integer, String, ForeignKey
from .base import Base


class Course(Base):
    """
    Table representing the Course.
    Based on INEP dictionary items: CO_CURSO, NO_CURSO and CO_IES.
    """
    __tablename__ = "courses"

    # CO_CURSO (Primary Key)
    id = Column(Integer, primary_key=True, autoincrement=False, name="CO_CURSO")

    # NO_CURSO
    name = Column(String(200), name="NO_CURSO", nullable=False)

    # CO_IES (Foreign Key)
    ies_id = Column(Integer, ForeignKey("ies.CO_IES"), name="CO_IES", nullable=False)

    description = Column(String(255), default="Nome do Curso")

    def __repr__(self):
        return f"<Course(id={self.id}, name='{self.name}')>"
