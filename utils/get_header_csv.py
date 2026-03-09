import pandas as pd


def ler_header_csv(caminho_arquivo, separador=';', encoding='latin1', linha_header=0):
    """
    Retorna uma lista com os nomes das colunas (header) de um arquivo CSV.

    Parâmetros:
      - caminho_arquivo: Path do arquivo.
      - separador: Caracter separador (padrão ';' para dados do INEP).
      - encoding: Codificação do arquivo (padrão 'latin1' para dados do INEP).
      - linha_header: Índice da linha onde está o cabeçalho (0 é a primeira linha).
    """
    try:
        # nrows=0 lê apenas o cabeçalho, economizando muita memória
        df = pd.read_csv(
            caminho_arquivo,
            sep=separador,
            encoding=encoding,
            header=linha_header,
            nrows=0
        )
        return df.columns.tolist()

    except Exception as e:
        return f"Erro ao ler o arquivo: {e}"


if __name__ == '__main__':
    # --- Exemplos de Uso ---

    # 1. Para os MICRODADOS (arquivos de dados reais)
    # O cabeçalho é a primeira linha (0) e o separador é ';'
    path_microdados = r'C:\Users\henri\PycharmProjects\CensoEducacaoSuperior\microdados\microdados_censo_da_educacao_superior_2024\dados\MICRODADOS_ED_SUP_IES_2024.CSV'
    header_microdados = ler_header_csv(path_microdados)
    print("Header Microdados:", header_microdados)
