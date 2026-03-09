import streamlit as st

# Configuração das Páginas
# st.Page(caminho_do_arquivo, titulo_na_sidebar, icone)
st.set_page_config(page_title="Gerenciador DE&I", page_icon="🌍")

# Página 1: Sua Home (Crie um arquivo views/home.py com o conteúdo da capa)
pg_home = st.Page("pages/home.py", title="Home", icon="🏠", default=True)

pg_estimativas = st.Page('pages/50_Teste_de_Estimativas.py', title='Estivativas')

# Página 2: Seus Dashboards (Aquele que já existe em pages/)
pg_dash = st.Page("pages/01_Dashboards.py", title="Analytics", icon="📊")

# Navegação
pg = st.navigation([pg_home, pg_dash, pg_estimativas])


# Executa a navegação
pg.run()