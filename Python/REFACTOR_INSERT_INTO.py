import re
import pyperclip
import os
from datetime import datetime

def read_file(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        return file.read()

def extract_insert_data(sql_text):
    # Ajuste no regex para permitir espaços e quebras de linha entre colunas e valores
    pattern = re.compile(r"INSERT INTO SAIDASITENS\s*\((.*?)\)\s*VALUES\s*\((.*?)\);", re.DOTALL | re.IGNORECASE)
    matches = pattern.findall(sql_text)
    
    if not matches:
        print("Nenhuma correspondência encontrada pelo regex.")
    else:
        print(f"{len(matches)} correspondências encontradas pelo regex.")
    
    data = []
    for match in matches:
        columns = [col.strip() for col in match[0].split(',')]
        values = [val.strip().strip("'") for val in match[1].split(',')]
        
        # Verificação adicional para garantir que os campos e valores estão sendo lidos corretamente
        print("Campos encontrados:", columns)
        print("Valores encontrados:", values)
        
        if len(columns) != len(values):
            print("Aviso: O número de colunas e valores não corresponde.")
        
        data.append(dict(zip(columns, values)))
    return data

def convert_data(data, new_fields):
    converted_data = []
    for entry in data:
        converted_entry = {new_field: entry.get(new_field, "") for new_field in new_fields}
        converted_data.append(converted_entry)
    return converted_data

def update_fields(data, fields_values):
    for entry in data:
        for field, value in fields_values.items():
            if field in entry:
                entry[field] = value
    return data

def save_to_file(data, filename, fields):
    with open(filename, 'w', encoding='utf-8') as txtfile:
        for entry in data:
            columns = ', '.join(fields)
            values = ', '.join(f"'{entry[field]}'" if entry[field] is not None and entry[field].upper() != 'NULL' else 'NULL' for field in fields)
            insert_statement = f"INSERT INTO SAIDASITENS ({columns}) VALUES ({values});"
            txtfile.write(insert_statement + "\n")

def copy_to_clipboard(content):
    pyperclip.copy(content)
    print("O conteúdo foi copiado para a área de transferência.")

def get_new_fields():
    print("Digite os novos campos, um por linha. Pressione Enter em uma linha vazia para finalizar:")
    new_fields = []
    while True:
        field = input()
        if field.strip() == "":
            break
        new_fields.append(field.strip())
    return new_fields

def main():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    # Get the directory of the current script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define the input and output file paths
    input_sql_filename = os.path.join(script_dir, 'input.txt')
    output_filename = os.path.join(script_dir, f"REFACTOR_INSERT_INTO_output_{timestamp}.txt")
    
    # Read input SQL file
    sql_text = read_file(input_sql_filename)
    if not sql_text:
        print("O arquivo de entrada está vazio ou não foi encontrado.")
    else:
        print("Conteúdo do arquivo de entrada lido com sucesso.")
    
    # Extract data from SQL insert statements
    extracted_data = extract_insert_data(sql_text)
    if not extracted_data:
        print("Nenhum dado extraído das instruções SQL.")
    else:
        print("Dados extraídos com sucesso.")
        for entry in extracted_data:
            print(entry)
    
    # Get new fields from user input
    new_fields = get_new_fields()
    if not new_fields:
        print("Nenhum campo novo foi fornecido.")
    else:
        print("Novos campos fornecidos com sucesso.")
    
    # Convert the extracted data to the new format
    converted_data = convert_data(extracted_data, new_fields)
    if not converted_data:
        print("Nenhum dado foi convertido.")
    else:
        print("Dados convertidos com sucesso.")
        
    # Fields and values to update
    fields_values = {
    #    'CONSOLIDADO': '0',
    #    'SAIDAS_ID_ERP': 'NULL',
    #    'NFE_STATUS': '2'
        # Adicione mais campos e valores conforme necessário
    }

    # Update the extracted data with the new field values
    updated_data = update_fields(converted_data, fields_values)
    
    # Save the converted data to an output file
    save_to_file(updated_data, output_filename, new_fields)
    
    # Copy the output content to the clipboard
    output_content = read_file(output_filename)
    if output_content:
        copy_to_clipboard(output_content)
        print(f"Os dados foram convertidos e salvos em {output_filename}")
    else:
        print("O arquivo de saída está vazio ou não foi gerado corretamente.")

if __name__ == "__main__":
    main()
