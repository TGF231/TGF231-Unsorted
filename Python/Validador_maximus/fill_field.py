import os
import csv
import concurrent.futures

class SpedFieldFiller:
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

    def process_sped_file(self, registro, campo, novo_valor):
        print(f"Lendo o arquivo SPED {self.sped_file}...")
        with open(self.sped_file, 'r') as f:
            lines = f.readlines()
        
        with concurrent.futures.ThreadPoolExecutor() as executor:
            futures = [executor.submit(self.process_line, line.strip(), i + 1, registro, campo, novo_valor) for i, line in enumerate(lines)]
            for future in concurrent.futures.as_completed(futures):
                future.result()

    def process_line(self, line, line_number, registro, campo, novo_valor):
        fields = line.split('|')
        if len(fields) < 2:
            self.output.append(line)
            return

        registro_atual = fields[1].strip()  # Nome do registro (a segunda coluna da linha)
        if not registro_atual:
            self.output.append(line)
            return

        bloco = registro_atual[0]  # Primeiro caractere do nome do registro

        if (bloco, registro_atual) in self.layouts:
            layout = self.layouts[(bloco, registro_atual)]
            if registro_atual == registro:
                if campo > 0 and campo <= len(layout):
                    # Substitui o valor no campo especificado
                    fields[campo + 1] = novo_valor  # +1 para ajustar o índice correto
                    print(f"Substituindo valor na linha {line_number}, campo '{layout[campo - 1]}' com '{novo_valor}'.")

            # Reconstrói a linha SPED com os novos valores
            updated_line = '|'.join(fields)
            self.output.append(updated_line)
        else:
            self.output.append(line)

    def save_output(self):
        output_file = os.path.join(self.current_dir, 'output_filled.txt')
        with open(output_file, 'w') as f:
            f.write("\n".join(self.output))
        print(f"Output salvo no arquivo {output_file}")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(current_dir, 'blocos.csv')
    sped_file = os.path.join(current_dir, 'teste.txt')

    # Solicita informações do usuário
    try:
        registro_input = input("Informe o registro e campos (formato: Registro-Campo): ").strip()
        registro, campo_str = registro_input.split('-')
        campos = [int(c) for c in campo_str.split(',')]
        novo_valor = input("Informe o novo valor para os campos: ").strip()

        filler = SpedFieldFiller(config_file, sped_file)

        # Processa o arquivo para cada campo informado
        for campo in campos:
            filler.process_sped_file(registro, campo, novo_valor)
        filler.save_output()
    except ValueError:
        print("Formato de entrada inválido. Use o formato: Registro-Campo (exemplo: C170-13,26)")
