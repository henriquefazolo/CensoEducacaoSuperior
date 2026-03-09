import plotly.express as px
import pandas as pd
import streamlit as st
from modules import run_query


def create_chart(filtros):
    """
    Gera gráfico de barras empilhadas que se reordena dinamicamente
    conforme as etnias selecionadas.
    """

    # --- 1. CONTROLES DE INTERAÇÃO ---
    col1, = st.columns([1])

    with col1:
        top_n = st.slider("Top N IES", 1, 30, 5, key="slider_etnia_ies")

        # Este seletor permite "desabilitar" etnias e forçar a reorganização do gráfico
        etnias_disponiveis = {
            'Branca': 'QT_MAT_BRANCA',
            'Preta': 'QT_MAT_PRETA',
            'Parda': 'QT_MAT_PARDA',
            'Amarela': 'QT_MAT_AMARELA',
            'Indígena': 'QT_MAT_INDIGENA',
            'Não Declarada': 'QT_MAT_CORND'
        }

        selecionadas = st.multiselect(
            "Filtrar e Reordenar por Etnias:",
            options=list(etnias_disponiveis.keys()),
            default=list(etnias_disponiveis.keys()),
            help="O gráfico será reordenado com base na soma apenas das etnias selecionadas aqui."
        )

    if not selecionadas:
        st.info("Selecione pelo menos uma etnia para visualizar o gráfico.")
        return

    # --- 2. CONSTRUÇÃO DA QUERY ---
    conditions = [f"NU_ANO_CENSO BETWEEN {filtros['ano_inicio']} AND {filtros['ano_fim']}"]

    if filtros.get('estados'):
        lista = "', '".join(filtros['estados'])
        conditions.append(f"NO_UF IN ('{lista}')")
    if filtros.get('municipios'):
        lista = "', '".join(filtros['municipios'])
        conditions.append(f"NO_MUNICIPIO IN ('{lista}')")
    if filtros.get('co_ies'):
        lista = ",".join(map(str, filtros['co_ies']))
        conditions.append(f"CO_IES IN ({lista})")
    if filtros.get('area_curso'):
        lista = "', '".join(filtros['area_curso'])
        conditions.append(f"NO_CINE_AREA_GERAL IN ('{lista}')")
    if filtros.get('graus'):
        lista = ",".join(map(str, filtros['graus']))
        conditions.append(f"TP_GRAU_ACADEMICO IN ({lista})")

    where_clause = " AND ".join(conditions)

    # Ranking baseado no critério do Slider
    if not filtros.get('co_ies'):
        subquery_top = f"""
            SELECT CO_IES FROM vw_main 
            WHERE {where_clause} GROUP BY CO_IES 
            ORDER BY SUM(QT_MAT) DESC LIMIT {top_n}
        """
        conditions.append(f"CO_IES IN ({subquery_top})")
        where_clause = " AND ".join(conditions)

    query = f"""
        SELECT 
            CO_IES, NO_IES, SG_IES,
            SUM(QT_MAT_BRANCA) as Branca,
            SUM(QT_MAT_PRETA) as Preta,
            SUM(QT_MAT_PARDA) as Parda,
            SUM(QT_MAT_AMARELA) as Amarela,
            SUM(QT_MAT_INDIGENA) as Indígena,
            SUM(QT_MAT_CORND) as 'Não Declarada'
        FROM vw_main
        WHERE {where_clause}
        GROUP BY CO_IES, NO_IES, SG_IES
    """

    df = run_query.run_query(query)

    if df is None or df.empty:
        st.warning("⚠️ Nenhum dado encontrado.")
        return

    # --- 3. TRATAMENTO E REORGANIZAÇÃO DINÂMICA ---
    df['Nome_Exibicao'] = df.apply(
        lambda x: f"{x['NO_IES']} ({x['SG_IES']})" if x['SG_IES'] else x['NO_IES'], axis=1
    )

    # REORGANIZAÇÃO: Calculamos o total apenas das etnias que estão "habilitadas" no seletor
    df['Total_Ativo'] = df[selecionadas].sum(axis=1)

    # Criamos a ordem das barras baseada no Total Ativo (quem tem mais do que sobrou fica no topo)
    ordem_ies = df.sort_values('Total_Ativo', ascending=False)['Nome_Exibicao'].tolist()

    # Transforma para formato longo apenas com o que foi selecionado
    df_long = df.melt(
        id_vars=['Nome_Exibicao'],
        value_vars=selecionadas,
        var_name='Cor/Raça',
        value_name='Total_Alunos'
    )

    # --- 4. CONFIGURAÇÃO DO GRÁFICO ---
    cores_etnia = {
        'Branca': '#E5E5E5', 'Preta': '#333333', 'Parda': '#A67C52',
        'Amarela': '#F2C94C', 'Indígena': '#EB5757', 'Não Declarada': '#828282'
    }

    fig = px.bar(
        df_long,
        x='Total_Alunos',
        y='Nome_Exibicao',
        color='Cor/Raça',
        orientation='h',
        color_discrete_map=cores_etnia,
        category_orders={"Nome_Exibicao": ordem_ies},  # Aplica a reordenação viva
        labels={'Total_Alunos': 'Qtd. Alunos', 'Nome_Exibicao': 'Instituição'},
        text_auto='.2s'
    )

    fig.update_layout(
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=10, r=10, t=80, b=10),
        height=400 + (len(df['Nome_Exibicao'].unique()) * 30),
        hovermode="y unified",
        barmode='stack'
    )

    st.plotly_chart(fig, width='stretch')