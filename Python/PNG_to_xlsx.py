import pytesseract
from PIL import Image
import openpyxl
import os

# Configuração do caminho do Tesseract (necessário no Windows)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Altere para o local do Tesseract no seu sistema

# Função para realizar OCR e salvar no Excel
def ocr_png_to_xlsx(png_path, xlsx_path):
    # Abrir imagem PNG
    img = Image.open(png_path)

    # Realizar OCR em português
    ocr_text = pytesseract.image_to_string(img, lang='por')

    # Criar um novo arquivo Excel
    wb = openpyxl.Workbook()
    ws = wb.active

    # Escrever o texto reconhecido em uma célula
    for i, line in enumerate(ocr_text.split('\n')):
        ws.cell(row=i+1, column=1, value=line) # type: ignore

    # Salvar o arquivo XLSX
    wb.save(xlsx_path)
    print(f"Arquivo XLSX salvo em: {xlsx_path}")

# Função principal
def main():
    script_path = os.path.dirname(os.path.abspath(__file__))
    # Caminho do arquivo PNG
    png_path = os.path.join(script_path, 'ocr.png')  # Substitua pelo nome do seu arquivo PNG
    # Caminho para salvar o arquivo XLSX
    xlsx_path = os.path.join(script_path, 'ocr.xlsx')

    if not os.path.exists(png_path):
        print(f"Arquivo {png_path} não encontrado!")
        return
    
    # Executar a função de OCR e salvar em XLSX
    ocr_png_to_xlsx(png_path, xlsx_path)

if __name__ == "__main__":
    main()
