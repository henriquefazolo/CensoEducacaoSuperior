import plotly.express as px
import pandas as pd
import streamlit as st
from modules import run_query

def create_chart(filtros):
    """
    Gera gráfico de barras empilhadas: Presencial vs EAD.
    Cálculo do EAD por exclusão: QT_MAT - (DIURNO + NOTURNO).
    """

    # --- 1. CONTROLES DE INTERAÇÃO ---
    st.write("### Configurações do Gráfico (Modalidade)")
    col_slider, = st.columns([1])

    with col_slider:
        top_n = st.slider("Top N IES (Volume Total)", 1, 30, 5, key="slider_modalidade_ies")

    # Checkboxes para definir o que entra no gráfico e na ordenação
    col_check, = st.columns([1])

    selecionados = []
    with col_check:
        if st.checkbox("Presencial", value=True, key="chk_presencial_mod"):
            selecionados.append("Presencial")

        if st.checkbox("EAD", value=True, key="chk_ead_mod"):
            selecionados.append("EAD")

    # Validação
    if not selecionados:
        st.info("⚠️ Selecione ao menos uma modalidade para visualizar os dados.")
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

    # Subquery para Top N baseada no total de matrículas (QT_MAT)
    if not filtros.get('co_ies'):
        subquery_top = f"""
            SELECT CO_IES FROM vw_main 
            WHERE {where_clause} GROUP BY CO_IES 
            ORDER BY SUM(QT_MAT) DESC LIMIT {top_n}
        """
        conditions.append(f"CO_IES IN ({subquery_top})")
        where_clause = " AND ".join(conditions)

    # Query com a lógica matemática solicitada
    query = f"""
        SELECT 
            CO_IES, NO_IES, SG_IES,
            SUM(QT_MAT_DIURNO + QT_MAT_NOTURNO) as Presencial,
            SUM(QT_MAT - (QT_MAT_DIURNO + QT_MAT_NOTURNO)) as EAD
        FROM vw_main
        WHERE {where_clause}
        GROUP BY CO_IES, NO_IES, SG_IES
    """

    df = run_query.run_query(query)

    if df is None or df.empty:
        st.warning("⚠️ Nenhum dado encontrado para os filtros selecionados.")
        return

    # --- 3. TRATAMENTO E REORGANIZAÇÃO ---
    df['Nome_Exibicao'] = df.apply(
        lambda x: f"{x['NO_IES']} ({x['SG_IES']})" if x['SG_IES'] else x['NO_IES'], axis=1
    )

    # Reordenação dinâmica baseada nos checkboxes
    df['Total_Ativo'] = df[selecionados].sum(axis=1)
    # Ordenação decrescente para que a maior barra apareça no topo
    ordem_ies = df.sort_values('Total_Ativo', ascending=False)['Nome_Exibicao'].tolist()

    # Melt para formato longo
    df_long = df.melt(
        id_vars=['Nome_Exibicao'],
        value_vars=selecionados,
        var_name='Modalidade',
        value_name='Total_Alunos'
    )

    # --- 4. CONFIGURAÇÃO VISUAL ---
    cores_modalidade = {'Presencial': '#2E86C1', 'EAD': '#8E44AD'}

    fig = px.bar(
        df_long,
        x='Total_Alunos',
        y='Nome_Exibicao',
        color='Modalidade',
        orientation='h',
        color_discrete_map=cores_modalidade,
        category_orders={"Nome_Exibicao": ordem_ies},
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

    # --- 5. RENDERIZAÇÃO ---
    st.plotly_chart(fig, width='stretch')