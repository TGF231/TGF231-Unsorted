# Define o caminho para o arquivo com os valores do campo 6 e o arquivo de saída para os registros H020
caminho_arquivo_campo6 = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\registros_h010_campo6.txt'
caminho_arquivo_saida_h020 = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\registros_h020.txt'

try:
    # Abre o arquivo com os valores do campo 6 para leitura
    with open(caminho_arquivo_campo6, 'r', encoding='ISO-8859-1') as arquivo_campo6:
        # Abre o arquivo de saída para os registros H020 para escrita
        with open(caminho_arquivo_saida_h020, 'w', encoding='ISO-8859-1') as arquivo_saida_h020:
            # Lê cada linha do arquivo campo6 (cada linha é um valor do campo 6 de um registro H010)
            for valor_campo6 in arquivo_campo6:
                valor_campo6 = valor_campo6.strip().replace(',', '.')  # Ajusta o separador decimal para ponto
                if valor_campo6:
                    # Converte o valor do campo 6 para float e calcula 18% do valor
                    valor_18_por_cento = float(valor_campo6) * 0.18
                    
                    # Cria um registro H020 com o valor do campo 6 no campo 3 e o valor calculado no campo 4
                    registro_h020 = f'|H020|000|{valor_campo6}|{valor_18_por_cento:.2f}|'
                    
                    # Escreve o registro H020 no arquivo de saída
                    arquivo_saida_h020.write(registro_h020 + '\n')
    
    print("Registros H020 foram criados com sucesso.")

except FileNotFoundError:
    print(f"O arquivo {caminho_arquivo_campo6} não foi encontrado.")
except Exception as e:
    print(f"Um erro ocorreu: {e}")
