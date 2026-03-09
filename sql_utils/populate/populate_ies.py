import os
import glob
import pandas as pd
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sql_utils.models import Base, IES

# 1. Database Connection Setup
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def populate_ies(folder_path, name_filter):
    Base.metadata.create_all(bind=engine)
    files = glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True)

    # 1. Ordenar arquivos pelo ano para garantir que o mais recente seja processado por último
    # ou para rastrearmos a evolução. Vamos extrair o ano do conteúdo para decidir a atualização.
    session = SessionLocal()

    try:
        # Dicionário para controle local: {id: ano_da_ultima_atualizacao}
        # Isso evita updates desnecessários se o arquivo for mais antigo que o já processado
        ies_last_year = {}

        for file_path in files:
            print(f"Reading: {os.path.basename(file_path)}")

            # Lemos CO, NO e o ANO
            df = pd.read_csv(
                file_path,
                sep=';',
                encoding='latin-1',
                usecols=['CO_IES', 'NO_IES', 'NU_ANO_CENSO'],
                dtype={'CO_IES': int, 'NO_IES': str, 'NU_ANO_CENSO': int}
            ).dropna(subset=['CO_IES', 'NO_IES']).drop_duplicates(subset=['CO_IES'])

            current_file_year = int(df['NU_ANO_CENSO'].iloc[0])

            for _, row in df.iterrows():
                ies_id = row['CO_IES']
                ies_name = row['NO_IES']

                # Busca no banco
                statement = select(IES).where(IES.id == ies_id)
                existing_ies = session.execute(statement).scalar_one_or_none()

                if not existing_ies:
                    # Se não existe, cria
                    new_ies = IES(id=ies_id, name=ies_name)
                    session.add(new_ies)
                    ies_last_year[ies_id] = current_file_year
                    print(f"[{current_file_year}] Added: {ies_name}")
                else:
                    # Se já existe, verifica se o nome mudou E se este arquivo é mais recente
                    # Nota: Você pode precisar de uma coluna 'last_year_updated' no seu modelo IES
                    # para fazer essa verificação de forma persistente entre execuções.
                    if existing_ies.name != ies_name:
                        print(f"[{current_file_year}] Updating name: {existing_ies.name} -> {ies_name}")
                        existing_ies.name = ies_name

            # Commit por arquivo para garantir consistência
            session.commit()

        print("IES population and name updates completed successfully.")

    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    PATH_TO_CSVS = r'/microdados'
    populate_ies(PATH_TO_CSVS, name_filter='IES')