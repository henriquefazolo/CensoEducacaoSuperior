import pandas as pd
import streamlit as st
import sys
import os

# Truque para garantir que imports funcionem mesmo rodando localmente
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from modules import get_connection
except ImportError:
    import get_connection


# Configuração de Cache: TTL=3600 significa que os dados expiram após 1 hora
@st.cache_data(ttl=3600, show_spinner=False)
def run_query(query_sql: str, params: tuple = None) -> pd.DataFrame:
    """
    Executa uma query SQL e retorna um DataFrame do Pandas.
    Gerencia automaticamente a abertura e fechamento da conexão.

    Args:
        query_sql (str): A instrução SELECT.
        params (tuple, optional): Parâmetros para prevenir SQL Injection (ex: WHERE ano = ?).

    Returns:
        pd.DataFrame: Resultado da query. Retorna DF vazio em caso de erro.
    """
    conn = get_connection.get_connection()

    if conn is None:
        return pd.DataFrame()

    try:
        # O Pandas faz o trabalho pesado de converter SQL para DataFrame
        df = pd.read_sql(query_sql, conn, params=params)
        return df

    except Exception as e:
        # Em produção, mostramos o erro no log, e um aviso amigável na tela
        print(f"❌ Erro de SQL: {e}")
        st.error(f"Erro ao recuperar dados. Consulte o log.")
        return pd.DataFrame()

    finally:
        # Sempre fechar a conexão para liberar o arquivo do banco
        conn.close()


# --- BLOC DE TESTE LOCAL ---
if __name__ == "__main__":
    print("🔄 Testando conexão e query...")

    # Teste simples: Listar tabelas do banco
    teste_sql = "SELECT name FROM sqlite_master WHERE type='table';"
    df_teste = run_query(teste_sql)

    if not df_teste.empty:
        print("✅ Sucesso! Tabelas encontradas:")
        print(df_teste)
    else:
        print("⚠️ Conexão funcionou, mas não retornou tabelas ou deu erro.")