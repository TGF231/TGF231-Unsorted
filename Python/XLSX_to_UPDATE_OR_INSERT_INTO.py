import pandas as pd
import os
import numpy as np


def carregar_arquivo_excel(file_name):
    """Carrega um arquivo Excel e retorna um DataFrame."""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        xlsx_file = os.path.join(script_dir, file_name)
        return pd.read_excel(xlsx_file)
    except FileNotFoundError:
        print(f"Erro: Arquivo '{file_name}' não encontrado no diretório do script.")
        exit(1)


def inferir_tipo_dado(valor):
    """Infere o tipo de dado de um valor."""
    if pd.isna(valor):
        return 'NULL'
    elif isinstance(valor, (int, np.integer)):
        return 'INTEGER'
    elif isinstance(valor, (float, np.floating)):
        return 'FLOAT'
    elif isinstance(valor, str):
        return 'STRING'
    elif isinstance(valor, bool):
        return 'BOOLEAN'
    else:
        return 'STRING'  # Default para tipos desconhecidos


def formatar_valor_sql(valor, tipo):
    """Formata o valor para o SQL de acordo com o tipo."""
    if tipo == 'NULL':
        return 'NULL'
    elif tipo == 'INTEGER':
        return str(int(valor))
    elif tipo == 'FLOAT':
        return str(float(valor))
    elif tipo == 'STRING':
        return f"'{str(valor).replace("'", "''")}'"
    elif tipo == 'BOOLEAN':
        return '1' if valor else '0'
    else:
        return f"'{str(valor)}'"


def gerar_insert(row, tabela, mapeamento):
    valores = []
    for campo, fonte in mapeamento:
        if isinstance(fonte, str) and fonte.startswith("'") and fonte.endswith("'"):
            val = fonte[1:-1]
            tipo = 'STRING'
        elif isinstance(fonte, str) and fonte in row.index:
            val = row[fonte]
            tipo = inferir_tipo_dado(val)  # inferindo o tipo diretamente aqui
        else:
            val = fonte
            tipo = inferir_tipo_dado(val)
        valores.append(formatar_valor_sql(val, tipo))
    
    nomes_campos = [campo for campo, _ in mapeamento]
    return f"UPDATE OR INSERT INTO {tabela} ({', '.join(nomes_campos)}) VALUES ({', '.join(valores)});"


def salvar_sql(instrucoes_sql, output_file):
    """Salva as instruções SQL em um arquivo .sql."""
    with open(output_file, 'w', encoding='utf-8') as f:
        for instrucao in instrucoes_sql:
            f.write(instrucao + '\n')
    print(f"Instruções SQL geradas e salvas em {output_file}")


if __name__ == "__main__":
    # Configurações
    arquivo_excel = f'C:\\Users\\User\\Desktop\\11.xlsx'
    tabela = 'PESSOAS'
    
    # Mapeamento de campos (formato: [Campo BD, 'texto fixo'] ou [Campo BD, coluna_excel])
    mapeamento = [
        ("PESSOAS_ID", "PESSOAS_ID")
    ]

    # Carregar dados
    df = carregar_arquivo_excel(arquivo_excel)

    # Inferir tipos de dados das colunas do Excel
    tipos_dados = {col: inferir_tipo_dado(df[col].iloc[0]) for col in df.columns}

    # Gerar instruções SQL
    instrucoes_sql = []
    for _, row in df.iterrows():
        instrucoes_sql.append(gerar_insert(row, tabela, mapeamento))

    # Salvar arquivo
    salvar_sql(instrucoes_sql, 'ICMS_ANEL.sql')