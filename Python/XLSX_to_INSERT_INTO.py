import pandas as pd
import os

def filepath(file_name):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    xls_file = file_path = os.path.join(script_dir, file_name)
    global df  # Declare df as global so it can be accessed outside this function
    df = pd.read_excel(xls_file)
    
filepath('2.xlsx')

# Definição dos campos e da tabela
tabela = 'SAIDASITENS'
campos = [
    "SAIDASITENS_ID", "SAIDAS_ID", 'PRODUTOS_ID', "CFOP_ID", "CSTICMS_ID", "CSOSN_ID", "SAIDAITEM_QUANTIDADE", "SAIDAITEM_QUANTIDADE_DEVOLVIDA", "SAIDAITEM_PRECO", "SAIDAITEM_VALOR_FRETE", "SAIDAITEM_VALOR_SEGURO", "SAIDAITEM_VALOR_DESCONTO", "SAIDAITEM_VALOR_OUTRAS", "SAIDAITEM_CUSTO", "SAIDAITEM_BCICMS_RED", "SAIDAITEM_VALOR_BCICMS", "SAIDAITEM_ICMS", "SAIDAITEM_VALOR_ICMS", "SAIDAITEM_MVA", "SAIDAITEM_BCICMSST_RED", "SAIDAITEM_VALOR_BCICMSST", "SAIDAITEM_ICMSST", "SAIDAITEM_VALOR_ICMSST", "SAIDAITEM_CREDSN", "SAIDAITEM_VALOR_CREDSN", "CSTIPI_ID", "SAIDAITEM_VALOR_BCIPI", "SAIDAITEM_IPI", "SAIDAITEM_VALOR_IPI", "CSTPIS_ID", "SAIDAITEM_VALOR_BCPIS", "SAIDAITEM_PIS", "SAIDAITEM_VALOR_PIS", "CSTCOFINS_ID", "SAIDAITEM_VALOR_BCCOFINS", "SAIDAITEM_COFINS", "SAIDAITEM_VALOR_COFINS", "SAIDAITEM_TOTAL", "SAIDAITEM_TOTAL_LIQUIDO", "SAIDAITEM_TOTAL_TRIB_FED", "SAIDAITEM_TOTAL_TRIB_EST", "SAIDAITEM_TOTAL_TRIB_MUN", "SAIDAITEM_TOTAL_TRIBUTOS", "SAIDAITEM_VALIDADE", "VENDEDORES_ID", "SAIDAITEM_XPED", "SAIDAITEM_NITEMPED", "ICMSUFDEST", "VBCICMSUFDEST", "PFCPUFDEST", "PICMSUFDEST", "PICMSINTER", "PICMSINTERPART", "VFCPUFDEST", "VICMSUFDEST", "VICMSUFREMET", "COMISSAO_PRODUTO", "SAIDAITENS_NITEM", "ICMS_MODBC", "ICMS_MODBCST", "SAIDAITEM_VFCPST", "SAIDAITEM_VFCPSTRET", "PERCENTUAL_GLP", "PERCENTUAL_GNN", "PERCENTUAL_GNI", "VALOR_PARTIDA_GLP", "PERCENTUAL_DEVOLVIDO", "VALOR_IPI_DEVOLVIDO", "INFORMACOES_ADICIONAIS", "ALIQUOTA_FCP_ST", "VALOR_FCP_DIFAL", "NUMERO_LOTE", "QUANTIDADE_PRODUTO_LOTE", "DATA_FABRICACAO_LOTE", "DATA_VALIDADE_LOTE", "CODIGO_AGREGACAO_LOTE", "PRODUTO_LOTE_ID", "VALOR_BC_ICMS_ST_RETIDO", "VALOR_ICMS_ST_RETIDO", "VALOR_BC_ICMS_ST_DESTINATARIO", "VALOR_ICMS_ST_DESTINATARIO", "UNIDADE_TRIBUTARIA_ID", "QUANTIDADE_TRIBUTAVEL", "FATOR_CONVERSAO_VENDA", "VALOR_TRIBUTARIO", "UNIDADE_COMERCIAL_ID", "CODIGO_FCI", "PERCENT_RED_BC_ICMS_EFETIVO", "VALOR_BC_ICMS_EFETIVO", "ALIQUOTA_ICMS_EFETIVO", "VALOR_ICMS_EFETIVO", "VALOR_BC_FCP_ST_RETIDO", "PERCENTUAL_FCP_ST_RETIDO", "VALOR_ICMS_SUBSTITUTO", "PERCENTUAL_ST", "SAIDAITEM_BC_ICMS_QUANT_RET", "SAIDAITEM_AL_AD_REM_RET", "SAIDAITEM_VL_ICMS_MONO_RET"
]

# Função para gerar a instrução INSERT INTO
def gerar_insert(row):
    valores = []
    for val in row:
        if pd.isna(val) or val == 'null':
            valores.append('NULL')
        elif isinstance(val, str) and ('-' in val or ':' in val):
            valores.append(f"'{val}'")
        elif isinstance(val, str):
            valores.append(f"'{val}'")
        else:
            valores.append(str(val))
    valores_str = ", ".join(valores)
    return f"INSERT INTO {tabela} ({', '.join(campos)}) VALUES ({valores_str});"

# Gerar instruções INSERT INTO para cada linha do DataFrame
instrucoes_sql = df.apply(gerar_insert, axis=1)

# Salvar as instruções em um arquivo .sql
with open('instrucoes.sql', 'w', encoding='utf-8') as f:
    for instrucao in instrucoes_sql:
        f.write(instrucao + '\n')

print("Instruções SQL geradas e salvas em instrucoes.sql")
