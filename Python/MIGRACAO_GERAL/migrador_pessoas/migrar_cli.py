"""Migração headless (sem UI) — útil para validar layouts e gerar números reais.

Uso:
    python migrar_cli.py CLIENTES.CSV "CLIENTES -> PESSOAS" saida.xlsx
"""

from __future__ import annotations

import sys

from migrador.config import DEFAULT_LAYOUTS
from migrador.io.loaders import load_table, signature
from migrador.io.writer import write_xlsx
from migrador.mapping.model import Layout
from migrador.persistence.repo import Repo
from migrador.pipeline.runner import run_migration


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print(__doc__)
        return 1
    src_path, layout_nome, out_path = argv[1], argv[2], argv[3]

    df = load_table(src_path)
    if layout_nome not in DEFAULT_LAYOUTS:
        print("Layouts disponíveis:", list(DEFAULT_LAYOUTS))
        return 1
    layout = Layout.from_dicts(layout_nome, DEFAULT_LAYOUTS[layout_nome], signature(df))

    result = run_migration(df, layout)

    repo = Repo("migrador.db")
    repo.save_layout(layout)
    repo.save_log(result.log)

    write_xlsx(result.df_destino, out_path)

    s = result.stats()
    print(f"run_id={result.run_id}")
    print(f"linhas migradas : {s['linhas']}")
    print(f"células no log  : {s['celulas_log']}")
    print(f"para revisar    : {s['para_revisar']}")
    print(f"saída           : {out_path}")
    repo.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
