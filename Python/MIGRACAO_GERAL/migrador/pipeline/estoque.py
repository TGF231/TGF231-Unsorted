"""Pipeline específico do ESTOQUE: tabela de marcas, unidades e orquestração.

O template tem abas auxiliares (UNIDADES, PADRAO_UNIDADES, DEPARTAMENTOS, MARCAS).
Aqui geramos a tabela de MARCAS a partir dos nomes de marca da origem e atribuímos
COD_MARCA, além de carregar a lista de unidades válidas do template.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

import pandas as pd
from openpyxl import load_workbook

from ..config_estoque import ESTOQUE_COLUMNS, LAYOUT_ESTOQUE
from ..mapping.model import Layout
from ..pipeline.runner import MigrationResult, run_migration
from ..transforms.text import UnidadeNorm


def _norm_brand(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    return re.sub(r"\s+", " ", s).strip()


def load_valid_units(template_path: str) -> set[str]:
    """Lê os símbolos válidos da aba PADRAO_UNIDADES do template."""
    wb = load_workbook(template_path, read_only=True, data_only=True)
    units: set[str] = set()
    if "PADRAO_UNIDADES" in wb.sheetnames:
        for row in wb["PADRAO_UNIDADES"].iter_rows(values_only=True):
            # coluna 'Unidade' é a 2ª; ignora cabeçalhos
            if len(row) >= 2 and row[1] and str(row[1]).upper() not in ("UNIDADE",):
                units.add(str(row[1]).strip().upper())
    wb.close()
    return units


@dataclass
class BrandTable:
    df: pd.DataFrame              # colunas: ID_MARCA, DESCRICAO
    by_name: dict[str, int]       # nome_normalizado -> id


def build_brands(df_origem: pd.DataFrame, brand_col: str = "MARCA") -> BrandTable:
    """Gera a tabela de marcas a partir dos nomes distintos (id sequencial >=1)."""
    nomes: list[str] = []
    vistos: set[str] = set()
    for raw in df_origem.get(brand_col, pd.Series([], dtype=str)):
        n = _norm_brand(raw)
        if n and n not in vistos:
            vistos.add(n)
            nomes.append(n)
    nomes.sort()
    by_name = {nome: i for i, nome in enumerate(nomes, start=1)}
    bdf = pd.DataFrame({"ID_MARCA": list(by_name.values()),
                        "DESCRICAO": list(by_name.keys())})
    return BrandTable(df=bdf, by_name=by_name)


@dataclass
class EstoqueResult:
    result: MigrationResult       # destino + log + fila de revisão
    brands: BrandTable


def migrate_estoque(df_origem: pd.DataFrame, template_path: str) -> EstoqueResult:
    """Migra a origem para o esquema do template, atribui ID sequencial,
    resolve COD_MARCA pela tabela de marcas e valida unidades."""
    # 1. unidades válidas do template alimentam o validador
    UnidadeNorm.set_validas(load_valid_units(template_path))

    # 2. tabela de marcas
    brands = build_brands(df_origem)

    # 3. migração coluna a coluna
    layout = Layout.from_dicts("ESTOQUE -> TEMPLATE", LAYOUT_ESTOQUE)
    result = run_migration(df_origem, layout, target_columns=ESTOQUE_COLUMNS)
    dest = result.df_destino

    # 4. ID sequencial (1..N) e COD_MARCA pela marca de origem
    dest["ID"] = range(1, len(dest) + 1)
    marca_orig = df_origem["MARCA"].reset_index(drop=True) if "MARCA" in df_origem.columns \
        else pd.Series([""] * len(dest))
    dest["COD_MARCA"] = [brands.by_name.get(_norm_brand(m), "") for m in marca_orig]

    return EstoqueResult(result=result, brands=brands)
