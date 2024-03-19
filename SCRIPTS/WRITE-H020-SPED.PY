# Caminhos dos arquivos envolvidos
caminho_arquivo_sped = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\SPED.txt'
caminho_arquivo_h020 = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\registros_h020.txt'
caminho_arquivo_saida = r'C:\Users\thiag\Documents\GitHub\pessoal\Python Test\SPED_atualizado.txt'

# Lê os registros H020 gerados anteriormente
with open(caminho_arquivo_h020, 'r', encoding='ISO-8859-1') as arquivo_h020:
    registros_h020 = arquivo_h020.readlines()

# Usado para acompanhar se o próximo H020 vazio deve ser substituído
substituir_proximo_h020 = False

# Abre o arquivo SPED original para leitura e o arquivo de saída para escrita
with open(caminho_arquivo_sped, 'r', encoding='ISO-8859-1') as sped_original, \
     open(caminho_arquivo_saida, 'w', encoding='ISO-8859-1') as sped_atualizado:

    for linha in sped_original:
        # Verifica se a linha é um registro H010
        if linha.startswith('|H010|'):
            # Indica que o próximo H020 vazio deve ser substituído
            substituir_proximo_h020 = True
            # Escreve a linha do H010 no arquivo atualizado
            sped_atualizado.write(linha)

        # Se for um registro H020 zerado (|H020|000|0,00|0,00|) e estiver marcado para substituir
        elif linha.startswith('|H020|000|0,00|0,00|') and substituir_proximo_h020:
            if registros_h020:
                # Substitui o H020 zerado pelo próximo registro H020 preparado
                novo_registro_h020 = registros_h020.pop(0).replace('.', ',')  # Altera ponto por vírgula
                sped_atualizado.write(novo_registro_h020)
                substituir_proximo_h020 = False  # Reseta a flag após a substituição
            else:
                # Caso não haja mais registros H020, apenas escreve a linha sem modificação
                sped_atualizado.write(linha)
        else:
            # Para todas as outras linhas, simplesmente as escreve no arquivo de saída
            sped_atualizado.write(linha)
            substituir_proximo_h020 = False  # Reseta a flag se a linha não era um H010

print("Arquivo SPED atualizado com sucesso.")
