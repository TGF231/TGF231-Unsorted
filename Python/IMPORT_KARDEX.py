import pandas as pd

# Função para gerar o SQL com valores padrão e condicional
def gerar_sql_from_excel(arquivo_excel, tabela="KARDEX"):
    # Ler o arquivo Excel
    df = pd.read_excel(arquivo_excel)
    
    # Configurar valores padrão
    valores_padrao = {
        "KARDEX_TIPO_LANCAMENTO": 0,
        "KARDEX_ORIGEM": 5,
        "KARDEX_ORDEM": 1,
        "KARDEX_DATA_HORA": "'01-JAN-2025 00:00:00'",
        "KARDEX_HISTORICO": "'IMPORTAÇÃO DE ESTOQUE E-TRADE'",
        "PRODUTOS_ID": None,  # Deve vir do Excel
        "KARDEX_ESTOQUE_ANTERIOR": "PR.PRODUTO_ESTOQUE_DISPONIVEL",
        "KARDEX_QUANTIDADE": None,  # Deve vir do Excel
        "KARDEX_PRECO": "(SELECT )",
        "KARDEX_TOTAL": "(KARDEX_PRECO * KARDEX_QUANTIDADE)",
        "KARDEX_NOVO_ESTOQUE": "(KARDEX_ESTOQUE_ANTERIOR + KARDEX_QUANTIDADE)"
    }
    
    # Garantir que as colunas necessárias existam no DataFrame
    for coluna in ["PRODUTOS_ID", "KARDEX_QUANTIDADE"]:
        if coluna not in df.columns:
            df[coluna] = None  # Adicionar coluna vazia se não estiver no Excel
    
    # Gerar os comandos SQL
    comandos_sql = []
    for _, row in df.iterrows():
        # Pular linhas onde KARDEX_QUANTIDADE é 0
        if row.get("KARDEX_QUANTIDADE", 0) == 0:
            continue
        
        valores = []
        for coluna, valor_padrao in valores_padrao.items():
            # Usar valor do Excel ou padrão
            valor = row[coluna] if coluna in df.columns and pd.notna(row[coluna]) else valor_padrao
            valores.append(str(valor) if valor is not None else "NULL")
        
        # Montar o comando SQL
        comando = f"""
        INSERT INTO {tabela} (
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
        VALUES ({', '.join(valores)});
        """
        comandos_sql.append(comando.strip())
    
    # Retornar o script SQL completo
    return "\n\n".join(comandos_sql)


# Caminho do arquivo Excel
arquivo_excel = "dados.xlsx"

# Gerar o script SQL
script_sql = gerar_sql_from_excel(arquivo_excel)

# Salvar em um arquivo .sql
with open("script_kardex.sql", "w", encoding="utf-8") as f:
    f.write(script_sql)

print("Script SQL gerado e salvo como 'script_kardex.sql'.")
