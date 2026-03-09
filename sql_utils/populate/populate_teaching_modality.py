from sql_utils.models.teaching_modality import TeachingModality, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


def seed_teaching_modalities(session):
    modalities = [
        {"id": 1, "name": "Presencial"},
        {"id": 2, "name": "Curso a distância"}
    ]

    print("Seeding Teaching Modalities...")
    for mod_data in modalities:
        exists = session.query(TeachingModality).filter_by(id=mod_data["id"]).first()
        if not exists:
            new_mod = TeachingModality(
                id=mod_data["id"],
                name=mod_data["name"]
            )
            session.add(new_mod)
            print(f"Added: {mod_data['name']}")

    session.commit()
    print("Teaching Modalities seed completed.")


def populate_seed_teaching_modalities():
    database_url = "mysql+pymysql://root:admin@localhost/censo_superior"
    engine = create_engine(database_url)

    # Garante que a tabela seja criada antes do seed
    Base.metadata.create_all(bind=engine)

    session_local = sessionmaker(bind=engine)

    # O 'with' garante que a sessão seja fechada corretamente após o uso
    with session_local() as session:
        seed_teaching_modalities(session)


if __name__ == '__main__':
    populate_seed_teaching_modalities()