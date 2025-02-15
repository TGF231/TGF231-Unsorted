import pandas as pd
import os
import numpy as np

# Configuração padrão para valores vazios:
# Defina DEFAULT_EMPTY_VALUE conforme desejado:
#   None  -> SQL: NULL
#   ''    -> SQL: '' (string vazia)
#   0     -> SQL: 0
DEFAULT_EMPTY_VALUE = None  # Altere para '' ou 0 conforme a necessidade

def carregar_arquivo_excel(file_name):
    """Carrega um arquivo Excel e retorna um DataFrame, forçando alguns campos a serem lidos como string."""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        xlsx_file = os.path.join(script_dir, file_name)
        # Converter campos para string, se necessário (para preservar, por exemplo, zeros à esquerda)
        converters = {
            
        }
        return pd.read_excel(xlsx_file, converters=converters)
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

def formatar_valor_sql(valor, tipo=None, empty_value=DEFAULT_EMPTY_VALUE):
    """
    Formata o valor para o SQL de acordo com o tipo.
    
    Se o valor estiver ausente ou for string vazia (após remover espaços),
    utiliza o parâmetro empty_value:
      - None  -> retorna 'NULL'
      - ''    -> retorna "''"
      - 0     -> retorna '0'
    """
    # Verifica se o valor é ausente ou string vazia
    if pd.isna(valor) or (isinstance(valor, str) and valor.strip() == ''):
        if empty_value is None:
            return 'NULL'
        else:
            # Se o campo destino for do tipo STRING, sempre coloca entre aspas
            if tipo is not None and tipo.upper() == 'STRING':
                return "'" + str(empty_value).replace("'", "''") + "'"
            else:
                # Para tipos numéricos ou booleanos, formata conforme o tipo do empty_value
                if isinstance(empty_value, (int, float)):
                    return str(empty_value)
                elif isinstance(empty_value, bool):
                    return '1' if empty_value else '0'
                elif isinstance(empty_value, str):
                    return "'" + empty_value.replace("'", "''") + "'"
                else:
                    return "'" + str(empty_value).replace("'", "''") + "'"
    
    if tipo is None:
        tipo = inferir_tipo_dado(valor)
    tipo = tipo.upper()
    
    if tipo == 'NULL':
        return 'NULL'
    elif tipo == 'INTEGER':
        return str(int(valor))
    elif tipo == 'FLOAT':
        return str(float(valor))
    elif tipo == 'STRING':
        return "'" + str(valor).replace("'", "''") + "'"
    elif tipo == 'BOOLEAN':
        return '1' if valor else '0'
    else:
        return "'" + str(valor).replace("'", "''") + "'"

def gerar_update(row, tabela, mapeamento_set, mapeamento_where):
    """
    Gera uma instrução SQL UPDATE para a linha do DataFrame.
    
    Cada mapeamento é uma tupla no formato:
      (nome_campo_bd, fonte, [tipo_desejado], [empty_value])
      
    Onde:
      - nome_campo_bd: Nome do campo na tabela.
      - fonte: Nome da coluna no DataFrame ou valor fixo (se estiver entre aspas simples).
      - tipo_desejado: (Opcional) Ex.: 'STRING', 'INTEGER', etc.
      - empty_value: (Opcional) Valor a ser utilizado se o campo estiver vazio.
                     Se não informado, utiliza DEFAULT_EMPTY_VALUE.
    """
    set_parts = []
    for item in mapeamento_set:
        if len(item) == 4:
            campo, fonte, tipo, empty_value = item
        elif len(item) == 3:
            campo, fonte, tipo = item
            empty_value = DEFAULT_EMPTY_VALUE
        else:
            campo, fonte = item
            tipo = None
            empty_value = DEFAULT_EMPTY_VALUE

        if isinstance(fonte, str) and fonte.startswith("'") and fonte.endswith("'"):
            # Valor fixo informado diretamente
            val = fonte[1:-1]
            if tipo is None:
                tipo = 'STRING'
        elif isinstance(fonte, str) and fonte in row.index:
            val = row[fonte]
        else:
            val = fonte

        valor_formatado = formatar_valor_sql(val, tipo, empty_value)
        set_parts.append(f"{campo} = {valor_formatado}")

    where_parts = []
    for item in mapeamento_where:
        if len(item) == 4:
            campo, fonte, tipo, empty_value = item
        elif len(item) == 3:
            campo, fonte, tipo = item
            empty_value = DEFAULT_EMPTY_VALUE
        else:
            campo, fonte = item
            tipo = None
            empty_value = DEFAULT_EMPTY_VALUE

        if isinstance(fonte, str) and fonte.startswith("'") and fonte.endswith("'"):
            val = fonte[1:-1]
            if tipo is None:
                tipo = 'STRING'
        elif isinstance(fonte, str) and fonte in row.index:
            val = row[fonte]
        else:
            val = fonte

        valor_formatado = formatar_valor_sql(val, tipo, empty_value)
        where_parts.append(f"{campo} = {valor_formatado}")

    return f"UPDATE {tabela} SET {', '.join(set_parts)} WHERE {' AND '.join(where_parts)};"

def salvar_sql(instrucoes_sql, output_file):
    """Salva as instruções SQL em um arquivo .sql."""
    with open(output_file, 'w', encoding='utf-8') as f:
        for instrucao in instrucoes_sql:
            f.write(instrucao + '\n')
    print(f"Instruções SQL geradas e salvas em {output_file}")

if __name__ == "__main__":
    # Configurações
    arquivo_excel = 'C:\\Users\\User\\Desktop\\MIGRACAO\\distritos.xlsx'
    tabela = 'DISTRITOS'
    
    # Exemplo de mapeamento para a cláusula SET:
    # Caso queira que um campo vazio seja convertido para 0, informe o quarto elemento como 0.
    mapeamento_set = [
        # Mesmo que a coluna seja lida como string, se estiver vazia, será tratada conforme empty_value.
        ("DISTRITO_CEP", "DISTRITO_CEP", "STRING")
    ]
    
    # Mapeamento para a cláusula WHERE (campos de filtro)
    mapeamento_where = [
        ("DISTRITOS_ID", "DISTRITOS_ID", "INTEGER")
    ]
    
    # Carregar dados do Excel
    df = carregar_arquivo_excel(arquivo_excel)
    
    # Gerar instruções SQL UPDATE para cada linha da planilha
    instrucoes_sql = []
    for _, row in df.iterrows():
        instrucoes_sql.append(gerar_update(row, tabela, mapeamento_set, mapeamento_where))
    
    # Salvar as instruções SQL em um arquivo .sql
    salvar_sql(instrucoes_sql, 'DISTRITOS.sql')
