import csv
import re

def ajustar_telefone(telefone):
    # Verifica se o telefone tem 10 dígitos após o +55
    if re.match(r'^\+55\d{10}$', telefone):
        # Adiciona o dígito '9' após '+5500'
        return telefone[:5] + '9' + telefone[5:]
    else:
        # Retorna o telefone original caso não seja necessário ajustar
        return telefone

def processar_arquivo_csv(arquivo_entrada, arquivo_saida):
    with open(arquivo_entrada, 'r', encoding='utf-8') as entrada:
        csv_reader = csv.DictReader(entrada)
        linhas_modificadas = []
        campos = csv_reader.fieldnames  # Garante que usaremos os mesmos cabeçalhos do arquivo original

        for linha in csv_reader:
            linha['TELEFONE'] = ajustar_telefone(linha['TELEFONE'])
            linhas_modificadas.append(linha)

    with open(arquivo_saida, 'w', encoding='utf-8', newline='') as saida:
        csv_writer = csv.DictWriter(saida, fieldnames=campos)
        csv_writer.writeheader()
        csv_writer.writerows(linhas_modificadas)

def main():
    arquivo_entrada = r'C:\Users\thiag\Downloads\contactsprefix.csv'
    arquivo_saida = r'C:\Users\thiag\Downloads\contactsprefix2.csv'
    processar_arquivo_csv(arquivo_entrada, arquivo_saida)
    print(f"Processamento completo. Verifique o arquivo '{arquivo_saida}' para ver os resultados.")

if __name__ == "__main__":
    main()