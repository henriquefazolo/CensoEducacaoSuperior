import os
import glob
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sql_utils.models import Base, Course

# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_course(folder_path, name_filter):
    Base.metadata.create_all(bind=engine)
    # Ordenamos os arquivos por nome (que geralmente contém o ano) para ajudar na lógica de atualização
    files = sorted(glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True))

    session = SessionLocal()

    try:
        # 1. Cache de IDs existentes para evitar milhares de queries SELECT
        print("Loading existing courses into cache...")
        existing_courses = {c.id: c for c in session.execute(select(Course)).scalars().all()}

        for file_path in files:
            print(f"Processing: {os.path.basename(file_path)}")

            # Incluímos CO_IES porque ele é obrigatório na sua model (FK)
            df = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                usecols=['CO_CURSO', 'NO_CURSO', 'CO_IES', 'NU_ANO_CENSO'],
                dtype={'CO_CURSO': int, 'NO_CURSO': str, 'CO_IES': int, 'NU_ANO_CENSO': int}
            ).dropna(subset=['CO_CURSO', 'NO_CURSO', 'CO_IES']).drop_duplicates(subset=['CO_CURSO'])

            current_file_year = int(df['NU_ANO_CENSO'].iloc[0])
            new_records = 0
            updates = 0

            for _, row in df.iterrows():
                c_id = row['CO_CURSO']
                c_name = row['NO_CURSO']
                ies_id = row['CO_IES']

                if c_id not in existing_courses:
                    # Se não existe no cache, cria
                    new_course = Course(id=c_id, name=c_name, ies_id=ies_id)
                    session.add(new_course)
                    existing_courses[c_id] = new_course # Adiciona ao cache
                    new_records += 1
                else:
                    # Se existe, verifica se o nome mudou (sempre assume que o arquivo atual é o mais recente se files estiver ordenado)
                    course_obj = existing_courses[c_id]
                    if course_obj.name != c_name:
                        course_obj.name = c_name
                        updates += 1

            session.commit()
            print(f"Year {current_file_year}: Added {new_records}, Updated {updates}")

        print("Course population completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    PATH_TO_CSVS = r'/microdados'
    populate_course(PATH_TO_CSVS, name_filter='CURSO')