import pandas as pd
import os


def carregar_arquivo_excel(file_name):
    """Carrega um arquivo Excel e retorna um DataFrame."""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        xlsx_file = os.path.join(script_dir, file_name)
        return pd.read_excel(xlsx_file)
    except FileNotFoundError:
        print(f"Erro: Arquivo '{file_name}' não encontrado no diretório do script.")
        exit(1)


def gerar_sql_from_excel(df):
    """
    Gera um script SQL a partir de um DataFrame.
    Calcula campos diretamente no Python antes de montar o SQL.
    """
    # Configurar valores padrão
    valores_padrao = {
        "KARDEX_TIPO_LANCAMENTO": 0,
        "KARDEX_ORIGEM": 5,
        "KARDEX_ORDEM": 1,
        "KARDEX_DATA_HORA": "'01-JAN-2025 00:00:00'",
        "KARDEX_HISTORICO": "'AJUSTE ESTOQUE ETRADE'",
        "PRODUTOS_ID": None,
        "KARDEX_ESTOQUE_ANTERIOR": 0,
        "KARDEX_QUANTIDADE": None,
        "KARDEX_PRECO": 0.0,  # Definido como um valor numérico padrão
    }

    # Garantir que as colunas necessárias existam no DataFrame
    for coluna in ["PRODUTOS_ID", "KARDEX_QUANTIDADE", "KARDEX_ESTOQUE_ANTERIOR", "KARDEX_PRECO"]:
        if coluna not in df.columns:
            df[coluna] = valores_padrao[coluna]

    # Lista para armazenar os comandos SQL
    comandos_sql = []

    # Iterar sobre o DataFrame
    for _, row in df.iterrows():
        # Obter valores das colunas
        produtos_id = row.get("PRODUTOS_ID", None)
        kardex_quantidade = row.get("KARDEX_QUANTIDADE", 0)
        kardex_estoque_anterior = row.get("KARDEX_ESTOQUE_ANTERIOR", 0)
        kardex_preco = row.get("KARDEX_PRECO", 0.0)

        # Ignorar linhas onde a quantidade é menor ou igual a 0
        if pd.isna(kardex_quantidade) or kardex_quantidade <= 0:
            continue

        # Calcular os campos diretamente no Python
        kardex_total = kardex_preco * kardex_quantidade
        kardex_novo_estoque = kardex_estoque_anterior + kardex_quantidade

        # Criar a lista de valores para o SQL
        valores = {
            "KARDEX_TIPO_LANCAMENTO": valores_padrao["KARDEX_TIPO_LANCAMENTO"],
            "KARDEX_ORIGEM": valores_padrao["KARDEX_ORIGEM"],
            "KARDEX_ORDEM": valores_padrao["KARDEX_ORDEM"],
            "KARDEX_DATA_HORA": valores_padrao["KARDEX_DATA_HORA"],
            "KARDEX_HISTORICO": valores_padrao["KARDEX_HISTORICO"],
            "PRODUTOS_ID": int(produtos_id) if not pd.isna(produtos_id) else "NULL",
            "KARDEX_ESTOQUE_ANTERIOR": f"{kardex_estoque_anterior:.5f}",
            "KARDEX_QUANTIDADE": f"{kardex_quantidade:.5f}",
            "KARDEX_PRECO": f"{kardex_preco:.5f}",
            "KARDEX_TOTAL": f"{kardex_total:.5f}",
            "KARDEX_NOVO_ESTOQUE": f"{kardex_novo_estoque:.5f}",
        }

        # Montar o comando SQL para a linha atual
        comando = f"""
        INSERT INTO KARDEX (
            KARDEX_TIPO_LANCAMENTO,
            KARDEX_ORIGEM,
            KARDEX_ORDEM,
            KARDEX_DATA_HORA,
            KARDEX_HISTORICO,
            PRODUTOS_ID,
            KARDEX_ESTOQUE_ANTERIOR,
            KARDEX_QUANTIDADE,
            KARDEX_PRECO,
            KARDEX_TOTAL,
            KARDEX_NOVO_ESTOQUE
        )
        VALUES (
            {valores['KARDEX_TIPO_LANCAMENTO']},
            {valores['KARDEX_ORIGEM']},
            {valores['KARDEX_ORDEM']},
            {valores['KARDEX_DATA_HORA']},
            {valores['KARDEX_HISTORICO']},
            {valores['PRODUTOS_ID']},
            {valores['KARDEX_ESTOQUE_ANTERIOR']},
            {valores['KARDEX_QUANTIDADE']},
            {valores['KARDEX_PRECO']},
            {valores['KARDEX_TOTAL']},
            {valores['KARDEX_NOVO_ESTOQUE']}
        );
        """
        comandos_sql.append(comando.strip())

    # Retornar o script SQL completo
    return "\n\n".join(comandos_sql)


if __name__ == "__main__":
    # Nome do arquivo Excel
    file_name = "kardex.xlsx"

    # Carregar o arquivo Excel
    df = carregar_arquivo_excel(file_name)

    # Gerar o script SQL
    script_sql = gerar_sql_from_excel(df)

    # Salvar o script em um arquivo .sql
    output_file = "script_kardex.sql"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(script_sql)

    print(f"Script SQL gerado e salvo como '{output_file}'.")
