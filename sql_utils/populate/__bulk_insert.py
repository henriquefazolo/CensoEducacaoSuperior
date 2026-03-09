import os
import glob
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sql_utils.models import Base
import numpy as np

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

        for file_path in files:
            print(f"Reading: {os.path.basename(file_path)}")

            df = pd.read_csv(file_path,
                             sep=';',
                             encoding='latin-1')
            df_sql = df.replace({np.nan: None, pd.NaT: None})

            for col in df.columns:
                if pd.api.types.is_numeric_dtype(df[col]):
                    df[col] = df[col].fillna(0)
                elif pd.api.types.is_datetime64_any_dtype(df[col]):
                    df[col] = df[col].where(df[col].notnull(), None)
                else:
                    df[col] = df[col].fillna('')

            df_sql.to_sql('fct_course', con=engine, if_exists='append', index=False)
            session.commit()


    except Exception as e:
        session.rollback()
        print(f"An error occurred: {e}")
    finally:
        session.close()


if __name__ == "__main__":
    PATH_TO_CSVS = r'/microdados'
    populate_ies(PATH_TO_CSVS, name_filter='CURSO')