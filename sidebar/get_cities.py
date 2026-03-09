import streamlit as st
from modules import run_query  # Ou run_query, conforme seu projeto


@st.cache_data(ttl=3600)
def get(estados_selecionados=None):
    """
    Retorna lista de Municípios.
    Se 'estados_selecionados' for passado (ex: ['SP', 'PR']),
    filtra apenas as cidades desses estados.
    """

    # Query Base
    query = """
        SELECT DISTINCT NO_MUNICIPIO 
        FROM vw_main  -- Use o nome correto da sua view (vw_main ou vw_cursos_completo)
        WHERE NO_MUNICIPIO IS NOT NULL
    """

    # --- Lógica de Dependência (Cascata) ---
    if estados_selecionados:
        # Transforma a lista ['SP', 'RJ'] na string "'SP', 'RJ'"
        # Isso permite que o SQL entenda a lista dentro do IN
        lista_uf = "', '".join(estados_selecionados)
        query += f" AND NO_UF IN ('{lista_uf}')"

    query += " ORDER BY NO_MUNICIPIO"

    # Executa
    df = run_query.run_query(query)

    if df.empty:
        return []

    return df['NO_MUNICIPIO'].tolist()