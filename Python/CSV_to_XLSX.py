import csv
import openpyxl
import os


def convert_csv_to_xlsx(csv_file_path, xlsx_file_path):
    # Cria uma nova planilha do Excel
    wb = openpyxl.Workbook()
    ws = wb.active

    # Abre o arquivo CSV para leitura
    with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile, delimiter=';')
        for row in reader:
            # Adiciona cada linha à planilha, garantindo que todos os valores sejam strings
            ws.append([str(cell) for cell in row]) #type: ignore

    # Define o formato de número de todas as células para texto
    for row in ws.iter_rows():  # type: ignore
        for cell in row:
            cell.number_format = '@'  # '@' é o código de formato para texto no Excel

    # Salva o arquivo XLSX
    wb.save(xlsx_file_path)
    print(f"Arquivo convertido: {csv_file_path} -> {xlsx_file_path}")


if __name__ == "__main__":
    # Caminho do diretório onde os arquivos CSV estão localizados
    directory = r"C:\\Users\\User\\Desktop\\xls"  # Altere para o seu diretório

    # Verifica se o diretório existe
    if os.path.isdir(directory):
        # Itera pelos arquivos no diretório
        for filename in os.listdir(directory):
            if filename.endswith(".csv"):
                csv_file_path = os.path.join(directory, filename)
                xlsx_file_name = filename[:-4] + \
                    ".xlsx"  # Substitui a extensão
                xlsx_file_path = os.path.join(directory, xlsx_file_name)
                convert_csv_to_xlsx(csv_file_path, xlsx_file_path)
        print("Conversão concluída!")
    else:
        print("Diretório inválido. Por favor, insira um caminho correto.")
