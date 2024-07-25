import os
import csv
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

class DuplicateChecker:
    def __init__(self, config_file, sped_file, check_fields):
        self.config_file = config_file
        self.sped_file = sped_file
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.layouts = self.load_layouts()
        self.check_fields = self.parse_check_fields(check_fields)

    def parse_check_fields(self, check_fields):
        fields = defaultdict(list)
        for item in check_fields.split(','):
            registro, indices = item.split('-')
            for index in indices.split(';'):
                fields[registro].append(int(index))
        return fields

    def load_layouts(self):
        layouts = {}
        print(f"Carregando layouts do arquivo {self.config_file}...")
        with open(self.config_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                bloco = row['nome do bloco']
                registro = row['nome do registro']
                layout_path = os.path.join(self.current_dir, row['caminho do bloco'])
                print(f"Carregando layout para bloco {bloco}, registro {registro} do caminho {layout_path}")
                try:
                    with open(layout_path, 'r') as layout_file:
                        layout_reader = csv.reader(layout_file)
                        fields = [field[1] for field in layout_reader]
                        layouts[(bloco, registro)] = fields
                except FileNotFoundError:
                    print(f"Arquivo de layout {layout_path} não encontrado.")
                except Exception as e:
                    print(f"Erro ao carregar layout {layout_path}: {e}")
        return layouts

    def read_sped_file(self):
        duplicates = []
        with open(self.sped_file, 'r') as f:
            lines = f.readlines()
        
        # Use ThreadPoolExecutor to process lines in parallel
        with ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_line, line.strip(), line_number, duplicates) 
                       for line_number, line in enumerate(lines, start=1)]
            for future in futures:
                future.result()  # Ensure all threads have finished execution

        self.save_duplicates(duplicates)

    def process_line(self, line, line_number, duplicates):
        fields = line.split('|')
        if len(fields) < 2:
            return

        registro = fields[1].strip()  # Nome do registro (a segunda coluna da linha)
        if not registro:
            return

        bloco = registro[0]  # Primeiro caractere do nome do registro
        if (bloco, registro) in self.layouts:
            layout = self.layouts[(bloco, registro)]
            values = fields[1:-1]  # Considera que o conteúdo dos campos começa após o delimitador inicial '|' e termina antes do último '|'
            if len(values) != len(layout):
                values.extend([''] * (len(layout) - len(values)))
            record = dict(zip(layout, values))
            
            if registro in self.check_fields:
                field_indices = self.check_fields[registro]
                seen_values = set()
                for field_index in field_indices:
                    if 1 <= field_index <= len(layout):  # Corrigido para índice baseado em 1
                        field_name = layout[field_index - 1]  # Ajuste de índice (1 baseado em 0)
                        field_value = record.get(field_name, '').strip()
                        if field_value and field_value in seen_values:  # Verifica duplicatas na mesma linha
                            duplicates.append(f"Linha: {line_number} | Valor duplicado: {field_value} | Campo: {field_name} | Registro: {registro}")
                        seen_values.add(field_value)

    def save_duplicates(self, duplicates):
        with open(os.path.join(self.current_dir, 'output_duplicates.txt'), 'w') as f:
            for line in duplicates:
                f.write(line + '\n')

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(current_dir, 'blocos.csv')
    sped_file = os.path.join(current_dir, 'teste.txt')
    
    # Pergunta os campos a serem verificados para duplicatas
    check_fields = input("Insira os campos a serem verificados no formato REGISTRO-INDICE1;INDICE2,...: ")

    checker = DuplicateChecker(config_file, sped_file, check_fields)
    checker.read_sped_file()
