import csv
import re

def verificar_telefone_formato(telefone):
    # Expressão regular para verificar se o telefone está no formato desejado: +5500000000000
    padrao = r'^\+55\d{11}$'
    return re.match(padrao, telefone) is None

def verificar_formato_csv(arquivo_csv):
    linhas_fora_formato = []
    
    with open(arquivo_csv, 'r', encoding='utf-8') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        
        for linha in csv_reader:
            telefone = linha.get('TELEFONE', '')
            if verificar_telefone_formato(telefone):
                linhas_fora_formato.append(linha)
    
    return linhas_fora_formato

def main():
    arquivo_csv = r'C:\Users\thiag\Downloads\contactsprefix2.csv'
    linhas_fora_formato = verificar_formato_csv(arquivo_csv)
    
    if linhas_fora_formato:
        print("Linhas com formato de telefone inválido:")
        for linha in linhas_fora_formato:
            print(linha)
    else:
        print("Todos os telefones estão no formato correto.")

if __name__ == "__main__":
    main()
