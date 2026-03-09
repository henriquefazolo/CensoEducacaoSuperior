import streamlit as st
from modules import run_query


@st.cache_data(ttl=3600)
def get():
    """
    Retorna lista simples de anos disponíveis ordenados.
    Ex: [2018, 2019, 2020...]
    """
    query = "SELECT DISTINCT NU_ANO_CENSO FROM vw_main ORDER BY NU_ANO_CENSO"
    df = run_query.run_query(query)

    if df.empty:
        return []

    return df['NU_ANO_CENSO'].astype(int).tolist()