"""Append de fontes num destino acumulado.

Fluxo do usuário: importa CLIENTES (vira o destino), depois importa FORNECEDORES
no mesmo destino. Os fornecedores recebem IDs sequenciais continuando do último
código dos clientes; em seguida o conjunto inteiro é deduplicado e quem aparece
nas duas fontes vira CF (Cliente+Fornecedor).
"""

from __future__ import annotations

import pandas as pd

from .dedup import DedupReport, dedup
from .identity import RESERVED_IDS, assign_ids


def max_code(df: pd.DataFrame | None) -> int:
    if df is None or df.empty or "CODIGO" not in df.columns:
        return max(RESERVED_IDS)
    codes = [int(str(c)) for c in df["CODIGO"] if str(c or "").strip().isdigit()]
    return max(codes) if codes else max(RESERVED_IDS)


def append_source(destino: pd.DataFrame, novo: pd.DataFrame, *,
                  continue_from: int | None = None,
                  match_name: bool = True) -> tuple[pd.DataFrame, DedupReport, int]:
    """Acrescenta `novo` a um `destino` já numerado.

    Ordem que evita buracos na numeração:
      1. descarta os códigos de `novo` (serão sequenciais);
      2. concatena destino + novo e deduplica o conjunto inteiro — quem casa com um
         registro do destino é mesclado (vira CF) e mantém o MENOR código (o do
         destino); quem é realmente novo fica sem código;
      3. atribui códigos sequenciais apenas aos registros sem código, continuando do
         maior código existente (ou de `continue_from`, p/ encadear sessões).
    """
    novo = novo.copy()
    novo["CODIGO"] = ""  # descarta códigos da fonte nova

    combinado = pd.concat([destino, novo], ignore_index=True)
    deduped, report = dedup(combinado, match_name=match_name, keep_code="min")

    base = max_code(deduped)
    if continue_from is not None:
        base = max(base, continue_from)

    idr = assign_ids(deduped, mode="manter", continue_from=base - 1
                     if base >= max(RESERVED_IDS) else None)
    return idr.df, report, max_code(idr.df)
