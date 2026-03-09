import streamlit as st
from modules import run_query


@st.cache_data(ttl=3600)
def get(estados_selecionados=None, municipios_selecionados=None, ies_ids_selecionados=None):
    """
    Retorna lista de Áreas Gerais (ex: Engenharia, Saúde).
    Filtra dinamicamente baseado em Estado, Cidade e Instituição (CO_IES).
    """

    # Base da Query
    query = """
        SELECT DISTINCT NO_CINE_AREA_GERAL 
        FROM vw_main 
        WHERE NO_CINE_AREA_GERAL IS NOT NULL
    """

    # --- CASCATA 1: ESTADOS ---
    if estados_selecionados:
        lista_uf = "', '".join(estados_selecionados)
        query += f" AND NO_UF IN ('{lista_uf}')"

    # --- CASCATA 2: MUNICÍPIOS ---
    if municipios_selecionados:
        lista_mun = "', '".join(municipios_selecionados)
        query += f" AND NO_MUNICIPIO IN ('{lista_mun}')"

    # --- CASCATA 3: IES (Pulo do Gato) ---
    # O filtro de IES vem como lista de números [57, 102], precisamos tratar
    if ies_ids_selecionados:
        # Convertemos números para string para o SQL entender (57 -> "57")
        lista_ies = ",".join(map(str, ies_ids_selecionados))
        query += f" AND CO_IES IN ({lista_ies})"

    query += " ORDER BY NO_CINE_AREA_GERAL"

    # Execução
    df = run_query.run_query(query)

    if df.empty:
        return []

    return df['NO_CINE_AREA_GERAL'].tolist()