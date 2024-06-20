import re
import pyperclip
import os
from datetime import datetime

def read_file(filename):
    with open(filename, 'r') as file:
        return file.read()

def extract_insert_data(sql_text):
    pattern = re.compile(r"INSERT INTO SAIDAS \((.*?)\) VALUES \((.*?)\);", re.DOTALL)
    matches = pattern.findall(sql_text)
    
    data = []
    for match in matches:
        columns = [col.strip() for col in match[0].split(',')]
        values = [val.strip().strip("'") for val in match[1].split(',')]
        data.append(dict(zip(columns, values)))
    return data

def convert_data(data, new_fields):
    converted_data = []
    for entry in data:
        converted_entry = {new_field: entry.get(new_field, "") for new_field in new_fields}
        converted_data.append(converted_entry)
    return converted_data

def save_to_file(data, filename, fields):
    with open(filename, 'w', encoding='utf-8') as txtfile:
        for entry in data:
            columns = ', '.join(fields)
            values = ', '.join(f"'{entry[field]}'" if entry[field] is not None else 'NULL' for field in fields)
            insert_statement = f"INSERT INTO SAIDAS ({columns}) VALUES ({values});"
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
    output_filename = os.path.join(script_dir, f"REFACTOR_INSET_INTO_output_{timestamp}.txt")
    
    # Read input SQL file
    sql_text = read_file(input_sql_filename)
    
    # Extract data from SQL insert statements
    extracted_data = extract_insert_data(sql_text)
    
    # Get new fields from user input
    new_fields = get_new_fields()
    
    # Convert the extracted data to the new format
    converted_data = convert_data(extracted_data, new_fields)
    
    # Save the converted data to an output file
    save_to_file(converted_data, output_filename, new_fields)
    
    # Copy the output content to the clipboard
    copy_to_clipboard(read_file(output_filename))
    
    print(f"Os dados foram convertidos e salvos em {output_filename}")

if __name__ == "__main__":
    main()
