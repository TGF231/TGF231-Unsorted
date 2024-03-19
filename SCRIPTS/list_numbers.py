import csv

def encontrar_e_imprimir_faltantes(nome_arquivo):
    # Inicializa uma lista vazia para armazenar os números do arquivo CSV
    numeros_do_arquivo = []

    # Lê a sequência numérica do arquivo CSV e adiciona à lista
    with open(nome_arquivo, 'r') as arquivo_csv:
        leitor_csv = csv.reader(arquivo_csv)
        for linha in leitor_csv:
            # Supõe que a sequência está na primeira coluna (índice 0)
            numeros_do_arquivo.extend(map(int, linha[0].split(',')))

    # Encontra o valor máximo e mínimo na sequência
    valor_minimo = min(numeros_do_arquivo)
    valor_maximo = max(numeros_do_arquivo)

    # Cria uma lista completa da sequência
    sequencia_completa = set(range(valor_minimo, valor_maximo + 1))

    # Encontra os números faltantes na sequência completa e imprime-os
    numeros_faltantes = sequencia_completa - set(numeros_do_arquivo)

    if numeros_faltantes:
        print("Números faltantes:")
        for numero_faltante in sorted(numeros_faltantes):
            print(numero_faltante)
    else:
        print("Não há números faltantes na sequência.")

# Substitua 'seu_arquivo.csv' pelo nome do seu arquivo CSV
arquivo_csv = 'C:\\Users\\thiag\\Documents\\GitHub\\pessoal\\Python Test\\Pasta.csv'
encontrar_e_imprimir_faltantes(arquivo_csv)