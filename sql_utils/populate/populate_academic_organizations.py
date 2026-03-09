from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sql_utils.models import Base, AcademicOrganization


def seed_academic_organizations(session):
    orgs = [
        {"id": 1, "name": "Universidade"},
        {"id": 2, "name": "Centro Universitário"},
        {"id": 3, "name": "Faculdade"},
        {"id": 4, "name": "Instituto Federal de Educação, Ciência e Tecnologia"},
        {"id": 5, "name": "Centro Federal de Educação Tecnológica"}
    ]

    print("Seeding Academic Organizations...")
    for org_data in orgs:
        # Usando a coluna 'id' que mapeamos para 'TP_ORGANIZACAO_ACADEMICA'
        exists = session.query(AcademicOrganization).filter_by(id=org_data["id"]).first()
        if not exists:
            new_org = AcademicOrganization(
                id=org_data["id"],
                name=org_data["name"]
            )
            session.add(new_org)
            print(f"Added: {org_data['name']}")

    session.commit()
    print("Seed completed successfully.")


def populate_seed_academic_organizations():
    database_url = "mysql+pymysql://root:admin@localhost/censo_superior"
    engine = create_engine(database_url)

    # Garante que a tabela seja criada antes do seed
    Base.metadata.create_all(bind=engine)

    session_local = sessionmaker(bind=engine)

    # O 'with' garante que a sessão seja fechada corretamente após o uso
    with session_local() as session:
        seed_academic_organizations(session)


if __name__ == '__main__':
    populate_seed_academic_organizations()