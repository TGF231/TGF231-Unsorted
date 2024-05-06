class RegistroD100:
    def __init__(self, campos):
        self.campos = campos

def ler_arquivo_sped(nome_arquivo):
    registros_d100 = []
    with open(nome_arquivo, 'r') as file:
        for linha in file:
            campos = linha.strip().split('|')[1:-1]  # Ignorando o primeiro e o último vazio
            if campos[0] == 'D100':
                registros_d100.append(RegistroD100(campos))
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
    registro_d190 = [
        "D190",
        cst_icms,
        cfop,
        aliquota_icms,
        vl_opr,
        vl_bc_icms,
        vl_icms,
        vl_red_bc,
        cod_obs
    ]

    return registro_d190

def escrever_arquivo_sped(registros_d190, nome_arquivo_saida):
    with open(nome_arquivo_saida, 'w') as file:
        for registro_d190 in registros_d190:
            linha = '|' + '|'.join(map(str, registro_d190)) + '|\n'
            file.write(linha)

# Exemplo de uso:
arquivo_entrada = '1.txt'
arquivo_saida = '2.txt'

registros_d100 = ler_arquivo_sped(arquivo_entrada)
registros_d190 = [gerar_registro_d190(registro_d100) for registro_d100 in registros_d100]

escrever_arquivo_sped(registros_d190, arquivo_saida)
print("Arquivo SPED com registros D190 gerado com sucesso!")
