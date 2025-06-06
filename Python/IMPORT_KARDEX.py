import pandas as pd

# Nome do arquivo de entrada e saída
arquivo_excel = r'C:\\Users\\User\\Desktop\\Inputs\\acertaestoquetopcar.xls'  # Altere para o nome do seu arquivo
arquivo_sql = r'C:\\Users\\User\\Desktop\\Inputs\\Outputs\\acertaestoquetopcar.sql'

# Lê o arquivo Excel
df = pd.read_excel(arquivo_excel)

# Verifica se as colunas necessárias existem
if 'PRODUTOS_ID' not in df.columns or 'PRODUTO_NOVA_QUANTIDADE' not in df.columns:
    raise ValueError("O arquivo Excel deve conter as colunas 'PRODUTOS_ID' e 'PRODUTO_NOVA_QUANTIDADE'.")

# Cria o conteúdo do SQL
with open(arquivo_sql, 'w', encoding='utf-8') as f:
    for _, row in df.iterrows():
        produtos_id = int(row['PRODUTOS_ID'])
        quantidade = row['PRODUTO_NOVA_QUANTIDADE']
        
        # Se a quantidade for "inteira", mostra como inteiro. Caso contrário, mostra com ponto.
        if pd.isna(quantidade):
            raise ValueError(f"Quantidade vazia para PRODUTOS_ID {produtos_id}")
        elif float(quantidade).is_integer():
            quantidade_formatada = str(int(quantidade))
        else:
            quantidade_formatada = str(round(quantidade, 4)).replace(',', '.')

        comando_sql = (
            f"EXECUTE PROCEDURE KARDEX_ALTERA_QUANTIDADE({produtos_id}, 'AJUSTE DE ESTOQUE', {quantidade_formatada}, \'19-MAY-2025 13:00:00\');\n" # Data precisa estar com o mês em inglês
        )
        f.write(comando_sql)

print(f"Arquivo SQL '{arquivo_sql}' gerado com sucesso.")
