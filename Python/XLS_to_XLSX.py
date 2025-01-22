import os
import pandas as pd

def convert_xls_to_xlsx(directory):
    # Itera pelos arquivos na pasta
    for filename in os.listdir(directory):
        if filename.endswith(".xls"):
            xls_path = os.path.join(directory, filename)
            xlsx_path = os.path.join(directory, filename.replace(".xls", ".xlsx"))

            try:
                # Lê o arquivo .xls usando pandas
                xls_data = pd.read_excel(xls_path, engine='xlrd')

                # Salva como .xlsx com suporte a caracteres acentuados
                xls_data.to_excel(xlsx_path, index=False, engine='openpyxl')

                print(f"Arquivo convertido: {filename} -> {os.path.basename(xlsx_path)}")
                
            except Exception as e:
                
                print(f"Erro ao processar {filename}: {e}")

if __name__ == "__main__":
    # Diretório onde os arquivos estão localizados
    directory = r"C:\\Users\\User\\Desktop\\~xls"
    
    if os.path.isdir(directory):
        convert_xls_to_xlsx(directory)
        print("Conversão concluída!")
    else:
        print("Diretório inválido. Por favor, insira um caminho correto.")
