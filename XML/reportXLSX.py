from lxml import etree
import openpyxl
import os

# Função para extrair o namespace de um elemento XML
def strip_ns(tag):
    return tag.split('}', 1)[1] if '}' in tag else tag

# Função para processar o XML e gerar o relatório XLSX com XPaths dinâmicos
def gerar_relatorio_com_xpaths(xml_files, xlsx_file, xpath_map):
    # Criar a planilha Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Relatório NF-e"

    # Adicionar os cabeçalhos (nomes das colunas do dicionário)
    headers = list(xpath_map.keys())
    ws.append(headers)

    # Iterar sobre os arquivos XML
    for xml_file in xml_files:
        # Parse do arquivo XML
        with open(xml_file, 'rb') as f:
            tree = etree.parse(f)

        # Extração da raiz com namespace
        root = tree.getroot()
        ns = {'ns': 'http://www.portalfiscal.inf.br/nfe'}

        # Iterar sobre todos os itens (<det>) no XML
        for det in root.xpath('.//ns:det', namespaces=ns):
            linha = []
            
            # Para cada coluna, extraímos o valor de acordo com o XPath fornecido
            for coluna, xpath_expr in xpath_map.items():
                valor = det.xpath(xpath_expr, namespaces=ns)  # Extrai o valor do XPath
                
                # Se o XPath retornar um elemento, pegar o valor textual
                if valor and isinstance(valor[0], etree._Element):
                    linha.append(valor[0].text)  # Adiciona o texto do elemento
                elif valor:
                    linha.append(valor[0])  # Adiciona diretamente o valor (para atributos, por exemplo)
                else:
                    linha.append('')  # Adiciona vazio se não houver correspondência

            # Adicionar a linha à planilha
            ws.append(linha)
    
    # Formatar as células que contêm valores decimais (substituindo ponto por vírgula)
    for row in ws.iter_rows(min_row=2):  # Começa a partir da segunda linha (dados)
        for cell in row:
            cell.value = str(cell.value).replace('.', ',')

    # Ajustar a largura das colunas automaticamente
    for col in ws.columns:
        max_length = max(len(str(cell.value)) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max_length + 2

    # Salvar o arquivo XLSX
    wb.save(xlsx_file)

# Defina aqui o mapa de XPaths (coluna -> XPath)
xpath_map = {
    'N NF': '//ns:infNFe/ns:ide/ns:nNF',
    'Modelo': '//ns:infNFe/ns:ide/ns:mod',
    'Serie': '//ns:infNFe/ns:ide/ns:serie',
    'NItem': '@nItem',  # Atributo nItem da tag <det>
    'Código': 'ns:prod/ns:cProd',
    'Produto': 'ns:prod/ns:xProd',
    'NCM': 'ns:prod/ns:NCM',
    'Quantidade': 'ns:prod/ns:qCom',
    'Valor Un': 'ns:prod/ns:vUnCom',
    'Desconto': 'ns:prod/ns:vDesc',
    'Origem ICMS': 'ns:imposto/ns:ICMS/*/ns:orig',
    'CST ICMS': ' ns:imposto/ns:ICMS/*/ns:CST',
    'CFOP': 'ns:prod/ns:CFOP',
    'BC ICMS': 'ns:imposto/ns:ICMS/*/ns:vBC',
    'Aliq ICMS': 'ns:imposto/ns:ICMS/*/ns:pICMS',
    'Valor ICMS': 'ns:imposto/ns:ICMS/*/ns:vICMS',
    'BC ICMS ST': 'ns:imposto/ns:ICMS/ns:ICMS60/ns:vBCSTRet',  # Exemplo para ICMS60
    'ICMS Sub': 'ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSubstituto',
    'ICMS Ret': 'ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSTRet',
    'CST PIS': 'ns:imposto/ns:PIS/*/ns:CST',
    'BC PIS': 'ns:imposto/ns:PIS/*/ns:vBC',
    'VL PIS': 'ns:imposto/ns:PIS/*/ns:vPIS',
    'CST COFINS': 'ns:imposto/ns:COFINS/*/ns:CST',
    'BC COFINS': 'ns:imposto/ns:COFINS/*/ns:vBC',
    'VL COFINS': 'ns:imposto/ns:COFINS/*/ns:vCOFINS'
}

# Selecione o caminho da pasta
pasta = r'C:\\Users\\User\\Desktop\\mirante\\Nova pasta'

# Verifique se a pasta existe
if os.path.exists(pasta):
    # Itere sobre os arquivos na pasta
    xml_files = [os.path.join(pasta, arquivo) for arquivo in os.listdir(pasta) if arquivo.endswith(".xml")]
    # Defina o caminho do arquivo de saída
    xlsx_file = r'C:\\Users\\User\\Desktop\\mirante\\teste2.xlsx'
    gerar_relatorio_com_xpaths(xml_files, xlsx_file, xpath_map)
else:
    print("A pasta não existe.")