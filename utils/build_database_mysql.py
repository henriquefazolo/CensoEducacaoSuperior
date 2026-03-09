import pandas as pd
import glob
import os
from sqlalchemy import create_engine, text

# --- CONFIGURAÇÕES ---
# Altere com suas credenciais do MySQL
USER = 'root'
PASSWORD = 'admin'
HOST = 'localhost'
DATABASE = 'censo_superior'


pasta_csv = r'C:\Users\henri\PycharmProjects\CensoEducacaoSuperior\microdados'
nome_arquivo_filtro = 'CURSOS' # Ou 'CURSOS'
nome_tabela = 'stg_cadastro_cursos'

# String de conexão para MySQL via SQLAlchemy
engine = create_engine(f"mysql+mysqlconnector://{USER}:{PASSWORD}@{HOST}/{DATABASE}")

# Busca recursiva dos arquivos
arquivos = glob.glob(os.path.join(pasta_csv, '**', f"*{nome_arquivo_filtro}*.csv"), recursive=True)
arquivos.sort()

print(f"Iniciando processamento de {len(arquivos)} arquivos no MySQL...\n")

def sincronizar_colunas_mysql(df, tabela, engine):
    """
    Adaptação do seu script para a sintaxe do MySQL.
    """
    with engine.connect() as conn:
        # 1. Obter colunas atuais do MySQL
        query = text(f"SHOW COLUMNS FROM {tabela}")
        try:
            result = conn.execute(query)
            colunas_db = [row[0] for row in result.fetchall()]
        except Exception:
            return # Tabela ainda não existe

        # 2. Identificar colunas novas
        novas_colunas = set(df.columns) - set(colunas_db)

        # 3. Adicionar colunas novas (MySQL usa sintaxe ligeiramente diferente)
        for col in novas_colunas:
            col_sql = f"`{col}`" # MySQL usa backticks para nomes de colunas
            try:
                print(f"   + Adicionando nova coluna no MySQL: {col}")
                conn.execute(text(f"ALTER TABLE {tabela} ADD COLUMN {col_sql} LONGTEXT"))
                conn.commit()
            except Exception as e:
                print(f"   ! Aviso ao criar coluna {col}: {e}")

# --- LOOP PRINCIPAL ---
for i, arquivo in enumerate(arquivos):
    nome_base = os.path.basename(arquivo)
    print(f"[{i + 1}/{len(arquivos)}] Lendo: {nome_base}...", end=" ", flush=True)

    try:
        df = pd.read_csv(
            arquivo,
            sep=';',
            encoding='latin-1',
            dtype=str,
            low_memory=False,
            on_bad_lines='warn'
        )
        df = df.where(pd.notnull(df), None)
        df.columns = df.columns.str.strip()


        if i == 0:
            # Cria a tabela inicial. Usamos LONGTEXT para garantir que caiba qualquer dado bruto
            # O SQLAlchemy converterá os dtypes 'object' do pandas para o MySQL
            df.to_sql(nome_tabela, engine, if_exists='replace', index=False, chunksize=5000)
            print(f"Tabela criada ({len(df)} reg)")
        else:
            sincronizar_colunas_mysql(df, nome_tabela, engine)
            df.to_sql(nome_tabela, engine, if_exists='append', index=False, chunksize=10000)
            print(f"Adicionado ({len(df)} reg)")

    except Exception as e:
        print(f"\n❌ Erro crítico no arquivo {nome_base}: {str(e)}")

print("\n✅ Carga no MySQL finalizada!")