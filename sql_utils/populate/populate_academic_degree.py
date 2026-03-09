from sql_utils.models.academic_degree import AcademicDegree, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def seed_academic_degrees(session):
    degrees = [
        {"id": 1, "name": "Bacharelado"},
        {"id": 2, "name": "Licenciatura"},
        {"id": 3, "name": "Tecnológico"},
        {"id": 4, "name": "Bacharelado e Licenciatura"},

    ]

    print("Seeding Academic Degrees...")
    for degree_data in degrees:
        exists = session.query(AcademicDegree).filter_by(id=degree_data["id"]).first()
        if not exists:
            new_degree = AcademicDegree(
                id=degree_data["id"],
                name=degree_data["name"]
            )
            session.add(new_degree)
            print(f"Added: {degree_data['name']}")

    session.commit()
    print("Academic Degrees seed completed.")


def populate_seed_academic_degrees():
    database_url = "mysql+pymysql://root:admin@localhost/censo_superior"
    engine = create_engine(database_url)

    # Garante que a tabela seja criada antes do seed
    Base.metadata.create_all(bind=engine)

    session_local = sessionmaker(bind=engine)

    # O 'with' garante que a sessão seja fechada corretamente após o uso
    with session_local() as session:
        seed_academic_degrees(session)


if __name__ == '__main__':
    populate_seed_academic_degrees()