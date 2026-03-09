import streamlit as st
from modules import run_query


@st.cache_data(ttl=3600)
def get():
    """
    Retorna lista de UFs ordenadas alfabeticamente.
    Ex: ['AC', 'AL', 'AM', ... 'SP']
    """
    # Remove nulos com WHERE
    query = "SELECT DISTINCT NO_UF FROM vw_main WHERE NO_UF IS NOT NULL ORDER BY NO_UF"
    df = run_query.run_query(query)

    if df.empty:
        return []

    return df['NO_UF'].tolist()