import pandas as pd

# Função para manter apenas a maior string de telefone
def manter_maior_telefone(telefone_str):
    # Dividir os números de telefone usando ":::" como delimitador, remover espaços em branco e manter o maior
    telefones = telefone_str.split(':::')
    # Remover espaços em branco extras de cada número antes de comparar
    telefones = [telefone.strip() for telefone in telefones]
    maior_telefone = max(telefones, key=len)
    return maior_telefone

# Caminho para o arquivo CSV de entrada
file_path = r'C:\Users\thiag\Downloads\contactsprefix3.csv'
# Caminho para o arquivo CSV de saída
output_path = r'C:\Users\thiag\Downloads\contactsduplicates3.csv'

# Carregar o arquivo CSV
df = pd.read_csv(file_path)

# Remover linhas em que o campo TELEFONE está vazio
df = df.dropna(subset=['TELEFONE'])

# Aplicar a função para manter apenas o maior telefone
df['TELEFONE'] = df['TELEFONE'].apply(manter_maior_telefone)

# Remover linhas duplicadas com base no campo TELEFONE
df = df.drop_duplicates(subset=['TELEFONE'], keep='first')

# Salvar o arquivo CSV resultante
df.to_csv(output_path, index=False)

print(f'O arquivo foi processado e salvo em: {output_path}')
