import openpyxl
import fdb

# Configurações do banco de dados Firebird
db_config = {
    'host': 'localhost',
    'port': 3050,
    'database': r'C:\\Users\\User\\Desktop\\MIGRACAO\\MIGRACAO_FINAL.FDB',
    'user': 'SYSDBA',
    'password': 'masterkey',
}


def ler_arquivo_excel(arquivo):
    workbook = openpyxl.load_workbook(arquivo, data_only=True)
    sheet = workbook.active
    colunas = [cell.value for cell in sheet[1]]
    dados = []

    for row in sheet.iter_rows(min_row=2, values_only=True):
        dados.append(row)

    return colunas, dados


def formatar_valor(valor):
    """Converte valores corretamente para o SQL"""
    if valor is None or valor == '':
        return "NULL"
    elif isinstance(valor, str):
        return f"'{valor.replace('\'', '\'\'')}'"  # Escapa aspas simples
    elif isinstance(valor, (int, float)):
        return str(valor)
    else:
        return f"'{valor}'"


def gerar_script_sql(colunas, dados, tabela):
    scripts = []
    for row in dados:
        colunas_str = ', '.join([f'"{col}"' for col in colunas])
        valores_str = ', '.join([formatar_valor(value) for value in row])

        update_or_insert_script = f"""
        UPDATE OR INSERT INTO {tabela} ({colunas_str})
        VALUES ({valores_str});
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
arquivo_excel = r'C:\\Users\\User\\Desktop\\11.xlsx'
tabela = 'PESSOAS'

# Ler o arquivo e obter as colunas e os dados
colunas, dados = ler_arquivo_excel(arquivo_excel)

# Gerar o script SQL
scripts_sql = gerar_script_sql(colunas, dados, tabela)

# Executar o script no banco de dados
executar_script_sql(scripts_sql, db_config)
