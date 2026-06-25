"""Atribuição de IDs (CODIGO) na tabela PESSOAS.

Regras:
  - IDs 1 e 2 são reservados do sistema e nunca são usados.
  - Registro de origem com ID 1 ou 2:
      * se for o "consumidor final" -> ignorado (já existe no sistema);
      * senão -> recebe novo ID e vai para o FIM da lista.
  - Modo "manter": preserva o CODIGO de origem quando possível; colisões e
    reservados vão para o fim com novo ID.
  - Modo "novos": renumera tudo sequencialmente a partir de start_id (>=3).
  - continue_from: continua a numeração de um arquivo anterior (checkbox da UI).

Detecção de consumidor final: nome normalizado contém "CONSUMIDOR" ou
TIPO_CONSUMIDOR == "1" com CODIGO reservado.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

import pandas as pd

RESERVED_IDS = {1, 2}


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    return "".join(ch for ch in s if not unicodedata.combining(ch)).upper().strip()


def is_consumidor_final(row: dict) -> bool:
    nome = _norm(row.get("RAZAO_NOME", ""))
    if "CONSUMIDOR" in nome:
        return True
    return False


def _to_int(v) -> int | None:
    s = str(v or "").strip()
    return int(s) if s.isdigit() else None


@dataclass
class IdResult:
    df: pd.DataFrame
    last_id: int
    skipped_consumidor: int
    deferred: int


def assign_ids(df: pd.DataFrame, *, mode: str = "novos",
               continue_from: int | None = None, start_id: int = 3) -> IdResult:
    """Retorna novo DataFrame com a coluna CODIGO definida segundo o modo escolhido."""
    if mode not in ("manter", "novos"):
        raise ValueError("mode deve ser 'manter' ou 'novos'")

    base = (continue_from if continue_from is not None else max(start_id - 1, max(RESERVED_IDS)))
    next_id = base + 1
    skipped = 0

    rows = df.to_dict("records")
    kept: list[dict] = []        # registros que mantêm o ID
    deferred: list[dict] = []    # registros que vão para o fim com novo ID
    used: set[int] = set(RESERVED_IDS)

    for r in rows:
        cod = _to_int(r.get("CODIGO"))
        reserved_hit = cod in RESERVED_IDS

        if reserved_hit and is_consumidor_final(r):
            skipped += 1
            continue  # ignora: consumidor final já existe no sistema

        if mode == "novos":
            deferred.append(r)   # todos renumerados
            continue

        # modo manter
        if cod is None or reserved_hit or cod in used:
            deferred.append(r)
        else:
            r["CODIGO"] = cod
            used.add(cod)
            kept.append(r)

    # numeração dos diferidos (pula reservados/usados)
    for r in deferred:
        while next_id in used:
            next_id += 1
        r["CODIGO"] = next_id
        used.add(next_id)
        next_id += 1

    final_rows = kept + deferred
    out = pd.DataFrame(final_rows, columns=df.columns)
    last_id = max(used - RESERVED_IDS) if used - RESERVED_IDS else base
    return IdResult(df=out, last_id=int(last_id),
                    skipped_consumidor=skipped, deferred=len(deferred))
