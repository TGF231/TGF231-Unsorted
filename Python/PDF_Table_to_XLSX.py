import os
import pandas as pd
from tabula.io import read_pdf

def pdf_to_excel(pdf_filename, excel_filename):
    # Obter o diretório atual onde o script está localizado
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Construir os caminhos completos para os arquivos de entrada e saída
    pdf_path = os.path.join(script_dir, pdf_filename)
    excel_path = os.path.join(script_dir, excel_filename)
    
    # Extrair tabelas do arquivo PDF
    tables = read_pdf(pdf_path, pages='all', multiple_tables=True)
    
    # Verificar se alguma tabela foi encontrada
    if not tables:
        print("Nenhuma tabela encontrada no PDF.")
        return
    
    # Se houver várias tabelas, concatená-las em um único DataFrame
    df = pd.concat(tables, ignore_index=True)
    
    # Salvar o DataFrame como um arquivo Excel
    df.to_excel(excel_path, index=False)
    print(f"Tabelas extraídas e salvas em {excel_path}")

# Nome do arquivo PDF de entrada e do arquivo Excel de saída
pdf_filename = f'C:\\Users\\User\\Downloads\\RELATÓRIO DE ENTRADA.pdf'
excel_filename = f'C:\\Users\\User\\Downloads\\RELATÓRIO DE ENTRADA.xlsx'

# Converter PDF para Excel
pdf_to_excel(pdf_filename, excel_filename)
