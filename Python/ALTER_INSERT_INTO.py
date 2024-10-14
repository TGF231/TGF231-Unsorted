import re
import os
from datetime import datetime

def read_file(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        return file.read()

def update_values_in_insert(sql_text, fields_values):
    # Ajuste no regex para permitir espaços e quebras de linha entre colunas e valores
    pattern = re.compile(r"INSERT INTO SAIDAS\s*\((.*?)\)\s*VALUES\s*\((.*?)\);", re.DOTALL | re.IGNORECASE)
    matches = pattern.findall(sql_text)
    
    if not matches:
        print("Nenhuma correspondência encontrada pelo regex.")
        return None
    
    updated_sql = sql_text
    
    for match in matches:
        columns = [col.strip() for col in match[0].split(',')]
        values = [val.strip().strip("'") for val in match[1].split(',')]
        
        for field, new_value in fields_values.items():
            if field in columns:
                index = columns.index(field)
                values[index] = new_value
        
        updated_values = ', '.join(f"'{value}'" if value is not None else 'NULL' for value in values)
        updated_sql = re.sub(rf"INSERT INTO SAIDAS\s*\((.*?)\)\s*VALUES\s*\((.*?)\);",
                             f"INSERT INTO SAIDAS ({', '.join(columns)}) VALUES ({updated_values});", updated_sql, flags=re.DOTALL | re.IGNORECASE)
    
    return updated_sql

def save_to_file(updated_sql, filename):
    with open(filename, 'w', encoding='utf-8') as txtfile:
        txtfile.write(updated_sql)

def main():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    # Get the directory of the current script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define the input and output file paths
    input_sql_filename = os.path.join(script_dir, 'input.txt')
    output_filename = os.path.join(script_dir, f"UPDATED_INSERT_INTO_output_{timestamp}.txt")
    
    # Read input SQL file
    sql_text = read_file(input_sql_filename)
    if not sql_text:
        print("O arquivo de entrada está vazio ou não foi encontrado.")
        return
    
    # Fields and values to update (you can modify this dictionary as needed)
    fields_values = {
        'CONSOLIDADO': '-1',
        'SAIDAS_ID_ERP': '8217',
        'NFE_STATUS': '2'
        # Add more fields and values as needed
    }
    
    # Update values in the SQL insert statements
    updated_sql = update_values_in_insert(sql_text, fields_values)
    if not updated_sql:
        print("Nenhuma atualização foi feita.")
        return
    
    # Save the updated SQL to an output file
    save_to_file(updated_sql, output_filename)
    print(f"Os valores foram atualizados e salvos em {output_filename}")

if __name__ == "__main__":
    main()
