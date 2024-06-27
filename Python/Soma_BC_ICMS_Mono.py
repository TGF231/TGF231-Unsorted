import os
import re
from collections import defaultdict

def somar_bc_icms_mono(file_name):
    # Obter o caminho absoluto do diretório onde o script está localizado
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Construir o caminho completo para o arquivo de texto
    file_path = os.path.join(script_dir, file_name)
    
    # Inicializar o dicionário para armazenar as somas
    produtos = defaultdict(float)

    # Expressão regular para capturar produtos e valores de BC ICMS Mono
    pattern = re.compile(r'(\w+(?: \w+)*?) - BC ICMS Mono:(\d+\.\d+)')

    # Ler o conteúdo do arquivo
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
    except FileNotFoundError:
        print(f"O arquivo {file_name} não foi encontrado no diretório do script.")
        return
    except Exception as e:
        print(f"Ocorreu um erro ao ler o arquivo: {e}")
        return

    # Encontrar todas as ocorrências de produtos e valores de BC ICMS Mono
    matches = pattern.findall(content)

    # Processar cada correspondência
    for match in matches:
        produto, valor = match
        produtos[produto] += float(valor)

    # Exibir os resultados
    for produto, soma in produtos.items():
        print(f'{produto}: {soma}')

# Nome do arquivo de texto
file_name = 'test.txt'

# Chamar a função para processar o arquivo
somar_bc_icms_mono(file_name)
