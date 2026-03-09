import plotly.express as px
import pandas as pd
import streamlit as st
from modules import run_query, get_ies_color_map


def create_chart(filtros):
    """
    Gera gráfico de evolução de Alunos PCD com controle de Top N via Slider.
    """

    # --- 1. CONTROLE ITERATIVO ---
    top_n = st.slider(
        "Filtrar Top N Instituições (por volume PCD)",
        min_value=1,
        max_value=30,
        value=5,
        step=1,
        key="slider_evolucao_pcd"
    )

    # --- 2. CONSTRUÇÃO DA QUERY ---
    conditions = [f"NU_ANO_CENSO BETWEEN {filtros['ano_inicio']} AND {filtros['ano_fim']}"]

    # Aplicando Filtros Globais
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

    # Lógica de Top N focada em PCD (QT_MAT_DEFICIENTE)
    if not filtros.get('co_ies'):
        subquery_top = f"""
            SELECT CO_IES 
            FROM vw_main 
            WHERE {where_clause} 
            GROUP BY CO_IES 
            ORDER BY SUM(QT_MAT_DEFICIENTE) DESC 
            LIMIT {top_n}
        """
        conditions.append(f"CO_IES IN ({subquery_top})")
        where_clause = " AND ".join(conditions)

    # Query Final (Métrica: QT_MAT_DEFICIENTE)
    query = f"""
        SELECT 
            NU_ANO_CENSO, CO_IES, NO_IES, SG_IES,
            SUM(QT_MAT_DEFICIENTE) as Total_PCD
        FROM vw_main
        WHERE {where_clause}
        GROUP BY NU_ANO_CENSO, CO_IES, NO_IES, SG_IES
        ORDER BY NU_ANO_CENSO
    """
    print(query)
    df = run_query.run_query(query)

    if df is None or df.empty:
        st.warning("⚠️ Nenhum dado de alunos PCD encontrado para os filtros selecionados")
        return

    # --- 3. TRATAMENTO DE NOMES (MDM) ---
    df_nomes = df.sort_values('NU_ANO_CENSO', ascending=False).drop_duplicates('CO_IES')
    df_nomes['Legenda'] = df_nomes.apply(
        lambda x: f"{x['NO_IES']} ({x['SG_IES']})" if x['SG_IES'] else x['NO_IES'], axis=1
    )
    mapa_nomes = dict(zip(df_nomes['CO_IES'], df_nomes['Legenda']))
    df['Nome_Exibicao'] = df['CO_IES'].map(mapa_nomes)

    df_total_ano = df.groupby('NU_ANO_CENSO')['Total_PCD'].sum().reset_index()
    df_total_ano['Nome_Exibicao'] = 'TOTAL (Top N)'

    # --- 4. CONFIGURAÇÃO DO GRÁFICO ---
    # Usamos o mapa de cores centralizado para manter a consistência da IES
    mapa_cores_fixo = get_ies_color_map.get_ies_color_map(df)

    fig = px.line(
        df,
        x='NU_ANO_CENSO',
        y='Total_PCD',
        color='Nome_Exibicao',
        line_group='CO_IES',
        markers=True,
        color_discrete_map=mapa_cores_fixo,
        labels={
            'NU_ANO_CENSO': 'Ano',
            'Total_PCD': 'Alunos PCD',
            'Nome_Exibicao': 'Instituição'
        }
    )
    fig.add_scatter(
        x=df_total_ano['NU_ANO_CENSO'],
        y=df_total_ano['Total_PCD'],
        name='TOTALIZADO',
        mode='lines+markers+text',
        text=df_total_ano['Total_PCD'],  # Adiciona o número no gráfico
        textposition="top center",
        line=dict(color='red', width=2, dash='dash'),  # Linha preta tracejada
        marker=dict(size=10, symbol='circle')
    )
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02, font=dict(size=10)),
        margin=dict(r=150, l=10, t=10, b=10),
        hovermode="x unified",
        height=500
    )

    fig.update_xaxes(dtick=1)

    # --- 5. RENDERIZAÇÃO ---
    st.plotly_chart(fig, width='stretch')