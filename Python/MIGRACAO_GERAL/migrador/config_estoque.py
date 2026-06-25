"""Configuração do migrador de ESTOQUE: esquema do template + layout de mapeamento.

Destino = aba TEMPLATE_ESTOQUE (41 colunas). Origem = aba ESTOQUE_DBF (export DBF,
245 colunas).

Sobre confiança do mapeamento:
  - Identificação, preços, estoque e unidade: ALTA confiança (nomes batem nos dados).
  - Campos fiscais (CST/PIS/COFINS/NCM/CEST/IPI): mapeados por melhor correspondência
    de nome; REVISE os marcados com "# (?)" — vários campos de crédito/natureza de
    receita estão vazios na origem e podem ter outra coluna de origem no seu ERP.
"""

from __future__ import annotations

ESTOQUE_COLUMNS: list[str] = [
    "ID", "TIPO", "COMPOSTO", "CODIGO", "REFERENCIA", "PRODUTO", "UNIDADE",
    "PCO_COMPRA", "PCO_CUSTO", "MARGEM_LC", "PCO_VENDA", "ESTOQUE", "MINIMO",
    "PESO", "PESO_L", "CUBAGEM", "FAT_CONVER", "GRUPO", "COD_MARCA", "COD_NCM",
    "CEST", "NUM_FABRIC", "COMISSAO", "INATIVO", "LOCALIZA", "COD_LOCALIZA",
    "APLICACAO", "APLICACAO2", "CST", "ICMS", "FCP_ALIQ", "CST_IPI", "IPI",
    "CST_PC_SAIDA", "CST_PC_ENTRADA", "ALIQPIS", "ALIQCOFINS", "NAT_REC",
    "COD_CRED", "COD_REC_PIS", "COD_REC_COFINS",
]

# ID e COD_MARCA são preenchidos pelo pipeline (sequencial / tabela de marcas);
# por isso entram como const "" aqui e são sobrescritos depois.
LAYOUT_ESTOQUE: list[dict] = [
    {"col_destino": "ID",            "const": ""},                              # gerado: sequencial
    {"col_destino": "TIPO",          "col_origem": "TIPOPROD"},                 # (?) tipo de produto
    {"col_destino": "COMPOSTO",      "col_origem": "P_COMPOSTO", "transform": "bool_sn"},
    {"col_destino": "CODIGO",        "col_origem": "CODIGO"},
    {"col_destino": "REFERENCIA",    "col_origem": "CODREFER",   "transform": "upper_strip"},
    {"col_destino": "PRODUTO",       "col_origem": "PRODUTO",    "transform": "upper_strip"},
    {"col_destino": "UNIDADE",       "col_origem": "UNIDADE",    "transform": "unidade_norm"},
    {"col_destino": "PCO_COMPRA",    "col_origem": "ULTPCCOMPR", "transform": "number_br"},
    {"col_destino": "PCO_CUSTO",     "col_origem": "PCO_CUSTO",  "transform": "number_br"},
    {"col_destino": "MARGEM_LC",     "col_origem": "MARGEM_LC",  "transform": "number_br"},
    {"col_destino": "PCO_VENDA",     "col_origem": "PCO_VENDA",  "transform": "number_br"},
    {"col_destino": "ESTOQUE",       "col_origem": "ESTOQUE",    "transform": "number_br"},
    {"col_destino": "MINIMO",        "col_origem": "MINIMO",     "transform": "number_br"},
    {"col_destino": "PESO",          "col_origem": "PESO",       "transform": "number_br"},
    {"col_destino": "PESO_L",        "col_origem": "PESO_LIQ",   "transform": "number_br"},
    {"col_destino": "CUBAGEM",       "const": "0"},                             # sem origem clara
    {"col_destino": "FAT_CONVER",    "col_origem": "FAT_CONVER", "transform": "number_br"},
    {"col_destino": "GRUPO",         "col_origem": "GRUPO"},
    {"col_destino": "COD_MARCA",     "const": ""},                              # gerado: tabela de marcas
    {"col_destino": "COD_NCM",       "col_origem": "COD_NCM"},
    {"col_destino": "CEST",          "col_origem": "CEST"},
    {"col_destino": "NUM_FABRIC",    "col_origem": "NUM_FABRI"},
    {"col_destino": "COMISSAO",      "col_origem": "COMISSAO",   "transform": "number_br"},
    {"col_destino": "INATIVO",       "col_origem": "INATIVO",    "transform": "bool_sn"},
    {"col_destino": "LOCALIZA",      "col_origem": "LOCALIZA"},
    {"col_destino": "COD_LOCALIZA",  "const": ""},                              # sem origem clara
    {"col_destino": "APLICACAO",     "col_origem": "APLICACAO"},
    {"col_destino": "APLICACAO2",    "const": ""},
    {"col_destino": "CST",           "col_origem": "CST"},
    {"col_destino": "ICMS",          "col_origem": "ICMS",       "transform": "number_br"},
    {"col_destino": "FCP_ALIQ",      "col_origem": "FCP_ALIQ",   "transform": "number_br"},
    {"col_destino": "CST_IPI",       "col_origem": "CST_IPI"},
    {"col_destino": "IPI",           "col_origem": "IPI",        "transform": "number_br"},
    {"col_destino": "CST_PC_SAIDA",  "col_origem": "CST_PIS"},                  # (?) CST PIS/COFINS saída
    {"col_destino": "CST_PC_ENTRADA","col_origem": "CSTPISENT"},               # (?) CST PIS/COFINS entrada
    {"col_destino": "ALIQPIS",       "col_origem": "ALIQPIS",    "transform": "number_br"},
    {"col_destino": "ALIQCOFINS",    "col_origem": "ALIQCOFINS", "transform": "number_br"},
    {"col_destino": "NAT_REC",       "col_origem": "NAT_REC"},                  # (?) vazio na origem
    {"col_destino": "COD_CRED",      "col_origem": "CODCRED_PC"},               # (?) vazio na origem
    {"col_destino": "COD_REC_PIS",   "const": ""},                             # (?) sem origem clara
    {"col_destino": "COD_REC_COFINS","const": ""},                             # (?) sem origem clara
]
