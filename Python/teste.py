import pandas as pd
import os

def filepath(file_name):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    xls_file = file_path = os.path.join(script_dir, file_name)
    global df  # Declare df as global so it can be accessed outside this function
    df = pd.read_excel(xls_file)
    
filepath('teste1.xls')

# Definição dos campos e da tabela
tabela = 'SAIDAS'
campos = [
    "SAIDAS_ID", "ECF_ID", "ORCAMENTOS_ID", "OPERACOES_ID", "CFOP_ID", "SAIDA_NOTA_FISCAL", "SAIDA_NOTA_FISCAL_MODELO",
    "SAIDA_NOTA_FISCAL_SERIE", "SAIDA_NOTA_FISCAL_SUBSERIE", "VENDEDORES_ID", "CLIENTES_ID", "SAIDA_DATA_EMISSAO",
    "SAIDA_DATA_SAIDA", "SAIDA_HORA_EMISSAO", "SAIDA_HORA_SAIDA", "SAIDA_VALOR_BCICMS", "SAIDA_VALOR_ICMS",
    "SAIDA_VALOR_BCICMSST", "SAIDA_VALOR_ICMSST", "SAIDA_VALOR_CREDSN", "SAIDA_VALOR_DESCONTOS", "SAIDA_VALOR_FRETE",
    "SAIDA_VALOR_SEGURO", "SAIDA_VALOR_OUTRAS", "SAIDA_VALOR_PIS", "SAIDA_VALOR_PIS_RET", "SAIDA_VALOR_COFINS",
    "SAIDA_VALOR_COFINS_RET", "SAIDA_VALOR_PRODUTOS", "SAIDA_VALOR_ISS", "SAIDA_VALOR_IPI", "SAIDA_TOTAL",
    "SAIDA_TOTAL_DEVOLVIDO", "SAIDA_TOTAL_SALDO", "SAIDA_TOTAL_TRIB_FED", "SAIDA_TOTAL_TRIBUTOS", "SAIDA_TOTAL_TRIB_EST",
    "SAIDA_TOTAL_TRIB_MUN", "SAIDA_PERCENTUAL_TRIBUTOS", "MODALIDADEFRETE_ID", "TRANSPORTADORAS_ID", "SAIDA_PLACA_VEICULO",
    "SAIDA_QUANTIDADE", "SAIDA_ESPECIE", "SAIDA_MARCA", "SAIDA_UF", "SAIDA_NUMERO", "SAIDA_PESO_BRUTO", "SAIDA_PESO_LIQUIDO",
    "SAIDA_OBSERVACOES", "NFE_TIPO_EMISSAO", "NFE_CHAVE_ACESSO", "NFE_PROTOCOLO_ENVIO", "NFE_DATAHORA_ENVIO",
    "NFE_MOTIVO_ENVIO", "NFE_PROTOCOLO_CANCELAMENTO", "NFE_DATAHORA_CANCELAMENTO", "NFE_MOTIVO_CANCELAMENTO",
    "NFE_REFERENCIADA", "NFE_XML", "SAIDA_CANCELADA", "SAIDA_DATA_CANCELAMENTO", "SAIDA_HORA_CANCELAMENTO", "MODIFICADO",
    "READONLY", "VTFCPUFDEST", "VTICMSUFDEST", "VTICMSUFREMET", "SAIDA_ESTADOS_ID", "SAIDA_UF_EMBARQUE",
    "SAIDA_LOCAL_EMBARQUE", "SAIDA_LOCAL_DESPACHO", "SAIDA_IND_PRESENCA", "SAIDA_IND_FINAL", "NFE_COMPLEMENTAR",
    "MEIOSPAGAMENTOS_ID", "PLANOCONTAS_ID", "CONTASCORRENTES_ID", "CENTROCUSTOS_ID", "CCF", "SAIDA_RNTC", "VFCPST",
    "VFCPSTRET", "VALOR_IPI_DEVOLVIDO", "VALOR_ORIGINAL_FATURA", "VALOR_LIQUIDO_FATURA", "VALOR_TOTAL_FCP_DIFAL",
    "CONSOLIDADO", "SAIDAS_ID_ERP", "NFE_STATUS", "STATUS_PESOS_LB_ALTERADOS", "VALOR_TROCO", "JUSTIFICATIVA_CANCELAMENTO",
    "XML_AUTORIZACAO", "XML_CANCELAMENTO", "NFE_CNF", "RATEAR_VALOR_DESCONT_ACRESC", "RATEAR_VALOR_FRET_SEG_OUT", "DELETADO",
    "IND_INTERMEDIADOR_MARKET", "CNPJ_INTERMEDIADOR_TRANSACAO", "IDENTIFICADOR_INTERMEDIADOR", "BC_ICMS_QUANT_RET",
    "VL_ICMS_MONO_RET"
]

# Função para gerar a instrução INSERT INTO
def gerar_insert(row):
    valores = []
    for val in row:
        if pd.isna(val) or val == '<null>':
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
