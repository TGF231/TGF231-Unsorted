import os
import pdfplumber
import pandas as pd

def extract_text_from_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text

def process_text_to_table(text, ignore_lines_containing=None):
    # Dividir o texto em linhas
    lines = text.strip().split("\n")
    
    # Processar as linhas, ignorando aquelas que contêm o texto especificado
    data = []
    for line in lines:
        # Verificar se a linha contém o texto a ser ignorado
        if ignore_lines_containing and any(keyword in line for keyword in ignore_lines_containing):
            continue  # Ignorar esta linha e passar para a próxima
        
        # Dividir a linha em colunas baseando-se nos espaços
        row = line.split()
        data.append(row)
    
    return data

def save_table_to_excel(data, output_path):
    # Criar um DataFrame com os dados processados
    df = pd.DataFrame(data)
    
    # Salvar o DataFrame em um arquivo Excel
    df.to_excel(output_path, index=False, header=False)  # Não incluir cabeçalhos no Excel

# Obter o diretório do script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Construir os caminhos completos para o PDF e o arquivo de saída
pdf_filename = 'scrap.pdf'
output_filename = 'resultadoscrappdf.xlsx'

pdf_path = os.path.join(script_dir, pdf_filename)
output_path = os.path.join(script_dir, output_filename)

# Lista de palavras-chave para ignorar determinadas linhas
palavras_chave_para_ignorar = ['Notas', 'Página', 'Empresa', 'CNPJ:', 'Data', 'Emitido', 'Documentos', 'Fiscais', 'de', 'Saída', 'Ativos', 'V.', 'Desc.', 'CFOP', 'Cliente']

# Extrair texto do PDF
texto = extract_text_from_pdf(pdf_path)

# Processar o texto para converter em uma tabela, ignorando as linhas com palavras-chave específicas
data = process_text_to_table(texto, ignore_lines_containing=palavras_chave_para_ignorar)

# Salvar a tabela no Excel
save_table_to_excel(data, output_path)

print(f'Conteúdo extraído e salvo em {output_path}')
