import pandas as pd
import os

def ler_coluna_excel(nome_arquivo, nome_coluna):
    # Obter o caminho do diretório atual onde o script está localizado
    caminho_diretorio = os.path.dirname(os.path.abspath(__file__))
    
    # Construir o caminho completo do arquivo Excel
    caminho_arquivo = os.path.join(caminho_diretorio, nome_arquivo)
    
    # Ler o arquivo Excel
    df = pd.read_excel(caminho_arquivo)
    
    # Obter os valores únicos da coluna especificada
    valores_unicos = df[nome_coluna].drop_duplicates().tolist()
    
    return valores_unicos

# Exemplo de uso
nome_arquivo = '2.xlsx'  # Substitua pelo nome do seu arquivo Excel
nome_coluna = 'NCM_ID'     # Substitua pelo nome da coluna que deseja ler

valores_unicos = ler_coluna_excel(nome_arquivo, nome_coluna)

# Exibir cada valor único em uma linha
for valor in valores_unicos:
    print(valor)
