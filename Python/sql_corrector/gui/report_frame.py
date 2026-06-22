# -*- coding: utf-8 -*-
"""
gui/report_frame.py

Aba "Relatório": equivalente ao modo @RELATORIO_OU_CORRECAO = 'R' do script
original. Executa o SELECT (somente leitura) e mostra os resultados em uma
grade, com exportação para CSV/Excel.
"""

import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import query_builder as qb
from db_connection import ConnectionManager
from gui.threading_utils import run_in_background

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False


class ReportFrame(ttk.Frame):
    def __init__(self, master, connection_manager: ConnectionManager, config_frame):
        super().__init__(master, padding=10)
        self.cm = connection_manager
        self.config_frame = config_frame
        self._columns = []
        self._rows = []

        self._build_ui()

    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 8))

        ttk.Label(top, text="Limite de linhas (proteção de desempenho, 0 = sem limite):").pack(side="left")
        self.var_limit = tk.StringVar(value="5000")
        ttk.Entry(top, textvariable=self.var_limit, width=8).pack(side="left", padx=6)

        self.btn_run = ttk.Button(top, text="Gerar relatório", command=self._on_run)
        self.btn_run.pack(side="left", padx=10)
        ttk.Button(top, text="Ver SQL gerado", command=self._on_view_sql).pack(side="left", padx=4)
        ttk.Button(top, text="Exportar CSV...", command=self._on_export_csv).pack(side="left", padx=4)
        self.btn_xlsx = ttk.Button(top, text="Exportar Excel...", command=self._on_export_xlsx)
        self.btn_xlsx.pack(side="left", padx=4)
        if not HAS_OPENPYXL:
            self.btn_xlsx.configure(state="disabled")

        self.lbl_status = ttk.Label(self, text="Pronto.")
        self.lbl_status.pack(fill="x", pady=(0, 6))

        # grade de resultados
        frm_grid = ttk.Frame(self)
        frm_grid.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(frm_grid, show="headings")
        vsb = ttk.Scrollbar(frm_grid, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(frm_grid, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        frm_grid.rowconfigure(0, weight=1)
        frm_grid.columnconfigure(0, weight=1)

    # ------------------------------------------------------------ ações
    def _get_validated_config(self):
        cfg, errors = self.config_frame.get_config()
        if errors:
            messagebox.showwarning("Configuração incompleta", "\n".join(errors))
            return None
        return cfg

    def _current_limit(self):
        try:
            n = int(self.var_limit.get().strip() or 0)
        except ValueError:
            n = 0
        return max(n, 0)

    def _build_sql(self):
        cfg = self._get_validated_config()
        if cfg is None:
            return None, None
        sql, params = qb.build_report_query(cfg)
        limit = self._current_limit()
        if limit > 0:
            sql = sql.replace("SELECT\n", f"SELECT TOP {limit}\n", 1)
        return sql, params

    def _on_view_sql(self):
        sql, params = self._build_sql()
        if sql is None:
            return
        self._show_sql_dialog("SQL do Relatório", qb.format_sql_preview(sql, params))

    def _show_sql_dialog(self, title, text):
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry("760x520")
        txt = tk.Text(win, wrap="none")
        txt.insert("1.0", text)
        txt.configure(state="disabled")
        vsb = ttk.Scrollbar(win, orient="vertical", command=txt.yview)
        hsb = ttk.Scrollbar(win, orient="horizontal", command=txt.xview)
        txt.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        txt.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        win.rowconfigure(0, weight=1)
        win.columnconfigure(0, weight=1)

    def _on_run(self):
        if not self.cm.is_connected():
            messagebox.showwarning("Sem conexão", "Conecte-se ao SQL Server na aba 'Conexão' antes de gerar o relatório.")
            return
        sql, params = self._build_sql()
        if sql is None:
            return

        self.btn_run.configure(state="disabled")
        self.lbl_status.configure(text="Executando consulta...")

        def work():
            conn = self.cm.get_connection()
            cur = conn.cursor()
            cur.execute(sql, params)
            columns = [d[0] for d in cur.description]
            rows = cur.fetchall()
            return columns, rows

        def done(result):
            columns, rows = result
            self._populate_grid(columns, rows)
            self.btn_run.configure(state="normal")
            self.lbl_status.configure(text=f"{len(rows)} linha(s) retornada(s).")

        def err(exc, tb):
            self.btn_run.configure(state="normal")
            self.lbl_status.configure(text="Erro ao executar a consulta.")
            messagebox.showerror("Erro ao executar relatório", str(exc))

        run_in_background(self, work, done, err)

    def _populate_grid(self, columns, rows):
        self._columns = columns
        self._rows = rows

        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="w", stretch=False)

        for row in rows:
            values = ["" if v is None else v for v in row]
            self.tree.insert("", "end", values=values)

    def _on_export_csv(self):
        if not self._rows:
            messagebox.showinfo("Exportar CSV", "Não há resultados para exportar. Gere o relatório primeiro.")
            return
        path = filedialog.asksaveasfilename(
            title="Exportar CSV", defaultextension=".csv", filetypes=[("CSV", "*.csv")]
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.writer(fh, delimiter=";")
            writer.writerow(self._columns)
            for row in self._rows:
                writer.writerow(["" if v is None else v for v in row])
        messagebox.showinfo("Exportar CSV", f"Arquivo exportado:\n{path}")

    def _on_export_xlsx(self):
        if not HAS_OPENPYXL:
            messagebox.showwarning("Excel não disponível", "Instale o pacote 'openpyxl' para exportar em Excel.")
            return
        if not self._rows:
            messagebox.showinfo("Exportar Excel", "Não há resultados para exportar. Gere o relatório primeiro.")
            return
        path = filedialog.asksaveasfilename(
            title="Exportar Excel", defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")]
        )
        if not path:
            return
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Relatorio"
        ws.append(self._columns)
        for row in self._rows:
            ws.append(["" if v is None else v for v in row])
        wb.save(path)
        messagebox.showinfo("Exportar Excel", f"Arquivo exportado:\n{path}")
