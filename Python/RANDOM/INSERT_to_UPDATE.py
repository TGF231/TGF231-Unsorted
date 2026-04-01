import os
import pyperclip
from datetime import datetime

# Função para ler o conteúdo do arquivo input.txt
def read_insert_statement(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        insert_sql = file.read().strip()
    return insert_sql

# Função para converter INSERT INTO em UPDATE
def convert_insert_to_update(insert_sql, primary_key):
    # Removendo o início da instrução INSERT INTO
    values_start_index = insert_sql.find("VALUES") + len("VALUES")
    values_part = insert_sql[values_start_index:].strip()

    # Removendo parênteses externos e separando os valores
    values_part = values_part[1:-1].strip()
    values_list = values_part.split(',')

    # Montando a instrução UPDATE
    table_name = "SAIDASITENS"
    update_sql = f"UPDATE {table_name} SET "

    # Recuperando os campos da instrução original
    fields_part = insert_sql[insert_sql.find("(") + 1:insert_sql.find(")")]
    fields_list = fields_part.split(',')

    # Construindo a parte SET do UPDATE, excluindo a chave primária
    set_clauses = []
    primary_key_value = None
    for idx, field in enumerate(fields_list):
        field = field.strip()
        value = values_list[idx].strip()
        if field == primary_key:
            primary_key_value = value
        else:
            set_clauses.append(f"{field} = {value}")

    update_sql += ", ".join(set_clauses)

    # Adicionando a condição WHERE usando a chave primária
    update_sql += f" WHERE {primary_key} = {primary_key_value};"

    return update_sql

# Função para salvar o output em um arquivo e retornar o nome do arquivo
def save_to_file(output_sql, directory):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(directory, f"INSERT_to_UPDATE_output_{timestamp}.txt")
    
    with open(output_file, 'w', encoding='utf-8') as file:
        file.write(output_sql)
    
    return output_file

# Função para copiar o output para a área de transferência
def copy_to_clipboard(output_sql):
    pyperclip.copy(output_sql)
    print("Output copiado para a área de transferência.")

# Função principal
def main():
    # Obtendo o caminho absoluto do diretório onde o script está localizado
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_file = os.path.join(script_dir, "input.txt")
    
    # Verificando se o arquivo de entrada existe
    if not os.path.exists(input_file):
        print(f"Arquivo de entrada '{input_file}' não encontrado.")
        return
    
    # Lendo a instrução INSERT INTO do arquivo
    insert_sql = read_insert_statement(input_file)
    
    # Definindo a chave primária
    primary_key = "SAIDASITENS_ID"
    
    # Convertendo INSERT INTO para UPDATE
    update_sql = convert_insert_to_update(insert_sql, primary_key)
    
    # Salvando o output em um arquivo na mesma pasta do script
    output_file = save_to_file(update_sql, script_dir)
    print(f"Output salvo em '{output_file}'")
    
    # Copiando o output para a área de transferência
    copy_to_clipboard(update_sql)

if __name__ == "__main__":
    main()
