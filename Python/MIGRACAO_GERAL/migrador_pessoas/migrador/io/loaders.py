"""Carregamento de arquivos de origem.

Regra de ouro: lê tudo como string e sem interpretar NA. O valor bruto precisa
sobreviver intacto até a etapa de transformação — só lá decidimos o tipo.
"""

from __future__ import annotations

import pandas as pd


def load_table(path: str, *, encoding: str | None = None, sep: str | None = None) -> pd.DataFrame:
    low = path.lower()
    if low.endswith((".xlsx", ".xlsm")):
        return pd.read_excel(path, dtype=str, keep_default_na=False, engine="openpyxl")
    if low.endswith(".xls"):
        return pd.read_excel(path, dtype=str, keep_default_na=False, engine="xlrd")
    enc = encoding or sniff_encoding(path)
    delim = sep or sniff_delimiter(path, enc)
    return pd.read_csv(path, sep=delim, encoding=enc, dtype=str,
                       keep_default_na=False, on_bad_lines="warn")


def sniff_encoding(path: str) -> str:
    raw = open(path, "rb").read(8192)
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            raw.decode(enc)
            return enc
        except UnicodeDecodeError:
            continue
    return "latin-1"


def sniff_delimiter(path: str, enc: str) -> str:
    line = open(path, encoding=enc, errors="replace").readline()
    candidates = ";,\t|"
    return max(candidates, key=lambda c: line.count(c))


def signature(df: pd.DataFrame) -> str:
    """Assinatura das colunas — permite reaplicar um layout salvo a um arquivo novo
    do mesmo sistema e avisar caso as colunas tenham mudado."""
    return "|".join(df.columns)
