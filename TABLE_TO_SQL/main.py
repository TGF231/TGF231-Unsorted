#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de script SQL (Firebird 2.5) com interface Tkinter + ttkbootstrap.
Suporta: csv, xls, xlsx
Comentários em Português-BR.
"""

import sys
import os
import threading
import queue
import re
from datetime import datetime
from pathlib import Path
import pandas as pd
import multiprocessing
import concurrent.futures

# Tkinter e ttkbootstrap
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as tb
from ttkbootstrap.constants import *

# ---------------------------
# Helpers para formatação SQL (copiados do original)
# ---------------------------


def _sql_escape_string(s: str) -> str:
    """Escapa aspas simples para SQL (duplica as aspas)."""
    return s.replace("'", "''")


def _format_value(val):
    """Formata valor Python/pandas para literal SQL Firebird, com tratamento pt-BR."""
    if pd.isna(val):
        return "NULL"

    if isinstance(val, (pd.Timestamp,)):
        return f"'{val.strftime('%Y-%m-%d')}'"

    if isinstance(val, bool):
        return "1" if val else "0"

    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return str(val)

    s = str(val).strip()
    if not s:
        return "NULL"

    if re.fullmatch(r"-?\d+,\d+", s):
        s = s.replace(",", ".")
        return s

    if re.fullmatch(r"-?\d+", s):
        return s

    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            d = datetime.strptime(s, fmt)
            return f"'{d.strftime('%Y-%m-%d')}'"
        except ValueError:
            pass

    s = _sql_escape_string(s)
    return f"'{s}'"


def _quote_column(col: str) -> str:
    """Coloca aspas duplas no nome da coluna."""
    col = col.strip()
    if col.startswith('"') and col.endswith('"'):
        return col
    return f'"{col}"'


def build_insert_row(args):
    index, columns, values, table = args
    cols_quoted = ", ".join(_quote_column(c) for c in columns)
    vals_fmt = ", ".join(_format_value(v) for v in values)
    stmt = f"INSERT INTO {table} ({cols_quoted}) VALUES ({vals_fmt});"
    return (index, stmt)


def build_update_row(args):
    index, columns, values, table, pk = args
    try:
        pk_idx = columns.index(pk)
    except ValueError:
        raise ValueError("Coluna primaria não encontrada.")
    set_parts = []
    for i, col in enumerate(columns):
        if i == pk_idx:
            continue
        set_parts.append(f"{_quote_column(col)} = {_format_value(values[i])}")
    where_val = _format_value(values[pk_idx])
    stmt = f'UPDATE {table} SET {", ".join(set_parts)} WHERE {_quote_column(pk)} = {where_val};'
    return (index, stmt)


def build_upsert_row(args):
    index, columns, values, table, pk = args
    cols_quoted = ", ".join(_quote_column(c) for c in columns)
    vals_fmt = ", ".join(_format_value(v) for v in values)
    stmt = f"UPDATE OR INSERT INTO {table} ({cols_quoted}) VALUES ({vals_fmt}) MATCHING ({_quote_column(pk)});"
    return (index, stmt)


def generate_script(
    df: pd.DataFrame,
    table_name: str,
    mode: str,
    pk_column: str = None,
    max_workers=None,
):
    """Gera lista de SQL statements mantendo a ordem original do DataFrame."""
    if df is None or df.empty:
        return []

    columns = list(df.columns.astype(str))
    rows = list(df.itertuples(index=False, name=None))
    total = len(rows)

    if max_workers is None:
        max_workers = multiprocessing.cpu_count() or 1

    args_iter = []
    if mode == "insert":
        builder = build_insert_row
        for idx, values in enumerate(rows):
            args_iter.append((idx, columns, values, table_name))
    elif mode == "update":
        if not pk_column:
            raise ValueError("Coluna de chave primária obrigatória para modo update.")
        builder = build_update_row
        for idx, values in enumerate(rows):
            args_iter.append((idx, columns, values, table_name, pk_column))
    elif mode == "upsert":
        if not pk_column:
            raise ValueError("Coluna de chave primária obrigatória para modo upsert.")
        builder = build_upsert_row
        for idx, values in enumerate(rows):
            args_iter.append((idx, columns, values, table_name, pk_column))
    else:
        raise ValueError("Modo desconhecido")

    results = [None] * total

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as exe:
        futures = [exe.submit(builder, a) for a in args_iter]
        for fut in concurrent.futures.as_completed(futures):
            idx, stmt = fut.result()
            results[idx] = stmt

    return results


# ---------------------------
# Classe da interface Tkinter
# ---------------------------


class SqlGeneratorApp(tb.Window):
    def __init__(self):
        super().__init__(themename="cyborg")  # tema Bootstrap
        self.title("Gerador de SQL Firebird 2.5")
        self.geometry("500x300")
        self.resizable(False, False)

        self.df = None  # DataFrame carregado
        self.worker_thread = None
        self.queue = queue.Queue()  # fila para comunicação com a thread
        self.after(100, self.process_queue)  # verifica a fila periodicamente

        self.create_widgets()
        self.center_window()

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def create_widgets(self):
        # Frame principal com padding
        main = tb.Frame(self, padding=10)
        main.pack(fill=BOTH, expand=True)

        # Linha 0: Arquivo de entrada
        row0 = tb.Frame(main)
        row0.pack(fill=X, pady=5)
        tb.Label(row0, text="Arquivo entrada:", width=15, anchor=E).pack(
            side=LEFT, padx=(0, 5)
        )
        self.entry_input = tb.Entry(row0, state="readonly")
        self.entry_input.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        tb.Button(
            row0,
            text="Procurar",
            command=self.choose_input_file,
            bootstyle="primary-outline",
        ).pack(side=LEFT)

        # Linha 1: Nome da tabela
        row1 = tb.Frame(main)
        row1.pack(fill=X, pady=5)
        tb.Label(row1, text="Nome da tabela:", width=15, anchor=E).pack(
            side=LEFT, padx=(0, 5)
        )
        self.entry_table = tb.Entry(row1)
        self.entry_table.pack(side=LEFT, fill=X, expand=True)

        # Linha 2: Modo e chave primária
        row2 = tb.Frame(main)
        row2.pack(fill=X, pady=5)

        tb.Label(row2, text="Função:", width=15, anchor=E).pack(side=LEFT, padx=(0, 5))
        self.combo_mode = tb.Combobox(
            row2,
            values=["INSERT", "UPDATE", "UPDATE OR INSERT"],
            state="readonly",
            width=20,
        )
        self.combo_mode.current(0)
        self.combo_mode.pack(side=LEFT, padx=(0, 10))
        self.combo_mode.bind("<<ComboboxSelected>>", self.mode_changed)

        self.label_pk = tb.Label(row2, text="Chave Primária:")
        self.label_pk.pack(side=LEFT, padx=(0, 5))
        self.combo_pk = tb.Combobox(row2, values=[], state="readonly", width=20)
        self.combo_pk.pack(side=LEFT)
        # Inicialmente invisível
        self.label_pk.pack_forget()
        self.combo_pk.pack_forget()

        # Linha 3: Arquivo de saída
        row3 = tb.Frame(main)
        row3.pack(fill=X, pady=5)
        tb.Label(row3, text="Salvar SQL em:", width=15, anchor=E).pack(
            side=LEFT, padx=(0, 5)
        )
        self.entry_output = tb.Entry(row3, state="readonly")
        self.entry_output.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        tb.Button(
            row3,
            text="Salvar como",
            command=self.choose_output_file,
            bootstyle="primary-outline",
        ).pack(side=LEFT)

        # Linha 4: Botão executar e barra de progresso
        row4 = tb.Frame(main)
        row4.pack(fill=X, pady=10)
        self.btn_executar = tb.Button(
            row4, text="Executar", command=self.execute, bootstyle="success", width=15
        )
        self.btn_executar.pack(side=LEFT, padx=(0, 10))

        self.progress = tb.Progressbar(row4, mode="indeterminate", bootstyle="striped")
        self.progress.pack(side=LEFT, fill=X, expand=True)
        self.progress.pack_forget()  # inicialmente oculto

        # Linha 5: Status
        self.status_label = tb.Label(main, text="", anchor=W, bootstyle="secondary")
        self.status_label.pack(fill=X, pady=5)

    def choose_input_file(self):
        fname = filedialog.askopenfilename(
            title="Selecione o arquivo",
            filetypes=[("Tabelas", "*.csv *.xls *.xlsx"), ("Todos os arquivos", "*.*")],
        )
        if not fname:
            return
        self.entry_input.config(state="normal")
        self.entry_input.delete(0, tk.END)
        self.entry_input.insert(0, fname)
        self.entry_input.config(state="readonly")

        try:
            ext = Path(fname).suffix.lower()
            if ext in [".xls", ".xlsx"]:
                df = pd.read_excel(fname, dtype=object)
            else:
                try:
                    df = pd.read_csv(
                        fname,
                        dtype=object,
                        sep=None,
                        engine="python",
                        encoding="utf-8-sig",
                    )
                except UnicodeDecodeError:
                    df = pd.read_csv(
                        fname,
                        dtype=object,
                        sep=None,
                        engine="python",
                        encoding="latin-1",
                    )
        except Exception as e:
            messagebox.showerror(
                "Erro ao ler arquivo", f"Não foi possível ler o arquivo:\n{e}"
            )
            return

        # Limpeza de caracteres problemáticos (incluindo BOM)
        def clean_string(x):
            if isinstance(x, str):
                return x.replace("\ufeff", "").replace("\u00a0", " ").replace("Â", "")
            return x

        df = df.map(clean_string)
        df.columns = [
            str(col)
            .strip()
            .replace("\ufeff", "")
            .replace("\u00a0", " ")
            .replace("Â", "")
            for col in df.columns
        ]

        self.df = df
        self.combo_pk.config(values=list(df.columns))
        self.status_label.config(
            text=f"Arquivo carregado: {len(df)} linhas, {len(df.columns)} colunas"
        )

        # Atualiza visibilidade da PK conforme modo atual
        self.mode_changed()

    def choose_output_file(self):
        default_table = self.entry_table.get().strip()
        default_name = f"{default_table}.sql" if default_table else "script.sql"
        fname = filedialog.asksaveasfilename(
            title="Salvar SQL como",
            defaultextension=".sql",
            initialfile=default_name,
            filetypes=[("Arquivo SQL", "*.sql"), ("Todos os arquivos", "*.*")],
        )
        if not fname:
            return
        if not fname.lower().endswith(".sql"):
            fname += ".sql"
        self.entry_output.config(state="normal")
        self.entry_output.delete(0, tk.END)
        self.entry_output.insert(0, fname)
        self.entry_output.config(state="readonly")

    def mode_changed(self, event=None):
        mode = self.combo_mode.get()
        show_pk = mode in ("UPDATE", "UPDATE OR INSERT")
        if show_pk:
            self.label_pk.pack(side=LEFT, padx=(0, 5), before=self.combo_pk)
            self.combo_pk.pack(side=LEFT, before=self.label_pk)  # ajuste fino
        else:
            self.label_pk.pack_forget()
            self.combo_pk.pack_forget()

    def execute(self):
        # Validações
        if self.df is None:
            messagebox.showwarning("Aviso", "Selecione primeiro o arquivo de entrada.")
            return
        table = self.entry_table.get().strip()
        if not table:
            messagebox.showwarning("Aviso", "Digite o nome da tabela.")
            return
        out = self.entry_output.get().strip()
        if not out:
            messagebox.showwarning(
                "Aviso", "Selecione o caminho para salvar o arquivo .sql."
            )
            return

        mode_text = self.combo_mode.get()
        if mode_text == "INSERT":
            mode = "insert"
        elif mode_text == "UPDATE":
            mode = "update"
        else:  # "UPDATE OR INSERT"
            mode = "upsert"

        pk = None
        if mode in ("update", "upsert"):
            pk = self.combo_pk.get().strip()
            if not pk:
                messagebox.showwarning("Aviso", "Selecione a coluna de chave primária.")
                return

        # Desabilita botão e mostra progresso
        self.btn_executar.config(state=DISABLED)
        self.progress.pack(side=LEFT, fill=X, expand=True, padx=(10, 0))
        self.progress.start(10)  # animação indeterminada
        self.status_label.config(text="Processando...")

        # Inicia thread
        self.queue = queue.Queue()
        self.worker_thread = threading.Thread(
            target=self._worker,
            args=(self.df, table, mode, pk, self.queue),
            daemon=True,
        )
        self.worker_thread.start()

    def _worker(self, df, table, mode, pk, q):
        """Executa em thread separada."""
        try:
            max_workers = multiprocessing.cpu_count() or 1
            stmts = generate_script(df, table, mode, pk, max_workers)
            q.put(("success", stmts))
        except Exception as e:
            q.put(("error", str(e)))

    def process_queue(self):
        """Verifica a fila e atualiza a GUI."""
        try:
            while True:
                msg = self.queue.get_nowait()
                if msg[0] == "success":
                    stmts = msg[1]
                    self._on_success(stmts)
                elif msg[0] == "error":
                    self._on_error(msg[1])
        except queue.Empty:
            pass
        finally:
            self.after(100, self.process_queue)

    def _on_success(self, stmts):
        """Chamado quando a geração termina com sucesso."""
        out_path = self.entry_output.get()
        try:
            with open(out_path, "w", encoding="utf-8") as f:
                for s in stmts:
                    f.write(s + "\n")
            self.status_label.config(text=f"Concluído. {len(stmts)} instruções salvas.")
            messagebox.showinfo("Concluído", f"Arquivo salvo em:\n{out_path}")
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))
            self.status_label.config(text="Erro ao salvar arquivo.")
        finally:
            self._finish()

    def _on_error(self, msg):
        messagebox.showerror("Erro", msg)
        self.status_label.config(text="Erro durante geração.")
        self._finish()

    def _finish(self):
        """Restaura a interface após a conclusão/erro."""
        self.progress.stop()
        self.progress.pack_forget()
        self.btn_executar.config(state=NORMAL)
        self.worker_thread = None


# ---------------------------
# Ponto de entrada
# ---------------------------


def main():
    app = SqlGeneratorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
