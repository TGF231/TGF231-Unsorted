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
    if len(registro_d100.campos) > 15:
        Valor_Operação = str(registro_d100.campos[14])  # Insira o valor ou cálculo de campo para preencher o valor da operação
    else:
        Valor_Operação = "0"  # Valor padrão caso o campo 15 não exista
    Valor_Base_de_Calculo = "0"    # Insira o valor ou cálculo de campo para preencher a base de dados ICMS
    Valor_ICMS = "0"       # Insira o valor ou cálculo de campo para preencher o valor de ICMS
    Valor_Reducao_BC = "0"     # Insira o valor ou cálculo de campo para preencher o valor da redução de base de cálculo
    Codigo_Observacao = "1"       # Insira o valor ou cálculo de campo para preencher o código de observação
    # Criando o registro D190
    registro_d190 = f"|D190|{CST_ICMS}|{CFOP}|{Aliq_ICMS}|{Valor_Operação}|{Valor_Base_de_Calculo}|{Valor_ICMS}|{Valor_Reducao_BC}|{Codigo_Observacao}|\n"

    return registro_d190

def escrever_arquivo_sped_com_d190(nome_arquivo_entrada, nome_arquivo_saida):
    # Obtém o diretório do script Python
    diretorio_script = os.path.dirname(os.path.abspath(__file__))

    # Caminho completo para os arquivos de entrada e saída
    arquivo_entrada = os.path.join(diretorio_script, nome_arquivo_entrada)
    arquivo_saida = os.path.join(diretorio_script, nome_arquivo_saida)

    # Ler o arquivo de entrada
    with open(arquivo_entrada, 'r') as file:
        lines = file.readlines()

    # Escrever no arquivo de saída
    with open(arquivo_saida, 'w') as file:
        for line in lines:
            campos = line.strip().split('|')[1:-1]  # Ignorando o primeiro e o último vazio
            file.write(line)
            if campos and campos[0] == 'D100':
                registro_d100 = RegistroD100(campos)
                registro_d190 = gerar_registro_d190(registro_d100)
                file.write(registro_d190)

    print("Arquivo SPED com registros D190 gerado com sucesso!")

# Chamar a função
escrever_arquivo_sped_com_d190('sped.txt', '2.txt')