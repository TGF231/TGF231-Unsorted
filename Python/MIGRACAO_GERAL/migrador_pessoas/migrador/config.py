"""Configuração central: esquema de destino e layouts padrão.

O esquema PESSOAS tem 29 colunas (conferido no PESSOAS_FINAL.xlsx).
Os layouts padrão codificam o mapeamento origem->destino das duas fontes,
servindo de ponto de partida que o usuário pode editar e salvar na UI.
"""

from __future__ import annotations

# ── Esquema de destino (ordem das colunas do PESSOAS_FINAL.xlsx) ──────────────
PESSOAS_COLUMNS: list[str] = [
    "CODIGO", "TIPOPESSOA", "TIPO_CADASTRO", "RAZAO_NOME", "FANTASIA_APELIDO",
    "ENDERECO", "COMPLEMENT", "NUM_END", "BAIRRO", "CIDADE", "CEP",
    "TELEFONE", "CELULAR", "CNPJ", "CPF", "INSCRICAO", "IDENTIDADE",
    "TIPO_IE", "TIPO_CONSUMIDOR", "DATA_NASC", "PAI", "MAE", "CADASTRO",
    "LIMITE_CR1", "BLOQUEADO", "OBS", "EMAIL", "EMAIL2", "CONTATO",
]

# ── Estrutura de uma regra de mapeamento ──────────────────────────────────────
# col_destino : coluna do esquema PESSOAS
# col_origem  : coluna da fonte (None quando o valor vem de constante/transform especial)
# transform   : id de uma transform registrada (None = cópia direta)
# const       : valor fixo (usado quando não há col_origem)
#
# Layouts são listas dessas regras. A UI permite editá-las e o Repo as persiste.

LAYOUT_CLIENTES: list[dict] = [
    {"col_destino": "CODIGO",          "col_origem": "CODIGO"},
    {"col_destino": "TIPOPESSOA",      "col_origem": "TIPOPESSOA"},
    {"col_destino": "TIPO_CADASTRO",   "const": "C"},                         # C = Cliente
    {"col_destino": "RAZAO_NOME",      "col_origem": "NOME",      "transform": "upper_strip"},
    {"col_destino": "FANTASIA_APELIDO","col_origem": "APELIDO",   "transform": "upper_strip"},
    {"col_destino": "ENDERECO",        "col_origem": "ENDERECO",  "transform": "address_split"},
    {"col_destino": "COMPLEMENT",      "col_origem": "COMPLEMENT","transform": "upper_strip"},
    {"col_destino": "NUM_END",         "col_origem": "NUM_END",   "transform": "num_end"},
    {"col_destino": "BAIRRO",          "col_origem": "BAIRRO",    "transform": "upper_strip"},
    {"col_destino": "CIDADE",          "col_origem": "CIDADE",    "transform": "upper_strip"},
    {"col_destino": "CEP",             "col_origem": "CEP",       "transform": "cep_format"},
    {"col_destino": "TELEFONE",        "col_origem": "TELEFONE",  "transform": "phone_digits"},
    {"col_destino": "CELULAR",         "col_origem": "MOBILE",    "transform": "phone_digits"},
    {"col_destino": "CNPJ",            "col_origem": "CNPJ",      "transform": "doc_validate"},
    {"col_destino": "CPF",             "col_origem": "CPF",       "transform": "doc_validate"},
    {"col_destino": "INSCRICAO",       "col_origem": "INSCRICAO"},
    {"col_destino": "IDENTIDADE",      "col_origem": "IDENTIDADE"},
    {"col_destino": "TIPO_IE",         "col_origem": "TIPO_IE"},
    {"col_destino": "TIPO_CONSUMIDOR", "const": ""},
    {"col_destino": "DATA_NASC",       "col_origem": "DATA_NASC", "transform": "date_parse"},
    {"col_destino": "PAI",             "col_origem": "PAI",       "transform": "upper_strip"},
    {"col_destino": "MAE",             "col_origem": "MAE",       "transform": "upper_strip"},
    {"col_destino": "CADASTRO",        "col_origem": "CADASTRO",  "transform": "date_parse"},
    {"col_destino": "LIMITE_CR1",      "col_origem": "LIMITE_CR1"},
    {"col_destino": "BLOQUEADO",       "col_origem": "BLOQUEADO", "transform": "bloqueado_norm"},
    {"col_destino": "OBS",             "col_origem": "OBS"},
    {"col_destino": "EMAIL",           "col_origem": "EMAIL",     "transform": "email_clean"},
    {"col_destino": "EMAIL2",          "const": ""},
    {"col_destino": "CONTATO",         "col_origem": "CONJUGE",   "transform": "upper_strip"},
]

LAYOUT_FORNECEDORES: list[dict] = [
    {"col_destino": "CODIGO",          "col_origem": "CODIGO"},
    {"col_destino": "TIPOPESSOA",      "const": "J"},                         # fornecedor -> jurídico
    {"col_destino": "TIPO_CADASTRO",   "const": "F"},                         # F = Fornecedor
    {"col_destino": "RAZAO_NOME",      "col_origem": "RAZAOSOC",  "transform": "upper_strip"},
    {"col_destino": "FANTASIA_APELIDO","col_origem": "NOME",      "transform": "upper_strip"},
    {"col_destino": "ENDERECO",        "col_origem": "ENDERECO",  "transform": "address_split"},
    {"col_destino": "COMPLEMENT",      "col_origem": "COMPLEMENT","transform": "upper_strip"},
    {"col_destino": "NUM_END",         "col_origem": "NUM_END",   "transform": "num_end"},
    {"col_destino": "BAIRRO",          "col_origem": "BAIRRO",    "transform": "upper_strip"},
    {"col_destino": "CIDADE",          "col_origem": "CIDADE",    "transform": "upper_strip"},
    {"col_destino": "CEP",             "col_origem": "CEP",       "transform": "cep_format"},
    {"col_destino": "TELEFONE",        "col_origem": "TELEFONE",  "transform": "phone_digits"},
    {"col_destino": "CELULAR",         "const": ""},
    {"col_destino": "CNPJ",            "col_origem": "CNPJ",      "transform": "doc_validate"},
    {"col_destino": "CPF",             "const": ""},
    {"col_destino": "INSCRICAO",       "col_origem": "INSCRICAO"},
    {"col_destino": "IDENTIDADE",      "const": ""},
    {"col_destino": "TIPO_IE",         "col_origem": "TIPO_IE"},
    {"col_destino": "TIPO_CONSUMIDOR", "const": ""},
    {"col_destino": "DATA_NASC",       "const": ""},
    {"col_destino": "PAI",             "const": ""},
    {"col_destino": "MAE",             "const": ""},
    {"col_destino": "CADASTRO",        "const": ""},
    {"col_destino": "LIMITE_CR1",      "const": ""},
    {"col_destino": "BLOQUEADO",       "const": "N"},
    {"col_destino": "OBS",             "col_origem": "OBS"},
    {"col_destino": "EMAIL",           "col_origem": "EMAIL",     "transform": "email_clean"},
    {"col_destino": "EMAIL2",          "const": ""},
    {"col_destino": "CONTATO",         "col_origem": "NOME_VEN",  "transform": "upper_strip"},
]

DEFAULT_LAYOUTS = {
    "CLIENTES -> PESSOAS": LAYOUT_CLIENTES,
    "FORNECEDORES -> PESSOAS": LAYOUT_FORNECEDORES,
}
