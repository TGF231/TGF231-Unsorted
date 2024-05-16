import os
import xml.etree.ElementTree as ET
from openpyxl import Workbook

def extrair_dados_nfce(xml_file):
    # Parse do arquivo XML
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # Dicionário para armazenar os dados extraídos
    dados_nfce = {}

    # Iterar sobre todas as tags no XML
    for elem in root.iter():
        # Verificar se a tag tem um namespace
        if '}' in elem.tag:
            namespace_uri, local_tag = elem.tag.split('}')
        else:
            local_tag = elem.tag

        # Armazenar os dados da tag no dicionário
        dados_nfce[local_tag] = elem.text

    return dados_nfce

def escrever_excel(dados_nfce, excel_file):
    # Criar um novo Workbook do Excel
    wb = Workbook()
    ws = wb.active

    # Escrever os dados no arquivo do Excel em colunas
    for col, (tag, valor) in enumerate(dados_nfce.items(), start=1):
        ws.cell(row=1, column=col, value=tag)
        ws.cell(row=2, column=col, value=valor)

    # Salvar o arquivo do Excel
    wb.save(excel_file)

# Exemplo de uso
if __name__ == "__main__":
    # Obter o caminho absoluto do diretório do script
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Caminho do arquivo XML da NFCE (no mesmo diretório do script)
    xml_file = os.path.join(script_dir, "1.xml")
    
    # Nome do arquivo de saída do Excel (mesmo nome do arquivo XML, mas com extensão .xlsx)
    excel_file = os.path.splitext(xml_file)[0] + ".xlsx"

    # Extrair dados da NFCE
    dados_nfce = extrair_dados_nfce(xml_file)

    # Escrever os dados no arquivo do Excel em colunas
    escrever_excel(dados_nfce, excel_file)

    print(f"Dados extraídos do XML foram salvos em '{excel_file}'.")
