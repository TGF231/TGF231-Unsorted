import os
import re
import openpyxl
from datetime import datetime

def extrair_conteudo_entre_tags(arquivo_xml, tag_agrupamento, tags_exportar):
    try:
        with open(arquivo_xml, 'r', encoding='ISO-8859-1') as file:
            xml_content = file.read()

        # Busca o número de agrupamento (nNF, por exemplo)
        num_agrupamento = re.search(fr'<{tag_agrupamento}>(.*?)</{tag_agrupamento}>', xml_content).group(1) # type: ignore

        # Inicializa listas vazias para armazenar os valores de cada tag a ser exportada
        valores = {tag: [] for tag in tags_exportar}

        # Itera sobre as tags a serem exportadas
        for tag in tags_exportar:
            # Busca o texto entre as tags especificadas
            conteudo = re.findall(fr'<{tag}>(.*?)</{tag}>', xml_content, re.DOTALL)
            valores[tag] = conteudo

        return num_agrupamento, valores
    except Exception as e:
        print(f"Erro ao processar o arquivo {arquivo_xml}: {e}")
        return None, None

def criar_tabela_xlsx(diretorio, tag_agrupamento, tags_exportar):
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    # Verifica se o arquivo Excel existente precisa ser excluído
    excel_file = os.path.join(diretorio, f"simple_xml_scrapper_{timestamp}.xlsx")
    if os.path.exists(excel_file):
        os.remove(excel_file)

    # Cria um novo arquivo Excel
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Conteúdo entre Tags" # type: ignore

    # Cabeçalhos
    headers = [tag_agrupamento] + tags_exportar
    for col, header in enumerate(headers, start=1):
        worksheet.cell(row=1, column=col, value=header) # type: ignore

    # Itera sobre os arquivos XML e extrai os valores de cada tag
    row = 2
    for arquivo_xml in os.listdir(diretorio):
        caminho_arquivo = os.path.join(diretorio, arquivo_xml)
        num_agrupamento, valores = extrair_conteudo_entre_tags(caminho_arquivo, tag_agrupamento, tags_exportar)
        if num_agrupamento:
            for i in range(len(valores[tags_exportar[0]])): # type: ignore
                for c, tag in enumerate(headers, start=1):
                    if c == 1:
                        worksheet.cell(row=row, column=c, value=num_agrupamento) # type: ignore
                    else:
                        conteudo = valores[tag][i] if valores[tag] else "" # type: ignore
                        worksheet.cell(row=row, column=c, value=conteudo) # type: ignore
                row += 1

    # Salva o arquivo Excel
    workbook.save(excel_file)
    print(f"Tabela Excel criada com sucesso em: {excel_file}")

if __name__ == "__main__":
    diretorio = input("Digite o caminho para o diretório contendo os arquivos XML: ")
    tag_agrupamento = input("Digite a tag pela qual deseja agrupar o conteúdo (ex: nNF): ")
    tags_exportar = input("Digite as tags que deseja exportar (separadas por vírgula): ").split(',')
    criar_tabela_xlsx(diretorio, tag_agrupamento, tags_exportar)
