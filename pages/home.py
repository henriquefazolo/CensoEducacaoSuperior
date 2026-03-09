import streamlit as st

st.set_page_config(
    page_title="DE&I Analytics | Home",
    page_icon="🏠",
    layout="wide"
)

# --- Cabeçalho e Introdução ---
st.title("🎓 Inteligência de Dados: Ensino Superior")
st.markdown("### Monitoramento de Diversidade e Inclusão (DE&I)")

st.divider()

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    Bem-vindo ao **Sistema de Apoio à Decisão**. Este painel utiliza microdados do **Censo da Educação Superior (INEP)** para mapear o pipeline de talentos no Brasil.

    **Objetivos do Dashboard:**
    * 📊 **Acompanhar a Evolução:** Analisar séries históricas de ingressantes.
    * 🌍 **Geolocalização:** Identificar polos de formação por região e município.
    * 🤝 **Diversidade:** Monitorar indicadores de Gênero, Raça e PCD.

    👈 **Navegue pela barra lateral** para acessar os Dashboards detalhados.
    """)

with col2:
    st.info("""
    **Dados Técnicos:**
    * **Fonte:** INEP (Censo Ed. Superior)
    * **Atualização:** Anual
    * **Arquitetura:** Python + SQLite + Streamlit
    """)

# --- Botão de Ação Rápida ---
if st.button("Acessar Dashboards Agora 🚀"):
    st.switch_page("pages/01_Dashboards.py")