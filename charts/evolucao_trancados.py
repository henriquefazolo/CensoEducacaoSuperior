import plotly.express as px
import pandas as pd
import streamlit as st
from modules import run_query, get_ies_color_map


def create_chart(filtros):
    """
    Gera gráfico de evolução de Trancamentos com uma linha de Total Geral.
    """

    # --- 1. CONTROLE ITERATIVO ---
    top_n = st.slider(
        "Filtrar Top N Instituições",
        1, 30, 5, key="slider_evolucao_trancados"
    )

    # --- 2. CONSTRUÇÃO DA QUERY (Mesma lógica anterior) ---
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

    if not filtros.get('co_ies'):
        subquery_top = f"""
            SELECT CO_IES FROM vw_main 
            WHERE {where_clause} GROUP BY CO_IES 
            ORDER BY SUM(QT_SIT_TRANCADA) DESC LIMIT {top_n}
        """
        conditions.append(f"CO_IES IN ({subquery_top})")
        where_clause = " AND ".join(conditions)

    query = f"""
        SELECT 
            NU_ANO_CENSO, CO_IES, NO_IES, SG_IES,
            SUM(QT_SIT_TRANCADA) as Total_Trancados
        FROM vw_main
        WHERE {where_clause}
        GROUP BY NU_ANO_CENSO, CO_IES, NO_IES, SG_IES
        ORDER BY NU_ANO_CENSO
    """

    df = run_query.run_query(query)

    if df is None or df.empty:
        st.warning("⚠️ Nenhum dado encontrado.")
        return

    # --- 3. TRATAMENTO DE NOMES (MDM) ---
    df_nomes = df.sort_values('NU_ANO_CENSO', ascending=False).drop_duplicates('CO_IES')
    df_nomes['Legenda'] = df_nomes.apply(
        lambda x: f"{x['NO_IES']} ({x['SG_IES']})" if x['SG_IES'] else x['NO_IES'], axis=1
    )
    mapa_nomes = dict(zip(df_nomes['CO_IES'], df_nomes['Legenda']))
    df['Nome_Exibicao'] = df['CO_IES'].map(mapa_nomes)

    # --- 4. CÁLCULO DO TOTALIZADO POR ANO ---
    # Criamos um DataFrame extra com a soma de todas as IES do gráfico por ano
    df_total_ano = df.groupby('NU_ANO_CENSO')['Total_Trancados'].sum().reset_index()
    df_total_ano['Nome_Exibicao'] = 'TOTAL (Top N)'

    # --- 5. CONFIGURAÇÃO DO GRÁFICO ---
    mapa_cores_fixo = get_ies_color_map.get_ies_color_map(df)

    # Criamos o gráfico base com as IES
    fig = px.line(
        df, x='NU_ANO_CENSO', y='Total_Trancados', color='Nome_Exibicao',
        line_group='CO_IES', markers=True, color_discrete_map=mapa_cores_fixo,
        labels={'NU_ANO_CENSO': 'Ano', 'Total_Trancados': 'Trancamentos'}
    )

    # Adicionamos a linha de TOTALIZADO separadamente para customizar o estilo
    fig.add_scatter(
        x=df_total_ano['NU_ANO_CENSO'],
        y=df_total_ano['Total_Trancados'],
        name='TOTALIZADO',
        mode='lines+markers+text',
        text=df_total_ano['Total_Trancados'],  # Adiciona o número no gráfico
        textposition="top center",
        line=dict(color='red', width=2, dash='dash'),  # Linha preta tracejada
        marker=dict(size=10, symbol='circle')
    )

    # --- 6. AJUSTES DE LAYOUT ---
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="v", yanchor="top", y=1, xanchor="left", x=1.02, font=dict(size=10)),
        margin=dict(r=150, l=10, t=50, b=10),
        hovermode="x unified",
        height=600  # Aumentei um pouco para caber os rótulos de texto
    )

    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, width='stretch')