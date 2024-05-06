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
    cst_icms = "00"  # Você pode alterar conforme necessário
    cfop = "5102"    # Você pode alterar conforme necessário
    aliquota_icms = 18.0  # Você pode alterar conforme necessário

    # Cálculos para o registro D190
    vl_opr = float(registro_d100.campos[15].replace(',', '.')) - float(registro_d100.campos[16].replace(',', '.'))
    vl_bc_icms = float(registro_d100.campos[18].replace(',', '.'))
    vl_icms = float(registro_d100.campos[19].replace(',', '.'))
    vl_red_bc = 0.0  # Seu cálculo para VL_RED_BC aqui
    cod_obs = "1"  # Você pode alterar conforme necessário

    # Criando o registro D190
    registro_d190 = "|D190|" + cst_icms + "|" + cfop + "|" + str(aliquota_icms) + "|" + \
                    str(vl_opr) + "|" + str(vl_bc_icms) + "|" + str(vl_icms) + "|" + \
                    str(vl_red_bc) + "|" + cod_obs + "|\n"

    return registro_d190

def escrever_arquivo_sped_com_d190(nome_arquivo_entrada, nome_arquivo_saida):
    # Obtém o diretório do script Python
    diretorio_script = os.path.dirname(os.path.abspath(__file__))
    # Define o caminho completo para o arquivo de entrada
    caminho_arquivo_entrada = os.path.join(diretorio_script, nome_arquivo_entrada)
    # Define o caminho completo para o arquivo de saída
    caminho_arquivo_saida = os.path.join(diretorio_script, nome_arquivo_saida)
    
    with open(caminho_arquivo_saida, 'w') as file_saida:
        for linha in ler_arquivo_sped(nome_arquivo_entrada):
            file_saida.write(linha)
            campos = linha.strip().split('|')[1:-1]  # Ignorando o primeiro e o último vazio
            if campos and campos[0] == 'D100':
                registro_d100 = RegistroD100(campos)
                registro_d190 = gerar_registro_d190(registro_d100)
                file_saida.write(registro_d190)

# Exemplo de uso:
arquivo_entrada = '1.txt'  # Nome do arquivo SPED
arquivo_saida = '2.txt'  # Nome do arquivo de saída

escrever_arquivo_sped_com_d190(arquivo_entrada, arquivo_saida)
print("Arquivo SPED com registros D190 gerado com sucesso!")
