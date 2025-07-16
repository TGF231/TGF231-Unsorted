import re
import os

def split_xml(file_name):
    # Obter o caminho absoluto do diretório onde o script está localizado
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = r"C:\\Users\\User\\Desktop\\XML_EXPORT\\05.txt"

    # Criar a pasta de saída se não existir
    output_dir = os.path.join(r"C:\\Users\\User\\Desktop\\XML_EXPORT", "XMLS ENTRADA 05", )
    os.makedirs(output_dir, exist_ok=True)

    # Abrir e ler o arquivo de texto
    with open(file_path, 'r') as file:
        content = file.read()

    # Regex para encontrar blocos de XML
    xml_blocks = re.findall(r'(<nfeProc versao="4\.00" xmlns="http://www.portalfiscal.inf.br/nfe">.*?</nfeProc>)', content, re.DOTALL)

    # Regex para extrair o valor de <chNFe>
    chnfe_pattern = re.compile(r'<chNFe>(.*?)</chNFe>')

    for block in xml_blocks:
        chnfe_match = chnfe_pattern.search(block)
        if chnfe_match:
            chnfe = chnfe_match.group(1)
            file_name = f"{chnfe}.xml"
            file_output_path = os.path.join(output_dir, file_name)
            with open(file_output_path, 'w', encoding='utf-8') as xml_file:
                xml_file.write(block)
            print(f"Arquivo {file_name} salvo com sucesso.")

# Nome do arquivo de texto contendo os XMLs
file_name = '05.txt'
split_xml(file_name)
