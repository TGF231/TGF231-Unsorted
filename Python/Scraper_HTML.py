import os
from lxml import html
from openpyxl import Workbook

# Função para extrair os valores dos <span> adjacentes a todos os <label> específicos
def get_all_span_values(tree, labels_to_find):
    results = {label: [] for label in labels_to_find}
    for label_text in labels_to_find:
        labels = tree.xpath(f'//label[text()="{label_text}"]')
        for label in labels:
            span = label.getparent().xpath('span')
            if span:
                results[label_text].append(span[0].text_content())
    return results

# Obter o diretório do script atual
script_dir = os.path.dirname(os.path.abspath(__file__))

# Passo 1: Ler o conteúdo do arquivo HTML local
file_name = 'Portal da Nota Fiscal Eletrônica.html'
file_path = os.path.join(script_dir, file_name)
with open(file_path, 'r', encoding='utf-8') as file:
    content = file.read()

# Passo 2: Analisar o conteúdo HTML usando lxml
tree = html.fromstring(content)

# Passo 3: Procurar pelos valores dos <span> adjacentes às labels especificadas
labels_to_find = [
    "Base de Cálculo do ICMS ST",
    "Alíquota do ICMS ST",
    "Valor do ICMS ST"
]

# Coletar todos os resultados
results = get_all_span_values(tree, labels_to_find)

# Organizar os dados em linhas, preservando a ordem
rows = list(zip(*[results[label] for label in labels_to_find]))

# Passo 4: Exportar os resultados para um arquivo Excel usando openpyxl
wb = Workbook()
ws = wb.active
ws.title = "Resultados" # type: ignore

# Escrever os cabeçalhos
ws.append(labels_to_find) # type: ignore

# Escrever os resultados
for row in rows:
    ws.append(row) # type: ignore

# Salvar o arquivo Excel no mesmo diretório do script
output_file = os.path.join(script_dir, 'resultado_icms_st.xlsx')
wb.save(output_file)
print(f"Arquivo Excel '{output_file}' criado com sucesso!")
