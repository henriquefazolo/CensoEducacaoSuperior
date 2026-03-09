import streamlit as st
# Importação relativa (ponto significa "desta mesma pasta")
from . import get_anos, get_estados, get_cities, get_cine_area_geral, get_grau_academido, get_ies


def render_sidebar():
    """
    Constrói a Sidebar visualmente consumindo os micro-serviços de dados.
    Retorna um dicionário com os filtros aplicados.
    """
    st.sidebar.header("🎛️ Filtros Globais")

    # --- 1. FILTRO DE ANO ---
    lista_anos = get_anos.get()

    if not lista_anos:
        st.sidebar.error("⚠️ Banco de dados vazio (Anos).")
        st.stop()

    min_ano, max_ano = min(lista_anos), max(lista_anos)

    intervalo_anos = st.sidebar.slider(
        "📅 Ano do Censo",
        min_value=min_ano,
        max_value=max_ano,
        value=(max_ano-4, max_ano),
        step=1,

    )

    st.sidebar.divider()

    # --- 2. FILTRO DE ESTADO ---
    lista_ufs = get_estados.get()

    if not lista_ufs:
        st.sidebar.warning("⚠️ Nenhuma UF encontrada.")
        selected_ufs = []
    else:
        selected_ufs = st.sidebar.multiselect(
            "📍 Estado (UF)",
            options=lista_ufs,
            placeholder="Todos os estados",
            default='Paraná'
        )

    # --- 2. FILTRO DE MUNICÍPIO (O Filho) ---
    # AQUI ESTÁ O SEGREDO: Passamos a escolha de cima para a função de baixo
    lista_cidades = get_cities.get(estados_selecionados=selected_ufs)

    # Se o usuário não escolheu estado, a lista de cidades será gigante.
    # É bom avisar ou deixar opcional.
    help_msg = "Filtre por Estado para ver menos opções" if not selected_ufs else ""

    selected_cities = st.sidebar.multiselect(
        "🏙️ Município",
        options=lista_cidades,
        placeholder="Todas as cidades",
        help=help_msg,
        default='Londrina'
    )

    # 3. INSTITUIÇÕES (Cascata!) 🚀
    # Passamos os estados escolhidos para filtrar as faculdades
    dict_ies = get_ies.get(
        estados_selecionados=selected_ufs,
        municipios_selecionados=selected_cities
    )

    # Se tiver muita opção (ex: Brasil todo), avisa o usuário
    help_text = "Digite para buscar"
    if not selected_ufs:
        help_text += " (Filtre por Estado para reduzir a lista)"

    nomes_ies = list(dict_ies.keys())

    selected_ies_names = st.sidebar.multiselect(
        "🏛️ Instituição (IES)",
        options=nomes_ies,
        placeholder="Todas as instituições",
        help=help_text,

    )

    # Traduz Nomes -> IDs
    selected_ies_ids = [dict_ies[nome] for nome in selected_ies_names]
    # 4. ÁREA GERAL (Depende de Estado + Município + IES)
    # <--- AQUI ESTÁ A NOVA LÓGICA
    lista_areas = get_cine_area_geral.get(
        estados_selecionados=selected_ufs,
        municipios_selecionados=selected_cities,
        ies_ids_selecionados=selected_ies_ids  # Passamos os IDs numéricos
    )

    selected_areas = st.sidebar.multiselect(
        "📚 Área de Conhecimento",
        options=lista_areas,
        placeholder="Todas as áreas",
        default='Computação e Tecnologias da Informação e Comunicação (TIC)'
    )

    # 5. GRAU ACADÊMICO (A Nova Conexão) 🔗
    # Recebe tudo que veio antes, inclusive as Áreas
    dict_graus = get_grau_academido.get(
        estados_selecionados=selected_ufs,
        municipios_selecionados=selected_cities,
        ies_ids_selecionados=selected_ies_ids,
        areas_selecionadas=selected_areas  # <--- Passando a escolha de área
    )

    nomes_graus = list(dict_graus.keys())

    # Multiselect visual
    selected_graus_names = st.sidebar.multiselect(
        "🎓 Grau Acadêmico",
        options=nomes_graus,
        placeholder="Todos os graus"
    )

    # Traduz Nome -> ID para retornar
    selected_graus_ids = [dict_graus[nome] for nome in selected_graus_names]


    # ---  RETORNO DOS FILTROS ---
    return {
        'ano_inicio': intervalo_anos[0],
        'ano_fim': intervalo_anos[1],
        'estados': selected_ufs,  # Retorna lista vazia [] se o user não selecionar nada
        'municipios': selected_cities,
        'area_curso': selected_areas,
        'graus': selected_graus_ids,
        'co_ies': selected_ies_ids
        # Aqui vai a lista de números: [1, 3]
    }