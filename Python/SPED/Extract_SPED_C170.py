import os
import pandas as pd

# Função para processar uma linha do arquivo SPED Contribuições e extrair os valores dos campos do registro C170
def processa_registro_c170(linha):
    campos = linha.strip().split('|')

    # Verifica se o registro é do tipo C170
    if campos[1] == 'C170':
        registro = {
            'REG': campos[1],
            'NUM_ITEM': campos[2],
            'COD_ITEM': campos[3],
            'DESCR_COMPL': campos[4],
            'QTD': campos[5],
            'UNID': campos[6],
            'VL_ITEM': campos[7],
            'VL_DESC': campos[8],
            'IND_MOV': campos[9],
            'CST_ICMS': campos[10],
            'CFOP': campos[11],
            'COD_NAT': campos[12],
            'VL_BC_ICMS': campos[13],
            'ALIQ_ICMS': campos[14],
            'VL_ICMS': campos[15],
            'VL_BC_ICMS_ST': campos[16],
            'ALIQ_ST': campos[17],
            'VL_ICMS_ST': campos[18],
            'IND_APUR': campos[19],
            'CST_IPI': campos[20],
            'COD_ENQ': campos[21],
            'VL_BC_IPI': campos[22],
            'ALIQ_IPI': campos[23],
            'VL_IPI': campos[24],
            'CST_PIS': campos[25],
            'VL_BC_PIS': campos[26],
            'ALIQ_PIS': campos[27],
            'QUANT_BC_PIS': campos[28],
            'ALIQ_PIS_QUANT': campos[29],
            'VL_PIS': campos[30],
            'CST_COFINS': campos[31],
            'VL_BC_COFINS': campos[32],
            'ALIQ_COFINS': campos[33],
            'QUANT_BC_COFINS': campos[34],
            'ALIQ_COFINS_QUANT': campos[35],
            'VL_COFINS': campos[36],
            'COD_CTA': campos[37],
        }
        return registro
    return None

# Função para ler o arquivo e processar todos os registros C170
def processar_arquivo_sped(arquivo):
    registros = []

    with open(arquivo, 'r') as f:
        num_doc = None
        ser = None

        for linha in f:
            if linha.startswith('|C100|'):
                campos = linha.split('|')
                num_doc = campos[8].strip()  # Ajusta para armazenar NUM_DOC sem a vírgula extra
                ser = campos[7]

            elif linha.startswith('|C170|'):
                registro = processa_registro_c170(linha)
                if registro:
                    # Adiciona NUM_DOC e SER ao registro
                    registro['NUM_DOC'] = num_doc # type: ignore
                    registro['SER'] = ser # type: ignore
                    registros.append(registro)

    return registros

if __name__ == '__main__':
    import os
    import pandas as pd

    # Obtém o diretório do script
    script_dir = os.path.dirname(os.path.realpath(__file__))

    # Caminho do arquivo TXT
    arquivo_txt = os.path.join(script_dir, 'sped.txt')

    # Processa o arquivo TXT
    registros_c170 = processar_arquivo_sped(arquivo_txt)

    # Cria um DataFrame do pandas com os registros
    df = pd.DataFrame(registros_c170)

    # Reorganiza as colunas para que NUM_DOC e SER fiquem nas posições desejadas
    if 'NUM_DOC' in df.columns and 'SER' in df.columns:
        df = df[['NUM_DOC', 'SER'] + [col for col in df.columns if col not in ['NUM_DOC', 'SER']]]

    # Caminho do arquivo XLSX de saída
    arquivo_xlsx = os.path.join(script_dir, 'sped.xlsx')

    # Exporta o DataFrame para um arquivo XLSX
    df.to_excel(arquivo_xlsx, index=False)

    print(f"Arquivo XLSX exportado com sucesso para: {arquivo_xlsx}")