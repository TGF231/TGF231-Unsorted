import pandas as pd
import os

def filepath(file_name):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    xls_file = file_path = os.path.join(script_dir, file_name)
    global df  # Declare df as global so it can be accessed outside this function
    df = pd.read_excel(xls_file)
    
filepath('2.xlsx')

# Definição dos campos e da tabela
tabela = 'UNIDADES'
campos = [
    "UNIDADES_ID"
    ,"UNIDADE_NOME"
    ,"UNIDADE_SIGLA"
    ,"UNIDADE_FRACIONARIA"
    ,"MODIFICADO"
    ,"UNIDADE_INATIVO"
    ,"UNIDADE_BASE_ID"
    ,"UNIDADE_TRIBUTAVEL_ID"
    ,"UNIDADE_CONVERSAO"
    ,"FATOR_CONVERSAO"

]

# Função para gerar a instrução INSERT INTO
def gerar_insert(row):
    valores = []
    for val in row:
        if pd.isna(val) or val == 'null':
            valores.append('NULL')
        elif isinstance(val, str) and ('-' in val or ':' in val):
            valores.append(f"'{val}'")
        elif isinstance(val, str):
            valores.append(f"'{val}'")
        else:
            valores.append(str(val))
    valores_str = ", ".join(valores)
    return f"INSERT INTO {tabela} ({', '.join(campos)}) VALUES ({valores_str});"

# Gerar instruções INSERT INTO para cada linha do DataFrame
instrucoes_sql = df.apply(gerar_insert, axis=1)

# Salvar as instruções em um arquivo .sql
with open('instrucoes.sql', 'w', encoding='utf-8') as f:
    for instrucao in instrucoes_sql:
        f.write(instrucao + '\n')

print("Instruções SQL geradas e salvas em instrucoes.sql")
