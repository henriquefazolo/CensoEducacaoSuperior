import sqlite3
import pandas as pd
import glob
import os
import traceback

# --- CONFIGURAÇÕES ---
pasta_csv = r'../microdados'
nome_banco = '../database.db'
nome_arquivo = 'IES'
nome_tabela = 'cadastro_ies'

# Busca recursiva dos arquivos
arquivos = glob.glob(os.path.join(pasta_csv, '**', f"*{nome_arquivo}*.csv"), recursive=True)
arquivos.sort()  # Ordenar garante que processe cronologicamente se os nomes ajudarem

print(f"Iniciando processamento de {len(arquivos)} arquivos...\n")
conn = sqlite3.connect(nome_banco)


def sincronizar_colunas(df, tabela, conexao):
    """
    Verifica se existem colunas no DataFrame que não existem na tabela SQL.
    Se existirem, cria essas colunas na tabela usando ALTER TABLE.
    """
    cursor = conexao.cursor()

    # 1. Obter colunas atuais do banco de dados
    # PRAGMA table_info retorna tuplas onde o índice 1 é o nome da coluna
    try:
        colunas_db = [row[1] for row in cursor.execute(f"PRAGMA table_info({tabela})")]
    except:
        return  # Se a tabela não existe, não faz nada (será criada no to_sql)

    # 2. Identificar colunas novas (que estão no DF mas não no Banco)
    # Convertemos para set para comparação rápida
    novas_colunas = set(df.columns) - set(colunas_db)

    # 3. Adicionar cada coluna nova
    for col in novas_colunas:
        # Sanitização básica para evitar erros de sintaxe SQL se houver espaços
        col_sql = f'"{col}"'
        try:
            print(f"   + Adicionando nova coluna detectada: {col}")
            cursor.execute(f"ALTER TABLE {tabela} ADD COLUMN {col_sql} TEXT")
        except Exception as e:
            print(f"   ! Aviso ao criar coluna {col}: {e}")

    conexao.commit()


# --- LOOP PRINCIPAL ---
for i, arquivo in enumerate(arquivos):
    nome_arquivo_base = os.path.basename(arquivo)
    print(f"[{i + 1}/{len(arquivos)}] Lendo: {nome_arquivo_base}...", end=" ", flush=True)

    try:
        # Lê o CSV (Lendo tudo como string para evitar erros de dtypes e vírgulas)
        df = pd.read_csv(
            arquivo,
            sep=';',
            encoding='latin-1',
            dtype=str,
            low_memory=False,
            on_bad_lines='warn'
        )

        # Limpeza básica: remover espaços em branco dos nomes das colunas
        df.columns = df.columns.str.strip()

        if i == 0:
            # No primeiro arquivo, criamos a tabela do zero
            # if_exists='replace' já define o schema inicial
            df.to_sql(nome_tabela, conn, if_exists='replace', index=False)
            print(f"Tabela criada ({len(df)} reg)")
        else:
            # A partir do segundo arquivo, sincronizamos as colunas antes de inserir
            sincronizar_colunas(df, nome_tabela, conn)

            # Agora é seguro fazer o append
            df.to_sql(nome_tabela, conn, if_exists='append', index=False)
            print(f"Adicionado ({len(df)} reg)")

    except Exception as e:
        print(f"\n❌ Erro crítico no arquivo {nome_arquivo_base}: {str(e)}")
        # print(traceback.format_exc()) # Descomente para debug pesado

conn.close()
print("\n✅ Processo finalizado com sucesso!")