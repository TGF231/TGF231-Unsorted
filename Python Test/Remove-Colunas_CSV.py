import pandas as pd
import csv

# Carregar o arquivo CSV
file_path = r'C:\Users\thiag\Downloads\contacts.csv'

# Lista das colunas que você quer manter
colunas_manter = ['Name', 'Phone 1 - Value']

try:
    # Abrir o arquivo CSV e ler apenas as colunas desejadas
    with open(file_path, mode='r', encoding='utf-8', newline='') as infile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames
        if fieldnames is None:
            exit("O arquivo CSV está vazio ou não possui cabeçalhos de coluna.")

        # Criar um novo arquivo CSV apenas com as colunas desejadas
        with open(r'C:\Users\thiag\Downloads\contactsfields.csv', mode='w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=colunas_manter)
            writer.writeheader()
            for row in reader:
                writer.writerow({col: row[col] for col in colunas_manter})

    print("As colunas foram filtradas e o novo arquivo foi salvo.")
except FileNotFoundError:
    print(f"Arquivo não encontrado em: {file_path}")
except Exception as e:
    print("Ocorreu um erro ao processar o arquivo CSV:")
    print(e)