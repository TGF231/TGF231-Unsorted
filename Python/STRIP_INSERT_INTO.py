import os
import re
from datetime import datetime

def remove_field_from_insert_query(input_query, field_to_remove):
    # Regex pattern to match the field and its value in the INSERT INTO query
    pattern = fr"({field_to_remove})\s*=\s*'(.*?)'"

    # Remove the field and its value from the input query
    striped_query = re.sub(pattern, "", input_query)

    return striped_query.strip().rstrip(",")

def main():
    # File paths
    script_dir = os.path.dirname(os.path.realpath(__file__))
    input_file_path = os.path.join(script_dir, "input.txt")
    output_file_path = os.path.join(script_dir, f"striped_insert_into_{datetime.now().strftime('%Y%m%d%H%M%S')}.txt")

    # Read input file
    with open(input_file_path, 'r', encoding='utf-8') as f:
        insert_query = f.read()

    # Ask user for the field to remove
    field_to_remove = input("Qual campo você deseja remover da query INSERT INTO? ")

    # Remove the specified field and its value
    stripped_query = remove_field_from_insert_query(insert_query, field_to_remove)

    # Save the modified query to a new file
    with open(output_file_path, 'w', encoding='utf-8') as f:
        f.write(stripped_query)

    print(f"O arquivo foi salvo com sucesso em: {output_file_path}")

if __name__ == "__main__":
    main()
