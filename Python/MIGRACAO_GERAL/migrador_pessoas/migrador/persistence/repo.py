"""Persistência SQLite: layouts reutilizáveis + log de transformação (auditoria)."""

from __future__ import annotations

import json
import sqlite3

from ..mapping.model import Layout, MappingRule
from ..pipeline.runner import LogEntry

SCHEMA = """
CREATE TABLE IF NOT EXISTS layout (
    id               INTEGER PRIMARY KEY,
    nome             TEXT UNIQUE NOT NULL,
    fonte_assinatura TEXT,
    criado_em        TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS mapeamento (
    id            INTEGER PRIMARY KEY,
    layout_id     INTEGER NOT NULL REFERENCES layout(id) ON DELETE CASCADE,
    ordem         INTEGER DEFAULT 0,
    col_origem    TEXT,
    col_destino   TEXT NOT NULL,
    transform_id  TEXT,
    const_val     TEXT
);
CREATE TABLE IF NOT EXISTS transform_log (
    id            INTEGER PRIMARY KEY,
    run_id        TEXT NOT NULL,
    linha_origem  INTEGER,
    col_origem    TEXT,
    valor_bruto   TEXT,
    col_destino   TEXT,
    valor_final   TEXT,
    transform_id  TEXT,
    needs_review  INTEGER DEFAULT 0,
    nota          TEXT
);
CREATE INDEX IF NOT EXISTS ix_log_run ON transform_log(run_id);
CREATE INDEX IF NOT EXISTS ix_log_review ON transform_log(needs_review);
CREATE TABLE IF NOT EXISTS settings (
    chave TEXT PRIMARY KEY,
    valor TEXT
);
"""


class Repo:
    def __init__(self, db_path: str = "migrador.db"):
        self.cx = sqlite3.connect(db_path)
        self.cx.execute("PRAGMA foreign_keys = ON")
        self.cx.executescript(SCHEMA)

    # ── Layouts ───────────────────────────────────────────────────────────────
    def save_layout(self, layout: Layout) -> int:
        cur = self.cx.execute(
            "INSERT INTO layout(nome, fonte_assinatura) VALUES (?,?) "
            "ON CONFLICT(nome) DO UPDATE SET fonte_assinatura=excluded.fonte_assinatura",
            (layout.nome, layout.fonte_assinatura),
        )
        lid = self.cx.execute("SELECT id FROM layout WHERE nome=?", (layout.nome,)).fetchone()[0]
        self.cx.execute("DELETE FROM mapeamento WHERE layout_id=?", (lid,))
        self.cx.executemany(
            "INSERT INTO mapeamento(layout_id,ordem,col_origem,col_destino,transform_id,const_val) "
            "VALUES (?,?,?,?,?,?)",
            [(lid, i, r.col_origem, r.col_destino, r.transform, r.const)
             for i, r in enumerate(layout.rules)],
        )
        self.cx.commit()
        return lid

    def list_layouts(self) -> list[str]:
        return [r[0] for r in self.cx.execute("SELECT nome FROM layout ORDER BY nome")]

    def load_layout(self, nome: str) -> Layout | None:
        row = self.cx.execute(
            "SELECT id, fonte_assinatura FROM layout WHERE nome=?", (nome,)).fetchone()
        if not row:
            return None
        lid, assinatura = row
        rules = [
            MappingRule(col_destino=cd, col_origem=co, transform=tf, const=cv)
            for co, cd, tf, cv in self.cx.execute(
                "SELECT col_origem,col_destino,transform_id,const_val FROM mapeamento "
                "WHERE layout_id=? ORDER BY ordem", (lid,))
        ]
        return Layout(nome=nome, rules=rules, fonte_assinatura=assinatura or "")

    # ── Log ───────────────────────────────────────────────────────────────────
    def save_log(self, entries: list[LogEntry]) -> None:
        self.cx.executemany(
            "INSERT INTO transform_log(run_id,linha_origem,col_origem,valor_bruto,"
            "col_destino,valor_final,transform_id,needs_review,nota) VALUES (?,?,?,?,?,?,?,?,?)",
            [(e.run_id, e.linha_origem, e.col_origem, e.valor_bruto, e.col_destino,
              e.valor_final, e.transform_id, int(e.needs_review), e.nota) for e in entries],
        )
        self.cx.commit()

    def review_queue(self, run_id: str) -> list[tuple]:
        return self.cx.execute(
            "SELECT linha_origem,col_origem,valor_bruto,col_destino,valor_final,nota "
            "FROM transform_log WHERE run_id=? AND needs_review=1 ORDER BY linha_origem",
            (run_id,)).fetchall()

    # ── Settings (memória do último ID gerado) ─────────────────────────────────
    def get_last_id(self) -> int | None:
        row = self.cx.execute("SELECT valor FROM settings WHERE chave='last_id'").fetchone()
        return int(row[0]) if row and str(row[0]).isdigit() else None

    def set_last_id(self, value: int) -> None:
        self.cx.execute(
            "INSERT INTO settings(chave,valor) VALUES ('last_id',?) "
            "ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor", (str(value),))
        self.cx.commit()

    def close(self):
        self.cx.close()
