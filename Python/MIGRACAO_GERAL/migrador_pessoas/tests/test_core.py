"""Testes de fumaça do núcleo (não exigem PyQt6).

    python -m pytest tests/ -q      (ou)      python tests/test_core.py
"""

from __future__ import annotations

import pandas as pd

from migrador.config import DEFAULT_LAYOUTS, PESSOAS_COLUMNS
from migrador.mapping.model import Layout
from migrador.pipeline.runner import run_migration
from migrador.transforms.address import classify_address, parse_address
from migrador.transforms.documents import valid_cpf, valid_cnpj


def test_classify():
    assert classify_address("RUA DAS FLORES") == "urbano"
    assert classify_address("ZONA RURAL") == "rural_rodovia"
    assert classify_address("BR 262 KM 132") == "rural_rodovia"
    assert classify_address("CASA 21") != "rural_rodovia"      # não é falso positivo de rodovia
    assert classify_address("") == "vazio"


def test_decimal_comma_protected():
    p = parse_address("BR 259 KM 40,5")
    assert p.localidade_extra is None                          # não dividiu na vírgula decimal
    p2 = parse_address("RUA LAJEDAO,POSTO DA MATA")
    assert p2.logradouro == "RUA LAJEDAO"
    assert p2.localidade_extra == "POSTO DA MATA"


def test_doc_validators():
    assert valid_cpf("529.982.247-25")
    assert not valid_cpf("111.111.111-11")
    assert valid_cnpj("11.222.333/0001-81")


def test_dedup_merges_cadastro():
    from migrador.pipeline.dedup import dedup
    df = pd.DataFrame([
        {"CODIGO": "1", "RAZAO_NOME": "JOAO SILVA", "CPF": "529.982.247-25",
         "TIPO_CADASTRO": "C", "EMAIL": ""},
        {"CODIGO": "9", "RAZAO_NOME": "JOÃO SILVA", "CPF": "52998224725",
         "TIPO_CADASTRO": "F", "EMAIL": "j@x.com"},
    ])
    out, rep = dedup(df)
    assert rep.total_out == 1
    assert out.iloc[0]["TIPO_CADASTRO"] == "CF"      # cliente + fornecedor combinados
    assert out.iloc[0]["EMAIL"] == "j@x.com"         # preencheu vazio do sobrevivente


def test_id_rules():
    from migrador.pipeline.identity import assign_ids
    df = pd.DataFrame([
        {"CODIGO": "1", "RAZAO_NOME": "PESSOA REAL"},
        {"CODIGO": "1", "RAZAO_NOME": "CONSUMIDOR FINAL"},
        {"CODIGO": "5", "RAZAO_NOME": "WARLEY"},
    ])
    r = assign_ids(df, mode="manter")
    ids = r.df["CODIGO"].tolist()
    assert 1 not in ids and 2 not in ids             # reservados nunca usados
    assert 5 in ids                                  # id válido mantido
    assert r.skipped_consumidor == 1                 # consumidor final ignorado


def test_full_migration():
    df = pd.DataFrame([
        {"CODIGO": "1", "TIPOPESSOA": "F", "NOME": "joão", "ENDERECO": "RUA X,VILA Y",
         "NUM_END": "0", "CEP": "39680000", "DATA_NASC": "01/02/1990", "CPF": "52998224725"},
    ])
    layout = Layout.from_dicts("CLIENTES -> PESSOAS", DEFAULT_LAYOUTS["CLIENTES -> PESSOAS"])
    res = run_migration(df, layout)
    assert list(res.df_destino.columns) == PESSOAS_COLUMNS
    out = res.df_destino.iloc[0]
    assert out["RAZAO_NOME"] == "JOÃO"
    assert out["CEP"] == "39680-000"
    assert out["NUM_END"] == ""                                # '0' -> vazio
    assert out["DATA_NASC"] == "1990-02-01"
    assert len(res.review_items) >= 1                          # endereço com vírgula -> revisar


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("todos os testes passaram")
