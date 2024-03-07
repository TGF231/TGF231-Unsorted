# Define o caminho para o arquivo SPED original e o arquivo de saída
caminho_arquivo_sped = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\SPED.txt'
caminho_arquivo_saida = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\registros_h010_campo6.txt'

try:
    # Abre o arquivo SPED para leitura com a codificação ISO-8859-1
    with open(caminho_arquivo_sped, 'r', encoding='ISO-8859-1') as arquivo_sped:
        # Abre o arquivo de saída para escrita, também em ISO-8859-1 para manter a consistência
        with open(caminho_arquivo_saida, 'w', encoding='ISO-8859-1') as arquivo_saida:
            # Percorre cada linha do arquivo SPED
            for linha in arquivo_sped:
                # Verifica se a linha corresponde a um registro H010
                if linha.startswith('|H010|'):
                    # Divide a linha em campos baseados no delimitador '|'
                    campos = linha.split('|')
                    # Verifica se a linha tem pelo menos 7 campos para evitar erros
                    if len(campos) >= 8:
                        # Extrai o campo 6 (índice 6, pois a contagem começa do 0)
                        campo6 = campos[6]
                        # Escreve o campo 6 no arquivo de saída, seguido de uma quebra de linha
                        arquivo_saida.write(campo6 + '\n')
    
    print("Campo 6 dos registros H010 foram extraídos com sucesso.")

except FileNotFoundError:
    print(f"O arquivo {caminho_arquivo_sped} não foi encontrado.")
except Exception as e:
    print(f"Um erro ocorreu: {e}")
