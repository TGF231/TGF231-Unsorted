"""Runner da migração: aplica um Layout a um DataFrame de origem.

Saídas:
  - DataFrame de destino (esquema PESSOAS)
  - log de transformação (rastreabilidade célula a célula)
  - fila de revisão (apenas os itens com needs_review=True)
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field

import pandas as pd

from ..config import PESSOAS_COLUMNS
from ..mapping.model import Layout
from ..transforms import get


@dataclass
class LogEntry:
    run_id: str
    linha_origem: int
    col_origem: str | None
    valor_bruto: str
    col_destino: str
    valor_final: str
    transform_id: str | None
    needs_review: bool
    nota: str


@dataclass
class MigrationResult:
    run_id: str
    df_destino: pd.DataFrame
    log: list[LogEntry] = field(default_factory=list)

    @property
    def review_items(self) -> list[LogEntry]:
        return [e for e in self.log if e.needs_review]

    def stats(self) -> dict:
        return {
            "linhas": len(self.df_destino),
            "celulas_log": len(self.log),
            "para_revisar": len(self.review_items),
        }


def run_migration(df_origem: pd.DataFrame, layout: Layout,
                  target_columns: list[str] | None = None) -> MigrationResult:
    cols = target_columns if target_columns is not None else PESSOAS_COLUMNS
    run_id = uuid.uuid4().hex[:12]
    out_rows: list[dict] = []
    log: list[LogEntry] = []

    for idx, src in df_origem.iterrows():
        row = src.to_dict()
        dest: dict[str, str] = {c: "" for c in cols}

        for rule in layout.rules:
            col_d = rule.col_destino

            # valor por constante
            if rule.const is not None and rule.col_origem is None:
                dest[col_d] = rule.const
                continue

            bruto = str(row.get(rule.col_origem, "") or "") if rule.col_origem else ""
            tf = get(rule.transform)

            if tf is None:
                dest[col_d] = bruto.strip()
                continue

            res = tf.apply(bruto, row)

            # transform que devolve dict estruturado (ex.: address_split) espalha
            # seus campos; o canônico vai para a coluna de destino e o resto ao log
            if isinstance(res.value, dict):
                main = res.value.get(col_d, "")
                dest[col_d] = main if main is not None else ""
                extra_note = "; ".join(
                    f"{k}={v}" for k, v in res.value.items()
                    if k.startswith("_") and v
                )
                nota = (res.note + (" | " + extra_note if extra_note else "")).strip(" |")
            else:
                dest[col_d] = "" if res.value is None else str(res.value)
                nota = res.note

            log.append(LogEntry(
                run_id=run_id, linha_origem=int(idx), col_origem=rule.col_origem,
                valor_bruto=bruto, col_destino=col_d, valor_final=dest[col_d],
                transform_id=rule.transform, needs_review=res.needs_review, nota=nota,
            ))

        out_rows.append(dest)

    df_destino = pd.DataFrame(out_rows, columns=cols)
    return MigrationResult(run_id=run_id, df_destino=df_destino, log=log)
