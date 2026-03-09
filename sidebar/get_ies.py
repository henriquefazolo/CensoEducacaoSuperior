import streamlit as st
import pandas as pd
from modules import run_query

@st.cache_data(ttl=3600)
def get(estados_selecionados=None, municipios_selecionados=None):
    """
    Retorna dicionário { 'Nome Mais Recente (Sigla)': CO_IES }
    Filtra por Estado E/OU Município se fornecidos.
    """

    # 1. Base da Query
    query = """
        SELECT 
            CO_IES, 
            NO_IES, 
            SG_IES, 
            NU_ANO_CENSO,
            NO_UF
        FROM vw_main
        WHERE NO_IES IS NOT NULL
    """

    # 2. Filtro de Estado (Opcional)
    if estados_selecionados:
        # Transforma ['SP', 'RJ'] em "'SP', 'RJ'"
        lista_uf = "', '".join(estados_selecionados)
        query += f" AND NO_UF IN ('{lista_uf}')"

    # 3. Filtro de Município (Novo - Opcional)
    if municipios_selecionados:
        # Transforma ['Londrina', 'Maringá'] em "'Londrina', 'Maringá'"
        lista_mun = "', '".join(municipios_selecionados)
        query += f" AND NO_MUNICIPIO IN ('{lista_mun}')"

    # 4. Execução
    df = run_query.run_query(query)

    if df.empty:
        return {}

    # --- PÓS-PROCESSAMENTO (PANDAS) ---

    # Ordena por ano decrescente para garantir que o 'first' seja o mais recente
    df = df.sort_values(by='NU_ANO_CENSO', ascending=False)

    # Remove duplicatas de CO_IES, mantendo o nome mais atual
    df_unicas = df.drop_duplicates(subset='CO_IES', keep='first')

    # Ordena alfabeticamente para a lista do usuário
    df_unicas = df_unicas.sort_values(by='NO_IES')

    # Monta o dicionário
    opcoes = {}
    for _, row in df_unicas.iterrows():
        sigla = f"({row['SG_IES']})" if row['SG_IES'] else ""
        label = f"{row['NO_IES']} {sigla}".strip()
        opcoes[label] = row['CO_IES']

    return opcoes