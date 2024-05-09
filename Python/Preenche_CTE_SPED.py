import os

class RegistroD100:
    def __init__(self, campos):
        self.campos = campos

# Função para ler o arquivo SPED
def ler_arquivo_sped(nome_arquivo):
    registros_d100 = []
    # Obtém o diretório do script Python
    diretorio_script = os.path.dirname(os.path.abspath(__file__))
    # Constrói o caminho completo para o arquivo de entrada
    caminho_arquivo = os.path.join(diretorio_script, nome_arquivo)
    with open(caminho_arquivo, 'r') as file:
        for linha in file:
            campos = linha.strip().split('|')[1:-1]  # Ignorando o primeiro e o último vazio
            if campos and campos[0] == 'D100':
                registros_d100.append(RegistroD100(campos))
            yield linha
    return registros_d100

def gerar_registro_d190(registro_d100):
    CST_ICMS = "040"        # Preencha com o valor ou campo de CST
    CFOP = "1353"           # Preencha com o valor ou campo de CFOP
    Aliq_ICMS = "0"     # Preencha com o valor ou campo de Alíquota de ICMS

    # Cálculos para o registro D190
    Valor_Operação = str(registro_d100.campos[15])  # Insira o valor ou cálculo de campo para preencher o valor da operação
    Valor_Base_de_Calculo = "0"    # Insira o valor ou cálculo de campo para preencher a base de dados ICMS
    Valor_ICMS = "0"       # Insira o valor ou cálculo de campo para preencher o valor de ICMS
    Valor_Reducao_BC = "0"     # Insira o valor ou cálculo de campo para preencher o valor da redução de base de cálculo
    Codigo_Observacao = "1"       # Insira o valor ou cálculo de campo para preencher o código de observação
    # Criando o registro D190
    registro_d190 = "|D190|" + CST_ICMS + "|" + CFOP + "|" + str(Aliq_ICMS) + "|" + \
                    str(Valor_Operação) + "|" + str(Valor_Base_de_Calculo) + "|" + str(Valor_ICMS) + "|" + \
                    str(Valor_Reducao_BC) + "|" + Codigo_Observacao + "|\n"

    return registro_d190

def contar_linhas_arquivo(nome_arquivo):
    with open(nome_arquivo, 'r') as file:
        return sum(1 for _ in file) + 1  # Adicionando 1 para iniciar a contagem a partir de 1

def escrever_arquivo_sped_com_d190(nome_arquivo_entrada, nome_arquivo_saida):
    # Obtém o diretório do script Python
    diretorio_script = os.path.dirname(os.path.abspath(__file__))
    # Define o caminho completo para o arquivo de entrada
    caminho_arquivo_entrada = os.path.join(diretorio_script, nome_arquivo_entrada)
    # Define o caminho completo para o arquivo de saída
    caminho_arquivo_saida = os.path.join(diretorio_script, nome_arquivo_saida)

    registros_d190 = []
    registros_d100 = []

    with open(caminho_arquivo_saida, 'w') as file_saida:
        quantidade_registros_d100 = 0
        quantidade_registros_d190 = 0
        posicao_9900_d100 = None
        posicao_9999 = None

        for linha in ler_arquivo_sped(nome_arquivo_entrada):
            if not linha.startswith('|9999|'):
                file_saida.write(linha)
            campos = linha.strip().split('|')[1:-1]  # Ignorando o primeiro e o último vazio

            if campos and campos[0] == 'D100':
                registro_d100 = RegistroD100(campos)
                registro_d190 = gerar_registro_d190(registro_d100)
                file_saida.write(registro_d190)
                registros_d190.append(registro_d190)
                quantidade_registros_d100 += 1

            if campos and campos[0] == 'D190':
                quantidade_registros_d190 += 1

            if campos and campos[0] == '9900' and campos[1] == 'D100':
                posicao_9900_d100 = file_saida.tell()

        # Adiciona o registro 9900 com a quantidade de registros D100
        if posicao_9900_d100 is not None:
            file_saida.seek(posicao_9900_d100)
            file_saida.write(f"|9900|D190|{quantidade_registros_d190}|\n")

    # Conta a quantidade total de linhas do arquivo
    quantidade_linhas = contar_linhas_arquivo(caminho_arquivo_saida)

    # Remove o registro 9999 existente e adiciona o registro 9999 com a quantidade total de linhas
    with open(caminho_arquivo_saida, 'r+') as file_saida:
        linhas = file_saida.readlines()
        file_saida.seek(0)
        for linha in linhas:
            if not linha.startswith('|9999|'):
                file_saida.write(linha)
        file_saida.write(f"|9999|{quantidade_linhas}|\n")

    print("Arquivo SPED com registros D190 gerado com sucesso!")

arquivo_entrada = '1.txt'  # Nome do arquivo SPED
arquivo_saida = '2.txt'  # Nome do arquivo de saída

escrever_arquivo_sped_com_d190(arquivo_entrada, arquivo_saida)
