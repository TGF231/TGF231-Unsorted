import openpyxl
import fdb

# Configurações do banco de dados Firebird
db_config = {
    'host': 'localhost',
    'port': 3050,
    'database': r'C:\\Users\\User\\Desktop\\MR - Copia.FDB',
    'user': 'SYSDBA',
    'password': 'masterkey',
}


def ler_arquivo_excel(arquivo):
    workbook = openpyxl.load_workbook(arquivo)
    sheet = workbook.active
    # Primeira linha como nomes das colunas
    colunas = [cell.value for cell in sheet[1]]
    dados = []

    # Ignora a primeira linha (cabeçalho)
    for row in sheet.iter_rows(min_row=2, values_only=True):
        dados.append(row)

    return colunas, dados


def gerar_script_sql(colunas, dados, tabela, chave_primaria):
    scripts = []
    for row in dados:
        colunas_str = ', '.join([f'"{col}"' for col in colunas])
        valores_str = ', '.join(
            [f"'{str(value).replace('\'', '\'\'')}'" for value in row])

        # Criação do comando UPDATE OR INSERT INTO
        update_or_insert_script = f"""
        UPDATE OR INSERT INTO {tabela} ({colunas_str})
        VALUES ({valores_str})
        MATCHING ({chave_primaria});
        """

        scripts.append(update_or_insert_script)

    return scripts


def executar_script_sql(scripts, db_config):
    try:
        con = fdb.connect(**db_config)
        cur = con.cursor()

        for script in scripts:
            cur.execute(script)

        con.commit()
    except Exception as e:
        print(f"Erro ao executar o script: {e}")
    finally:
        cur.close()
        con.close()


# Caminho para o arquivo Excel
arquivo_excel = 'seu_arquivo.xlsx'
tabela = 'nome_da_tabela'
chave_primaria = 'chave_primaria'  # Substitua com a coluna da chave primária

# Ler o arquivo e obter as colunas e os dados
colunas, dados = ler_arquivo_excel(arquivo_excel)

# Gerar o script SQL
scripts_sql = gerar_script_sql(colunas, dados, tabela, chave_primaria)

# Executar o script no banco de dados
executar_script_sql(scripts_sql, db_config)
