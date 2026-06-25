"""Escrita do estoque no template, preservando as abas auxiliares.

Copia o arquivo de template e preenche:
  - TEMPLATE_ESTOQUE: os produtos migrados (a partir da linha 2);
  - MARCAS: a tabela de marcas gerada (ID_MARCA, DESCRICAO) + SQL na coluna RESULTADO.
As abas UNIDADES, PADRAO_UNIDADES e DEPARTAMENTOS são mantidas como referência.
"""

from __future__ import annotations

import shutil

import pandas as pd
from openpyxl import load_workbook


def _clear_data_rows(ws, keep_header: int = 1) -> None:
    if ws.max_row > keep_header:
        ws.delete_rows(keep_header + 1, ws.max_row - keep_header)


def write_estoque(template_path: str, out_path: str,
                  df_estoque: pd.DataFrame, df_marcas: pd.DataFrame) -> None:
    shutil.copyfile(template_path, out_path)
    wb = load_workbook(out_path)

    # ── TEMPLATE_ESTOQUE: escreve os produtos sob o cabeçalho existente ──────────
    ws = wb["TEMPLATE_ESTOQUE"]
    headers = [c.value for c in next(ws.iter_rows(max_row=1))]
    _clear_data_rows(ws)
    for r, (_, row) in enumerate(df_estoque.iterrows(), start=2):
        for c, col in enumerate(headers, start=1):
            ws.cell(row=r, column=c, value=row.get(col, ""))

    # ── MARCAS: ID_MARCA | DESCRICAO | RESULTADO(SQL) ───────────────────────────
    if "MARCAS" in wb.sheetnames:
        wm = wb["MARCAS"]
        _clear_data_rows(wm)
        for r, (_, m) in enumerate(df_marcas.iterrows(), start=2):
            idm, desc = int(m["ID_MARCA"]), str(m["DESCRICAO"]).replace("'", "''")
            wm.cell(row=r, column=1, value=idm)
            wm.cell(row=r, column=2, value=desc)
            wm.cell(row=r, column=3, value=(
                f"INSERT INTO MARCAS (ID_MARCA, DESCRICAO) VALUES ({idm}, '{desc}');"))
        wm.cell(row=len(df_marcas) + 2, column=3, value="COMMIT WORK;")

    wb.save(out_path)
    wb.close()
