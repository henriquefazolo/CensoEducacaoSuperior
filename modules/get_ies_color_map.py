import plotly.express as px


def get_ies_color_map(df, coluna_id='Nome_Exibicao'):
    """
    Cria um mapeamento fixo de cores para cada IES presente no DataFrame.
    """
    # 1. Pegamos a lista única de IES e ordenamos (essencial para ser determinístico)
    ies_unicas = sorted(df[coluna_id].unique())

    # 2. Escolhemos uma paleta de cores robusta
    paleta = px.colors.qualitative.Prism + px.colors.qualitative.Safe

    # 3. Criamos o mapa: { 'USP (57)': '#color1', 'UFPR (102)': '#color2' }
    color_map = {}
    for i, nome in enumerate(ies_unicas):
        # O operador % garante que se tivermos mais IES que cores, a paleta recomeça
        color_map[nome] = paleta[i % len(paleta)]

    return color_map