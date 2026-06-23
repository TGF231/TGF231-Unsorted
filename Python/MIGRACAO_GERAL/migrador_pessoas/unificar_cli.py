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
from migrador.pipeline.dedup import dedup
from migrador.pipeline.identity import assign_ids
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

    unified = pd.concat([df_cli, df_for], ignore_index=True)
    print(f"Unificado: {len(unified)} linhas")

    deduped, rep = dedup(unified, match_name=match_name)
    print(f"Dedup: {rep.total_in} -> {rep.total_out} "
          f"({rep.grupos_mesclados} grupos mesclados)")

    continue_from = repo.get_last_id() if continuar else None
    idr = assign_ids(deduped, mode=mode, continue_from=continue_from)
    print(f"IDs ({mode}): último={idr.last_id}, "
          f"consumidor ignorado={idr.skipped_consumidor}, diferidos={idr.deferred}")
    repo.set_last_id(idr.last_id)

    write_xlsx(idr.df, out_path)
    print(f"Saída: {out_path}")
    repo.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
