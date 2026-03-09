from sqlalchemy import Column, Integer, String
from .base import Base


class AcademicDegree(Base):
    """
    Dimension representing the Academic Degree (Grau Acadêmico).
    Based on INEP dictionary item: TP_GRAU_ACADEMICO.
    Values: 1 (Bacharelado), 2 (Licenciatura), 3 (Tecnológico), 4 (Bacharelado e Licenciatura).
    """
    __tablename__ = "academic_degrees"

    # TP_GRAU_ACADEMICO (Primary Key)
    id = Column(Integer, primary_key=True, autoincrement=False, name="TP_GRAU_ACADEMICO")

    # Name of the degree (e.g., Bacharelado)
    name = Column(String(50), name="NO_GRAU_ACADEMICO", nullable=False)

    # Detailed description from the INEP dictionary
    description = Column(String(255), default="Tipo do grau acadêmico conferido ao aluno pela conclusão dos "
                                              "requisitos exigidos pelo curso")

    def __repr__(self):
        return f"<AcademicDegree(id={self.id}, name='{self.name}')>"