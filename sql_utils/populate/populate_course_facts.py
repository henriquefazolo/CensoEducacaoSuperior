import os
import glob
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sql_utils.models import Base, CourseFact

# 1. Configuração da Conexão
# pool_size ajuda a manter conexões abertas para reuso entre chunks
DATABASE_URL = "mysql+pymysql://root:admin@localhost/censo_superior"
engine = create_engine(DATABASE_URL, pool_size=10, max_overflow=20)
SessionLocal = sessionmaker(bind=engine)


def delete_year_data(session, year):
    print(f"Limpando dados existentes do ano {year}...")
    session.query(CourseFact).filter(CourseFact.NU_ANO_CENSO == year).delete()
    session.commit()


def populate_course_facts(folder_path, name_filter):
    """
    Realiza a carga massiva da tabela de fatos de cursos.
    Trata NaNs, converte tipos de dados e utiliza bulk insert para performance.
    """
    # Garante que a tabela exista antes de começar
    Base.metadata.create_all(bind=engine)

    # Busca recursiva de arquivos CSV
    files = glob.glob(os.path.join(folder_path, '**', f"*{name_filter}*.csv"), recursive=True)

    # Colunas que são Chaves Estrangeiras (Devem ser INT e não podem ser NaN malformado)
    fk_columns = [
        'NU_ANO_CENSO', 'CO_IES', 'CO_CURSO', 'CO_REGIAO', 'CO_UF',
        'CO_MUNICIPIO', 'TP_ORGANIZACAO_ACADEMICA', 'TP_REDE',
        'TP_GRAU_ACADEMICO', 'TP_MODALIDADE_ENSINO', 'CO_CINE_AREA_GERAL'
    ]

    for file_path in files:
        print(f"\n[INÍCIO] Processando arquivo: {os.path.basename(file_path)}")

        check_year = pd.read_csv(
            file_path,
            sep=';',
            encoding='latin-1',
            nrows=1
        )

        year = check_year['NU_ANO_CENSO'][0]

        delete_year_data(session=SessionLocal(), year=year)

        # Leitura em pedaços (chunks) para economizar RAM
        chunk_iter = pd.read_csv(
            file_path,
            sep=';',
            encoding='latin-1',
            low_memory=False,
            chunksize=100000  # Tamanho ideal para bulk insert em rede local
        )

        for i, chunk in enumerate(chunk_iter):
            # --- PASSO 1: Limpeza Básica ---
            # Remove linhas onde os IDs fundamentais são nulos
            chunk = chunk.dropna(subset=['NU_ANO_CENSO', 'CO_CURSO', 'CO_IES'])

            # --- PASSO 2: Tratamento de Tipos (Float -> Int) ---
            # O Pandas lê IDs como 51.0 se houver nulos. O MySQL exige 51 (INT).
            for col in fk_columns:
                if col in chunk.columns:
                    # Converte para numérico, erros viram NaN, preenche com 0 e converte para int
                    chunk[col] = pd.to_numeric(chunk[col], errors='coerce').fillna(0).astype(int)
                    # Onde era 0 (nulo original), voltamos para None para o MySQL inserir NULL
                    chunk[col] = chunk[col].replace(0, None)

            # --- PASSO 3: Tratamento de NaNs (O Erro do MySQL) ---
            # Substitui todos os NaNs, NaTs e Infs remanescentes pelo None do Python (NULL no SQL)
            # convert_dtypes() ajuda a garantir que o replace funcione em tipos variados
            chunk = chunk.replace({np.nan: None, np.inf: None, -np.inf: None})

            # --- PASSO 4: Mapeamento e Inserção ---
            # Transforma o chunk em uma lista de dicionários
            data = chunk.to_dict(orient='records')

            if not data:
                continue

            # Inserção usando Bulk Mappings para máxima velocidade
            with SessionLocal() as session:
                try:
                    session.bulk_insert_mappings(CourseFact, data)
                    session.commit()
                    print(f"   - Chunk {i + 1}: {len(data)} linhas inseridas com sucesso.")
                except Exception as e:
                    session.rollback()
                    print(f"   - [ERRO] Falha no chunk {i + 1} do arquivo {os.path.basename(file_path)}: {e}")

    print("\n[SUCESSO] População da tabela CourseFact concluída.")


if __name__ == "__main__":
    # Caminho onde estão seus microdados
    PATH_TO_CSVS = r'/microdados'

    # Rodar a carga
    populate_course_facts(PATH_TO_CSVS, name_filter='CURSO')