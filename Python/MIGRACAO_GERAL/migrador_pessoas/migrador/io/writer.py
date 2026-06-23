"""Escrita do resultado final em xlsx."""

from __future__ import annotations

import pandas as pd


def write_xlsx(df: pd.DataFrame, path: str, sheet_name: str = "PESSOAS") -> None:
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        df.to_excel(xw, index=False, sheet_name=sheet_name)
