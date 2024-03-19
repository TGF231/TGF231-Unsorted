# Função para ler o arquivo SPED Contribuições e verificar os registros C170
def verificar_arredondamento_sped(nome_arquivo):
    with open(nome_arquivo, 'r', encoding='iso-8859-1') as arquivo:
        linhas = arquivo.readlines()

    registros_c170 = []
    erros_arredondamento = []

    for linha in linhas:
        campos = linha.split('|')
        if len(campos) > 1 and campos[1] == 'C170':
            registros_c170.append(campos)

    for registro in registros_c170:
        # Índices dos campos que representam os valores de PIS e COFINS
        indice_base_pis = 26  # Índice da Base de Cálculo do PIS
        indice_aliquota_pis = 27  # Índice da Alíquota do PIS
        indice_valor_pis = 30  # Índice do Valor do PIS

        # Obter os valores de Base de Cálculo e Alíquota do PIS do registro
        base_pis = float(registro[indice_base_pis].replace(',', '.'))
        aliquota_pis = float(registro[indice_aliquota_pis].replace(',', '.'))

        # Calcular o valor correto de PIS arredondado para duas casas decimais
        valor_correto_pis = round(base_pis * (aliquota_pis / 100), 2)

        # Obter o valor de PIS do registro
        valor_pis = float(registro[indice_valor_pis].replace(',', '.'))

        # Verificar se há diferença nos valores após o arredondamento
        if valor_pis != valor_correto_pis:
            erro = {
                'NUM_ITEM': registro[1],  # Número do item
                'COD_ITEM': registro[2],  # Código do item
                'DESCR_COMPL': registro[3],  # Descrição complementar
                'BASE_PIS': base_pis,
                'ALIQUOTA_PIS': aliquota_pis,
                'VL_PIS': valor_pis,
                'VL_CORRETO_PIS': valor_correto_pis
            }
            erros_arredondamento.append(erro)

    return erros_arredondamento


# Testando a função com um arquivo SPED Contribuições
nome_do_arquivo = r"C:\Users\thiag\Documents\SPED.TXT"
erros = verificar_arredondamento_sped(nome_do_arquivo)

if len(erros) > 0:
    print("Foram encontrados erros de arredondamento nos seguintes registros:")
    for erro in erros:
        print("Número do Item:", erro['NUM_ITEM'])
        print("Código do Item:", erro['COD_ITEM'])
        print("Descrição Complementar:", erro['DESCR_COMPL'])
        print("Base de Cálculo PIS:", erro['BASE_PIS'])
        print("Alíquota PIS:", erro['ALIQUOTA_PIS'])
        print("Valor PIS:", erro['VL_PIS'])
        print("Valor Correto PIS:", erro['VL_CORRETO_PIS'])
        print("-----------------------------")
else:
    print("Não foram encontrados erros de arredondamento nos registros C170.")
