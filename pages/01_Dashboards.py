import streamlit as st
from sidebar import global_filters
from charts import (evolucao_matriculas, evolucao_concluintes, evolucao_pcd,
                    evolucao_trancados, distribuicao_etnia, distribuicao_turno, distribuicao_modalidade,
                    distribuicao_sexo)

st.set_page_config(layout="wide", page_title="Dashboard DE&I")

# 1. Sidebar e Título
filtros = global_filters.render_sidebar()
st.title(f"📊 Análise Consolidada: {filtros['ano_inicio']} a {filtros['ano_fim']}")
st.caption("Dados baseados no Censo da Educação Superior")

# --- SEÇÃO 1: EVOLUÇÃO TEMPORAL ---
st.header("Evolução Temporal")
tab_mat, tab_conc, tab_pcd, tab_tranc = st.tabs(["Ativos", "Concluintes", "PCD", "Trancamentos"])

with tab_mat:
    evolucao_matriculas.create_chart(filtros)

with tab_conc:
    evolucao_concluintes.create_chart(filtros)

with tab_pcd:
    evolucao_pcd.create_chart(filtros)

with tab_tranc:
    evolucao_trancados.create_chart(filtros)

st.divider()

# --- SEÇÃO 2: DISTRIBUIÇÃO E PERFIL ---
st.header("Perfil e Distribuição")
tab_etinia, tab_turno, tab_modalidade, tab_sexo = st.tabs(['Distribuição Etnica', 'Distribuição por turno', 'Presencial vs EAD', 'Distribuição por sexo'])

with tab_etinia:
    distribuicao_etnia.create_chart(filtros)

with tab_turno:
    distribuicao_turno.create_chart(filtros)

with tab_modalidade:
    distribuicao_modalidade.create_chart(filtros)

with tab_sexo:
    distribuicao_sexo.create_chart(filtros)
