import os
import glob
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sql_utils.models.city import Base, City  # Importando City em vez de Course

# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_cities(folder_path, name_filter):
    Base.metadata.create_all(bind=engine)

    # Busca arquivos que contenham o filtro (geralmente arquivos de CURSO ou IES possuem dados geográficos)
    files = sorted(glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True))

    session = SessionLocal()

    try:
        # 1. Cache de IDs existentes para evitar milhares de queries SELECT
        print("Loading existing cities into cache...")
        existing_cities = {c.id: c for c in session.execute(select(City)).scalars().all()}

        for file_path in files:
            print(f"Processing: {os.path.basename(file_path)}")

            # Lemos os dados geográficos e o ano
            df = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                usecols=['CO_MUNICIPIO', 'NO_MUNICIPIO', 'CO_UF', 'NU_ANO_CENSO'],
                dtype={'CO_MUNICIPIO': float, 'CO_UF': float, 'NU_ANO_CENSO': int},
                low_memory=False
            )

            # Limpeza essencial: remove NaNs e duplicados de ID no mesmo arquivo
            # 1. Remova linhas onde o código do município é nulo antes de converter
            df = df.dropna(subset=['CO_MUNICIPIO']).copy()

            # 2. Agora converta os tipos com segurança
            df['CO_MUNICIPIO'] = df['CO_MUNICIPIO'].astype(int)

            # 3. Trate o CO_UF (que pode ser nulo em alguns casos raros)
            df['CO_UF'] = df['CO_UF'].fillna(0).astype(int).replace(0, None)

            # 4. Remova duplicados para não processar a mesma cidade milhares de vezes por arquivo
            df = df.drop_duplicates(subset=['CO_MUNICIPIO'])

            current_file_year = int(df['NU_ANO_CENSO'].iloc[0])
            new_records = 0
            updates = 0

            for _, row in df.iterrows():
                city_id = row['CO_MUNICIPIO']
                city_name = str(row['NO_MUNICIPIO'])
                state_id = row['CO_UF']

                if city_id not in existing_cities:
                    # Se não existe no cache, cria a nova cidade
                    new_city = City(id=city_id, name=city_name, state_id=state_id)
                    session.add(new_city)
                    existing_cities[city_id] = new_city  # Atualiza o cache
                    new_records += 1
                else:
                    # Se existe, verifica se o nome mudou (Upsert)
                    city_obj = existing_cities[city_id]
                    if city_obj.name != city_name:
                        city_obj.name = city_name
                        updates += 1

            session.commit()
            print(f"Year {current_file_year}: Added {new_records} cities, Updated {updates}")

        print("City population completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    PATH_TO_CSVS = r'/microdados'
    # Cidades podem ser extraídas tanto de arquivos de IES quanto de CURSO
    populate_cities(PATH_TO_CSVS, name_filter='CURSO')