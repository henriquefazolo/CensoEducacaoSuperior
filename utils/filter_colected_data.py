import pandas as pd

# Caminho do arquivo Excel


def obter_coleta_por_ano_excel(nome_da_variavel, caminho, aba):
    """
    Lê a aba específica do Excel do Dicionário e retorna a tupla de coleta (H-W).
    """
    # header=5 porque o cabeçalho real costuma estar na linha 6 do Excel
    df = pd.read_excel(caminho, sheet_name=aba, header=5)

    # Filtra a linha da variável
    linha = df[df['Nome da Variável'] == nome_da_variavel]

    if linha.empty:
        return None

    # Seleciona colunas H (índice 7) até W (índice 22)
    # Nota: No pandas, o slice final é exclusivo, então usamos 23 para ir até 22
    valores = linha.iloc[0, 7:23].values

    return [item.lower() for item in valores]


if __name__ == '__main__':
    # --- Exemplo de Uso ---
    caminho_arquivo = r'C:\Users\henri\PycharmProjects\CensoEducacaoSuperior\microdados\microdados_censo_da_educacao_superior_2024\Anexos\ANEXO I - Dicionário de Dados\dicionário_dados_educação_superior.xlsx'

    aba_desejada = 'cadastro_cursos'  # Verifique se o nome da aba no Excel é exatamente este
    variavel = 'NU_ANO_CENSO'

    resultado = obter_coleta_por_ano_excel(variavel, caminho_arquivo, aba_desejada)
    print(f"Histórico da variável {variavel}: {resultado}")