import os
import re

# Obter o diretório do script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Nome do arquivo de texto
txt_file = os.path.join(script_dir, '003.txt')

# Criar diretório de saída se não existir
output_dir = os.path.join(script_dir, 'output_xml_003')
os.makedirs(output_dir, exist_ok=True)

# Abrir o arquivo e iterar sobre as linhas
with open(txt_file, 'r') as file:
    for line_num, line in enumerate(file, start=1):
        # Encontrar o texto entre <chNFe> e </chNFe>
        match = re.search(r'<chNFe>(.*?)</chNFe>', line)
        if match:
            file_name = match.group(1) + '-nfe.xml'

            # Escrever o conteúdo no arquivo XML
            xml_file = os.path.join(output_dir, file_name)
            with open(xml_file, 'w') as xml:
                xml.write(line)

            print(f"Arquivo XML gerado para a linha {line_num}: {xml_file}")
        else:
            print(f"Não foi possível encontrar o padrão <chNFe> na linha {line_num}. Ignorando esta linha.")
