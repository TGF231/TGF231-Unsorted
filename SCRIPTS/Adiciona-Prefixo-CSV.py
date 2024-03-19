import pandas as pd
import re

# Carregar o arquivo CSV
file_path = r'C:\Users\thiag\Downloads\contactsprefix2.csv'
output_path = r'C:\Users\thiag\Downloads\contactsprefix3.csv'

# Carregar o arquivo CSV
df = pd.read_csv(file_path)

# Função para verificar e formatar os números de telefone
def formatar_telefone(telefone):
    if pd.isna(telefone):  # Verifica se é NaN
        return telefone

    telefone_str = str(telefone)  # Converte para string

    # Verificar e formatar o telefone 033991270088
    if re.match(r'0(\d{11})', telefone_str):
        telefone_str = '+55' + telefone_str[1:]

    # Encontrar o código de operadora usando expressão regular
    match = re.search(r'[0\+]?(24|41|31|12|14|15|21|43)(\d{10,11})', telefone_str)
    if match:
        ddd_telefone = match.group(1)
        telefone_sem_ddd = match.group(2)
    else:
        ddd_telefone = ''
        telefone_sem_ddd = telefone_str

    # Remover dígitos extras após o código do país
    telefone_sem_55 = re.sub(r'^\+55', '+55', telefone_sem_ddd)

    # Formatação do número de telefone com os prefixos corretos
    if len(telefone_sem_55) == 8 or len(telefone_sem_55) == 9:
        if ddd_telefone:
            return '+55' + ddd_telefone + telefone_sem_55
        else:
            return '+5533' + telefone_sem_55
    elif len(telefone_sem_55) == 10 or len(telefone_sem_55) == 11:
        return '+55' + telefone_sem_55
    else:
        return telefone_str  # Mantém o número original se não seguir os padrões

# Aplicar a função à coluna "TELEFONE"
df['TELEFONE'] = df['TELEFONE'].apply(formatar_telefone)

# Salvar o arquivo CSV resultante
df.to_csv(output_path, index=False)

print(f'O arquivo foi processado e salvo em: {output_path}')
