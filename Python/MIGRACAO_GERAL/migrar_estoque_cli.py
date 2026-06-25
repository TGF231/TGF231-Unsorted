"""Migrador de ESTOQUE: transforma a origem no template.

Uso:
    python migrar_estoque_cli.py Estoque.xlsx ESTOQUE_TEMPLATE.xlsx SAIDA.xlsx [aba_origem]

    aba_origem: nome da aba na origem (default: ESTOQUE_DBF)
"""

from __future__ import annotations

import sys

import pandas as pd

from migrador.io.estoque_writer import write_estoque
from migrador.pipeline.estoque import migrate_estoque


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print(__doc__)
        return 1
    origem, template, saida = argv[1], argv[2], argv[3]
    aba = argv[4] if len(argv) > 4 else "ESTOQUE_DBF"

    df = pd.read_excel(origem, sheet_name=aba, dtype=str, keep_default_na=False)
    print(f"Origem: {len(df)} produtos · {len(df.columns)} colunas")

    er = migrate_estoque(df, template)
    dest = er.result.df_destino
    s = er.result.stats()
    print(f"Migrado: {s['linhas']} linhas · {s['para_revisar']} células p/ revisar")
    print(f"Marcas geradas: {len(er.brands.df)}")

    write_estoque(template, saida, dest, er.brands.df)
    print(f"Saída: {saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
