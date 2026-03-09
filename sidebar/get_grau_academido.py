import streamlit as st
from modules import run_query  # Ajuste conforme seu import real

# --- MAPA DE TRADUÇÃO DO INEP ---
MAPA_GRAUS = {
    1: "Bacharelado",
    2: "Licenciatura",
    3: "Tecnológico",
    4: "Bacharelado e Licenciatura"
}


@st.cache_data(ttl=3600)
def get(estados_selecionados=None, municipios_selecionados=None, ies_ids_selecionados=None, areas_selecionadas=None):
    """
    Retorna dicionário { 'Nome (Bacharelado)': Código (1) }
    Filtra dinamicamente baseado em toda a cascata anterior.
    """

    # Query Base
    query = """
        SELECT DISTINCT TP_GRAU_ACADEMICO 
        FROM vw_main
        WHERE TP_GRAU_ACADEMICO IS NOT NULL 
    """

    # --- CASCATA DE FILTROS ---

    # 1. Estados
    if estados_selecionados:
        lista_uf = "', '".join(estados_selecionados)
        query += f" AND NO_UF IN ('{lista_uf}')"

    # 2. Municípios
    if municipios_selecionados:
        lista_mun = "', '".join(municipios_selecionados)
        query += f" AND NO_MUNICIPIO IN ('{lista_mun}')"

    # 3. IES (IDs Numéricos)
    if ies_ids_selecionados:
        lista_ies = ",".join(map(str, ies_ids_selecionados))
        query += f" AND CO_IES IN ({lista_ies})"

    # 4. Áreas (Texto) - O Novo Nível da Cascata
    if areas_selecionadas:
        lista_areas = "', '".join(areas_selecionadas)
        query += f" AND NO_CINE_AREA_GERAL IN ('{lista_areas}')"

    query += " ORDER BY TP_GRAU_ACADEMICO"

    # Execução
    df = run_query.run_query(query)

    if df.empty:
        return {}

    # --- TRADUÇÃO (ID -> NOME) ---

    codigos_no_banco = df['TP_GRAU_ACADEMICO'].astype(int).unique()

    opcoes = {}
    for codigo in codigos_no_banco:
        # Usa o mapa para pegar o nome bonito.
        # Se o banco trouxer um código novo não mapeado (ex: 5), ele ignora ou trata.
        nome_exibicao = MAPA_GRAUS.get(codigo)

        if nome_exibicao:
            opcoes[nome_exibicao] = codigo

    return opcoes
