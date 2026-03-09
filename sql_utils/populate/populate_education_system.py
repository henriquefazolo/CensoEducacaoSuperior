from sql_utils.models.education_system import EducationSystem, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def seed_education_system(session):
    networks = [
        {"id": 1, "name": "Pública"},
        {"id": 2, "name": "Privada"}
    ]

    print("Seeding Network Types...")
    for net_data in networks:
        exists = session.query(EducationSystem).filter_by(id=net_data["id"]).first()
        if not exists:
            new_net = EducationSystem(
                id=net_data["id"],
                name=net_data["name"]
            )
            session.add(new_net)
            print(f"Added: {net_data['name']}")

    session.commit()


def populate_seed_education_system():
    database_url = "mysql+pymysql://root:admin@localhost/censo_superior"
    engine = create_engine(database_url)

    # Garante que a tabela seja criada antes do seed
    Base.metadata.create_all(bind=engine)

    session_local = sessionmaker(bind=engine)

    # O 'with' garante que a sessão seja fechada corretamente após o uso
    with session_local() as session:
        seed_education_system(session)


if __name__ == '__main__':
    populate_seed_education_system()
    