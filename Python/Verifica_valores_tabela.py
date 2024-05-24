import pandas as pd
import os

# Obter o diretório atual do script
current_directory = os.path.dirname(os.path.abspath(__file__))

# Construir os caminhos completos para os arquivos
path_relatorio1 = os.path.join(current_directory, 'relatorio1.xls')
path_relatorio2 = os.path.join(current_directory, 'relatorio2.xlsx')

# Carregar os arquivos Excel
relatorio1 = pd.read_excel(path_relatorio1, header=None)  # Carregar sem cabeçalho
relatorio2 = pd.read_excel(path_relatorio2, header=None)  # Carregar sem cabeçalho

# Verificar os nomes das colunas (primeiras linhas)
print("Primeiras linhas de relatorio1:")
print(relatorio1.head())
print("Primeiras linhas de relatorio2:")
print(relatorio2.head())

# Obter as colunas relevantes pelo índice (0-based index)
coluna_relatorio1 = relatorio1.iloc[:, 5]  # Coluna 'F' (índice 5)
coluna_relatorio2 = relatorio2.iloc[:, 9]  # Coluna 'J' (índice 9)

# Converter as colunas para string para garantir uma comparação justa
coluna_relatorio1 = coluna_relatorio1.astype(str).str.strip()
coluna_relatorio2 = coluna_relatorio2.astype(str).str.strip()

# Converter a coluna J do relatório 2 em um set para verificação rápida
set_coluna_relatorio2 = set(coluna_relatorio2)

# Adicionar saída de depuração para verificar valores
print("Valores na coluna F de relatorio1:")
print(coluna_relatorio1.tolist())
print("Valores na coluna J de relatorio2:")
print(coluna_relatorio2.tolist())

# Verificar quais valores da coluna F do relatório 1 não estão na coluna J do relatório 2
valores_nao_existem = coluna_relatorio1[~coluna_relatorio1.isin(set_coluna_relatorio2)]

# Adicionar saída de depuração para verificar valores não existentes
print("Valores da coluna F de relatorio1 que não estão na coluna J de relatorio2:")
print(valores_nao_existem.tolist())

# Criar um DataFrame para os valores que não existem no segundo arquivo
resultados_nao_existem = pd.DataFrame(valores_nao_existem, columns=['Valores não existentes'])

# Construir o caminho completo para salvar o arquivo de resultados
path_resultados = os.path.join(current_directory, 'valores_nao_existentes.xlsx')

# Salvar os valores não existentes em um novo arquivo Excel
resultados_nao_existem.to_excel(path_resultados, index=False)

print(f"Verificação concluída. Valores não existentes salvos em '{path_resultados}'")
