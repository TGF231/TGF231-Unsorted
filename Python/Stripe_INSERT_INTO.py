import os
import re

# Lista de campos permitidos
permitidos = [
    "SAIDASITENS_ID", "SAIDAS_ID", "PRODUTOS_ID", "CFOP_ID", "CSTICMS_ID", "CSOSN_ID",
    "SAIDAITEM_QUANTIDADE", "SAIDAITEM_QUANTIDADE_DEVOLVIDA", "SAIDAITEM_PRECO",
    "SAIDAITEM_VALOR_FRETE", "SAIDAITEM_VALOR_SEGURO", "SAIDAITEM_VALOR_DESCONTO",
    "SAIDAITEM_VALOR_OUTRAS", "SAIDAITEM_CUSTO", "SAIDAITEM_BCICMS_RED",
    "SAIDAITEM_VALOR_BCICMS", "SAIDAITEM_ICMS", "SAIDAITEM_VALOR_ICMS", "SAIDAITEM_MVA",
    "SAIDAITEM_BCICMSST_RED", "SAIDAITEM_VALOR_BCICMSST", "SAIDAITEM_ICMSST",
    "SAIDAITEM_VALOR_ICMSST", "SAIDAITEM_CREDSN", "SAIDAITEM_VALOR_CREDSN", "CSTIPI_ID",
    "SAIDAITEM_VALOR_BCIPI", "SAIDAITEM_IPI", "SAIDAITEM_VALOR_IPI", "CSTPIS_ID",
    "SAIDAITEM_VALOR_BCPIS", "SAIDAITEM_PIS", "SAIDAITEM_VALOR_PIS", "CSTCOFINS_ID",
    "SAIDAITEM_VALOR_BCCOFINS", "SAIDAITEM_COFINS", "SAIDAITEM_VALOR_COFINS",
    "SAIDAITEM_TOTAL", "SAIDAITEM_TOTAL_LIQUIDO", "SAIDAITEM_TOTAL_TRIB_FED",
    "SAIDAITEM_TOTAL_TRIB_EST", "SAIDAITEM_TOTAL_TRIB_MUN", "SAIDAITEM_TOTAL_TRIBUTOS",
    "SAIDAITEM_VALIDADE", "VENDEDORES_ID", "SAIDAITEM_XPED", "SAIDAITEM_NITEMPED",
    "ICMSUFDEST", "VBCICMSUFDEST", "PFCPUFDEST", "PICMSUFDEST", "PICMSINTER",
    "PICMSINTERPART", "VFCPUFDEST", "VICMSUFDEST", "VICMSUFREMET", "COMISSAO_PRODUTO",
    "SAIDAITENS_NITEM", "ICMS_MODBC", "ICMS_MODBCST", "SAIDAITEM_VFCPST",
    "SAIDAITEM_VFCPSTRET", "PERCENTUAL_GLP", "PERCENTUAL_GNN", "PERCENTUAL_GNI",
    "VALOR_PARTIDA_GLP", "PERCENTUAL_DEVOLVIDO", "VALOR_IPI_DEVOLVIDO",
    "INFORMACOES_ADICIONAIS", "ALIQUOTA_FCP_ST", "VALOR_FCP_DIFAL", "NUMERO_LOTE",
    "QUANTIDADE_PRODUTO_LOTE", "DATA_FABRICACAO_LOTE", "DATA_VALIDADE_LOTE",
    "CODIGO_AGREGACAO_LOTE", "PRODUTO_LOTE_ID", "VALOR_BC_ICMS_ST_RETIDO",
    "VALOR_ICMS_ST_RETIDO", "VALOR_BC_ICMS_ST_DESTINATARIO", "VALOR_ICMS_ST_DESTINATARIO",
    "UNIDADE_TRIBUTARIA_ID", "QUANTIDADE_TRIBUTAVEL", "FATOR_CONVERSAO_VENDA",
    "VALOR_TRIBUTARIO", "UNIDADE_COMERCIAL_ID", "CODIGO_FCI", "PERCENT_RED_BC_ICMS_EFETIVO",
    "VALOR_BC_ICMS_EFETIVO", "ALIQUOTA_ICMS_EFETIVO", "VALOR_ICMS_EFETIVO",
    "VALOR_BC_FCP_ST_RETIDO", "PERCENTUAL_FCP_ST_RETIDO", "VALOR_ICMS_SUBSTITUTO",
    "PERCENTUAL_ST", "SAIDAITEM_VICMS_DESON", "QUANTIDADE_ENTREGUE", "ID_OBS_CONTRIBUINTE",
    "OBS_CONTRIBUINTE", "ID_OBS_FISCO", "OBS_FISCO", "ENTREGAITEM_ID", "ENTREGA_FUTURA_ST",
    "ENTREGA_FUTURA_IPI", "ENTREGA_OBSERVACAO", "SAIDAITEM_BC_ICMS_QUANT_RET",
    "SAIDAITEM_AL_AD_REM_RET", "SAIDAITEM_VL_ICMS_MONO_RET", "SAIDAITEM_BC_ICMS_MONO",
    "SAIDAITEM_AL_AD_REM", "SAIDAITEM_VL_ICMS_MONO", "SAIDAITEM_BC_ICMS_QUANT_RETEN",
    "SAIDAITEM_AL_AD_REM_RETEN", "SAIDAITEM_VL_ICMS_MONO_RETEN", "SAIDAITEM_RED_AD_REM",
    "SAIDAITEM_VL_ICMS_MONO_OP", "SAIDAITEM_PERCENTUAL_DIF", "SAIDAITEM_VL_ICMS_MONO_DIF"
]

def filtrar_insert_sql(input_file, output_file, campos_permitidos):
    with open(input_file, 'r', encoding='utf-8') as infile, open(output_file, 'w', encoding='utf-8') as outfile:
        content = infile.read()
        
        # Encontrar todos os statements INSERT INTO
        inserts = re.findall(r'INSERT INTO (\w+) \((.+?)\)\s+VALUES\s+\((.+?)\);', content, re.DOTALL)
        
        if not inserts:
            raise ValueError("Nenhum statement INSERT INTO encontrado no arquivo SQL")
        
        for insert in inserts:
            tabela = insert[0]
            campos = insert[1].split(',')
            valores = insert[2].split(',')
            
            # Limpar e emparelhar campos e valores
            campos = [campo.strip() for campo in campos]
            valores = [valor.strip() for valor in valores]
            
            # Filtrar os campos e valores
            campos_filtrados = []
            valores_filtrados = []
            for campo, valor in zip(campos, valores):
                if campo.upper() in campos_permitidos:  # Converter campo para maiúsculas para comparação
                    campos_filtrados.append(campo)
                    valores_filtrados.append(valor)
            
            # Recriar a linha INSERT
            query_filtrada = f"INSERT INTO {tabela} ({', '.join(campos_filtrados)}) VALUES ({', '.join(valores_filtrados)});"
            outfile.write(query_filtrada + "\n")

# Obter o caminho do diretório atual onde o script está localizado
script_dir = os.path.dirname(os.path.abspath(__file__))

# Nome dos arquivos de entrada e saída
input_file = os.path.join(script_dir, 'input.txt')
output_file = os.path.join(script_dir, 'output.txt')

# Chamar a função para filtrar o arquivo
filtrar_insert_sql(input_file, output_file, permitidos)
