import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from prophet import Prophet
from prophet.plot import plot_plotly

# Importação do seu modelo de dados
from sql_utils.models.course_fact import CourseFact
from sidebar import global_filters

# Configuração da Página
st.set_page_config(page_title="Estimativas Censo Superior", layout="wide")


def get_engine():
    """Retorna a conexão com o banco de dados MySQL."""
    database_url = "mysql+pymysql://root:admin@localhost/censo_superior?charset=utf8mb4"
    return create_engine(
        database_url,
        pool_pre_ping=True,
        echo=False  # Defina como True para ver o SQL no terminal
    )


def fetch_filtered_data(filters):
    """Executa a query no banco aplicando os filtros da sidebar."""
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # 1. Base da Query: Agrupamento por Ano e Soma de Ingressantes
        query = session.query(
            CourseFact.NU_ANO_CENSO.label("Ano"),
            func.sum(CourseFact.QT_ING).label("Ingressantes")
        )

        # 2. Aplicação Dinâmica de Filtros
        query = query.filter(CourseFact.NU_ANO_CENSO.between(filters['ano_inicio'], filters['ano_fim']))

        if filters.get('estados'):
            query = query.filter(CourseFact.CO_UF.in_(filters['estados']))

        if filters.get('municipios'):
            query = query.filter(CourseFact.CO_MUNICIPIO.in_(filters['municipios']))

        if filters.get('co_ies'):
            query = query.filter(CourseFact.CO_IES.in_(filters['co_ies']))

        if filters.get('area_curso'):
            query = query.filter(CourseFact.CO_CINE_AREA_GERAL.in_(filters['area_curso']))

        if filters.get('graus'):
            query = query.filter(CourseFact.TP_GRAU_ACADEMICO.in_(filters['graus']))

        # 3. Finalização da Query
        query = query.group_by(CourseFact.NU_ANO_CENSO).order_by(CourseFact.NU_ANO_CENSO)

        results = query.all()

        # Converte para DataFrame e garante tipos numéricos (resolve o Decimal)
        df = pd.DataFrame(results, columns=["Ano", "Ingressantes"])
        df['Ingressantes'] = df['Ingressantes'].astype(float)

        return df

    except Exception as e:
        st.error(f"Erro ao consultar o banco de dados: {e}")
        return pd.DataFrame()
    finally:
        session.close()


def render_analysis_section(df):
    """Renderiza o gráfico histórico e a predição."""

    if df.empty:
        st.warning("⚠️ Nenhum dado encontrado para os filtros selecionados.")
        return

    # --- ABA 1: HISTÓRICO ---
    st.subheader("📊 Histórico de Ingressantes")

    fig_hist = px.line(
        df, x="Ano", y="Ingressantes",
        markers=True,
        title="Evolução Temporal (Dados Reais)",
        template="plotly_white",
        labels={"Ingressantes": "Qtd. Ingressantes", "Ano": "Ano do Censo"}
    )
    fig_hist.update_traces(line_color='#007BFF', line_width=3)
    st.plotly_chart(fig_hist, use_container_width=True)

    # --- ABA 2: PREDIÇÃO (PROPHET) ---
    st.divider()
    st.subheader("🔮 Predição para os Próximos 5 Anos")

    with st.spinner("Treinando modelo de predição..."):
        try:
            # Preparação (Prophet exige colunas 'ds' e 'y')
            df_p = df.rename(columns={"Ano": "ds", "Ingressantes": "y"})
            df_p['ds'] = pd.to_datetime(df_p['ds'], format='%Y')

            # Modelo
            m = Prophet(yearly_seasonality=True, interval_width=0.90)
            m.fit(df_p)

            # Futuro
            future = m.make_future_dataframe(periods=5, freq='YS')
            forecast = m.predict(future)

            # Plot Interativo
            fig_pred = plot_plotly(m, forecast)
            fig_pred.update_layout(title="Projeção de Crescimento (Prophet)")
            st.plotly_chart(fig_pred, use_container_width=True)

            # Tabela de Resultados Futuros
            st.markdown("### 📋 Valores Previstos")
            previsoes_futuras = forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail(5)
            previsoes_futuras.columns = ['Ano', 'Previsão', 'Mínimo (95%)', 'Máximo (95%)']
            previsoes_futuras['Ano'] = previsoes_futuras['Ano'].dt.year

            st.dataframe(
                previsoes_futuras.style.format({
                    'Previsão': '{:,.0f}',
                    'Mínimo (95%)': '{:,.0f}',
                    'Máximo (95%)': '{:,.0f}'
                }),
                use_container_width=True
            )

        except Exception as e:
            st.error(f"Erro ao gerar predição: {e}")
            st.info("Dica: O modelo Prophet precisa de pelo menos 2 anos de dados históricos.")


# --- EXECUÇÃO ---

# 1. Sidebar e Filtros
filtros = global_filters.render_sidebar()

# 2. Busca de Dados
df_ingressantes = fetch_filtered_data(filtros)

# 3. Renderização Visual
render_analysis_section(df_ingressantes)