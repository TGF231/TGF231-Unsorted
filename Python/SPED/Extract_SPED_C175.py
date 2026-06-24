import os
import pandas as pd

# Função para processar uma linha do arquivo SPED Contribuições e extrair os valores dos campos do registro C175
def processa_registro_c175(linha):
    # Remove o caractere inicial e final de barra vertical e divide a linha em campos
    campos = linha.strip().split('|')

    # Verifica se o registro é do tipo C175
    if campos[1] == 'C175':
        # Cria um dicionário para armazenar os valores dos campos
        registro = {
            'NUM_DOC': None,  # Adiciona um campo para NUM_DOC
            'SER': None,  # Adiciona um campo para SER
            'REG': campos[1],
            'CFOP': campos[2],
            'VL_OPR': campos[3],
            'VL_DESC': campos[4],
            'CST_PIS': campos[5],
            'VL_BC_PIS': campos[6] if len(campos) > 6 else '',
            'ALIQ_PIS': campos[7] if len(campos) > 7 else '',
            'QUANT_BC_PIS': campos[8] if len(campos) > 8 else '',
            'ALIQ_PIS_QUANT': campos[9] if len(campos) > 9 else '',
            'VL_PIS': campos[10] if len(campos) > 10 else '',
            'CST_COFINS': campos[11] if len(campos) > 11 else '',
            'VL_BC_COFINS': campos[12] if len(campos) > 12 else '',
            'ALIQ_COFINS': campos[13] if len(campos) > 13 else '',
            'QUANT_BC_COFINS': campos[14] if len(campos) > 14 else '',
            'ALIQ_COFINS_QUANT': campos[15] if len(campos) > 15 else '',
            'VL_COFINS': campos[16] if len(campos) > 16 else '',
            'COD_CTA': campos[17] if len(campos) > 17 else '',
            'INFO_COMPL': campos[18] if len(campos) > 18 else '',
        }
        return registro
    return None

# Função para ler o arquivo e processar todos os registros C175
def processar_arquivo_sped(arquivo):
    registros = []
    num_doc = None  # Variável para armazenar NUM_DOC
    ser = None # Variável para armazenar SER

    with open(arquivo, 'r') as f:
        for linha in f:
            if linha.startswith('|C100|'):
                campos = linha.split('|')
                num_doc = campos[8],
                ser = campos[7]

            elif linha.startswith('|C175|'):
                registro = processa_registro_c175(linha)
                if registro:
                    registro['NUM_DOC'] = num_doc # Adiciona NUM_DOC ao registro C175
                    registro['SER'] = ser # Adiciona SER ao registro C175
                    registros.append(registro)

    return registros

# Função principal
if __name__ == '__main__':
    # Obtém o diretório do script
    script_dir = os.path.dirname(os.path.realpath(__file__))

    # Caminho do arquivo TXT
    arquivo_txt = os.path.join(script_dir, 'sped.txt')

    # Processa o arquivo TXT
    registros_c175 = processar_arquivo_sped(arquivo_txt)

    # Cria um DataFrame do pandas com os registros
    df = pd.DataFrame(registros_c175)

    # Caminho do arquivo XLSX de saída
    arquivo_xlsx = os.path.join(script_dir, 'sped.xlsx')

    # Exporta o DataFrame para um arquivo XLSX
    df.to_excel(arquivo_xlsx, index=False)

    print(f"Arquivo XLSX exportado com sucesso para: {arquivo_xlsx}")