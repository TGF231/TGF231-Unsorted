import os
import csv
import concurrent.futures

class SpedReader:
    def __init__(self, config_file, sped_file):
        self.config_file = config_file
        self.sped_file = sped_file
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.layouts = self.load_layouts()
        self.output = []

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
        print(f"Lendo o arquivo SPED {self.sped_file}...")
        with open(self.sped_file, 'r') as f:
            lines = f.readlines()
        
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_line, line.strip(), i + 1) for i, line in enumerate(lines)]
            for future in concurrent.futures.as_completed(futures):
                future.result()

    def process_line(self, line, line_number):
        fields = line.split('|')
        if len(fields) < 2:
            self.output.append(f"Linha {line_number} tem número insuficiente de campos.")
            return

        registro = fields[1].strip()  # Nome do registro (a segunda coluna da linha)
        if not registro:
            self.output.append(f"Linha {line_number} está vazia ou mal formatada.")
            return

        bloco = registro[0]  # Primeiro caractere do nome do registro

        # Verifica se o layout está disponível para o bloco e registro
        if (bloco, registro) in self.layouts:
            layout = self.layouts[(bloco, registro)]
            values = fields[2:]  # Considera que o conteúdo dos campos começa após o nome do registro

            if len(values) != len(layout):
                self.output.append(f"Linha {line_number} tem número incorreto de valores.")
                # Ajusta o número de campos se houver menos valores
                values.extend([''] * (len(layout) - len(values)))
            
            record = dict(zip(layout, values))
            output_line = f"Linha {line_number} do bloco {bloco} e registro {registro}: | " + " | ".join(f"{field_name}: {value if value else 'Campo vazio'}" for field_name, value in record.items()) + " |"
            self.output.append(output_line)
        else:
            self.output.append(f"Linha {line_number} do bloco {bloco} e registro {registro} não reconhecida.")

    def save_output(self):
        output_file = os.path.join(self.current_dir, 'output.txt')
        with open(output_file, 'w') as f:
            f.write("\n".join(self.output))
        print(f"Output salvo no arquivo {output_file}")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(current_dir, 'blocos.csv')
    sped_file = os.path.join(current_dir, 'teste.txt')
    
    reader = SpedReader(config_file, sped_file)
    reader.read_sped_file()
    reader.save_output()
