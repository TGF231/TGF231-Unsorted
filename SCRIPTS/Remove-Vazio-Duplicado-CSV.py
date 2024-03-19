import pandas as pd

# Carregar o arquivo CSV
file_path = r'C:\Users\thiag\Downloads\contactsprefix.csv'
output_path = r'C:\Users\thiag\Downloads\contactsduplicates.csv'

# Carregar o arquivo CSV
df = pd.read_csv(file_path)

# Remover linhas em que o campo TELEFONE está vazio
df = df.dropna(subset=['TELEFONE'])

# Remover linhas duplicadas com base no campo TELEFONE
df = df.drop_duplicates(subset=['TELEFONE'], keep='first')

# Salvar o arquivo CSV resultante
df.to_csv(output_path, index=False)

print(f'O arquivo foi processado e salvo em: {output_path}')
