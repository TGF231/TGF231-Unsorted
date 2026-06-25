"""Unificação completa: migra CLIENTES + FORNECEDORES, deduplica, atribui IDs
e exporta um único PESSOAS.xlsx.

Uso:
    python unificar_cli.py CLIENTES.CSV FORNECEDORES.CSV PESSOAS.xlsx \
        [--ids novos|manter] [--continuar] [--sem-nome]

  --ids        modo de atribuição de ID (default: novos)
  --continuar  continua a numeração a partir do último ID salvo no banco
  --sem-nome   não usa o nome na deduplicação (mais conservador)
"""

from __future__ import annotations

import sys

import pandas as pd

from migrador.config import DEFAULT_LAYOUTS
from migrador.io.loaders import load_table, signature
from migrador.io.writer import write_xlsx
from migrador.mapping.model import Layout
from migrador.persistence.repo import Repo
from migrador.pipeline.runner import run_migration


def _migrate(path: str, layout_nome: str, repo: Repo) -> pd.DataFrame:
    df = load_table(path)
    layout = Layout.from_dicts(layout_nome, DEFAULT_LAYOUTS[layout_nome], signature(df))
    res = run_migration(df, layout)
    repo.save_log(res.log)
    print(f"  {layout_nome}: {res.stats()['linhas']} linhas, "
          f"{res.stats()['para_revisar']} p/ revisar")
    return res.df_destino


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        print(__doc__)
        return 1
    clientes, fornecedores, out_path = argv[1], argv[2], argv[3]
    mode = "manter" if "--ids" in argv and argv[argv.index("--ids") + 1] == "manter" else "novos"
    continuar = "--continuar" in argv
    match_name = "--sem-nome" not in argv

    repo = Repo("migrador.db")
    print("Migrando fontes…")
    df_cli = _migrate(clientes, "CLIENTES -> PESSOAS", repo)
    df_for = _migrate(fornecedores, "FORNECEDORES -> PESSOAS", repo)

    # clientes viram o destino: deduplica ANTES de numerar (evita buracos), depois
    # os fornecedores são acrescentados em sequência
    from migrador.pipeline.dedup import dedup
    from migrador.pipeline.identity import assign_ids
    from migrador.pipeline.merge import append_source

    continue_from = repo.get_last_id() if continuar else None
    df_cli, rep_cli = dedup(df_cli, match_name=match_name, keep_code="min")
    destino = assign_ids(df_cli, mode=mode, continue_from=continue_from).df
    print(f"Clientes no destino: {len(destino)} "
          f"({rep_cli.grupos_mesclados} dedup internos, último ID="
          f"{destino['CODIGO'].astype(int).max()})")

    destino, rep, last_id = append_source(destino, df_for, match_name=match_name)
    print(f"Após append de fornecedores + dedup: {len(destino)} linhas "
          f"({rep.grupos_mesclados} grupos mesclados, último ID={last_id})")
    repo.set_last_id(last_id)

    write_xlsx(destino, out_path)
    print(f"Saída: {out_path}")
    repo.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
