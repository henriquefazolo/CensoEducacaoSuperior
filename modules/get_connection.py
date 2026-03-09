import sqlite3
import os

# Define o caminho do banco.
# Usamos caminho absoluto para evitar erros caso o script seja chamado de subpastas.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # Pega a pasta 'modules'
PROJECT_ROOT = os.path.dirname(BASE_DIR)  # Sobe um nível para a raiz
DB_PATH = os.path.join(PROJECT_ROOT, 'database.db')


def get_connection():
    """
    Estabelece e retorna uma conexão com o banco de dados SQLite.

    Returns:
        sqlite3.Connection: Objeto de conexão ou None em caso de erro.
    """
    if not os.path.exists(DB_PATH):
        print(f"❌ Erro Crítico: Banco de dados não encontrado em: {DB_PATH}")
        return None

    try:
        # check_same_thread=False é CRUCIAL para Streamlit, pois o Streamlit
        # roda em múltiplas threads e o SQLite bloqueia por padrão.
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, uri=True)

        conn.execute("PRAGMA mmap_size = 3000000000;")
        conn.execute("PRAGMA cache_size = -1000000;")  # Usa ~500MB de RAM p/ cache
        conn.execute("PRAGMA journal_mode = OFF;")
        conn.execute("PRAGMA synchronous = OFF;")
        conn.execute("PRAGMA temp_store = MEMORY;")

        return conn
    except sqlite3.Error as e:
        print(f"❌ Erro ao conectar ao SQLite: {e}")
        return None
