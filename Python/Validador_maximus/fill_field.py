import os
import csv
import concurrent.futures

class SpedFieldFiller:
    def __init__(self, config_file, sped_file):
        self.config_file = config_file
        self.sped_file = sped_file
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.layouts = self.load_layouts()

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

    def update_field(self, registro, campo, novo_valor):
        lines = []

        with open(self.sped_file, 'r') as f:
            lines = f.readlines()

        def process_line(line):
            fields = line.strip().split('|')
            if len(fields) < 2:
                return line

            registro_atual = fields[1].strip()  # Nome do registro (a segunda coluna da linha)
            if registro_atual == registro:
                bloco = registro_atual[0]  # Primeiro caractere do nome do registro
                if (bloco, registro_atual) in self.layouts:
                    layout = self.layouts[(bloco, registro_atual)]
                    if 1 <= campo <= len(layout):
                        # Substitui o valor no campo especificado
                        fields[campo] = novo_valor  # +1 para ajustar o índice correto
                    else:
                        print(f"Índice de campo '{campo}' está fora do intervalo para o registro '{registro_atual}'.")
            return '|'.join(fields) + '\n'

        # Usar ThreadPoolExecutor para processar as linhas em paralelo
        with concurrent.futures.ThreadPoolExecutor() as executor:
            updated_lines = list(executor.map(process_line, lines))

        # Reescreve o arquivo SPED com as linhas atualizadas
        with open(self.sped_file, 'w') as f:
            f.writelines(updated_lines)

        print(f"Campo no índice '{campo}' no registro '{registro}' foi atualizado com sucesso.")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_file = os.path.join(current_dir, 'blocos.csv')
    sped_file = os.path.join(current_dir, 'teste.txt')

    filler = SpedFieldFiller(config_file, sped_file)

    # Solicita informações do usuário
    try:
        registro_input = input("Informe o registro e campo (formato: Registro-Campo): ").strip()
        registro, campo_str = registro_input.split('-')
        campo = int(campo_str.strip())
        novo_valor = input("Informe o novo valor para o campo: ").strip()

        filler.update_field(registro, campo, novo_valor)
    except ValueError:
        print("Formato de entrada inválido. Use o formato: Registro-Campo (exemplo: C170-13)")
