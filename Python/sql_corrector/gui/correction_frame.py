# -*- coding: utf-8 -*-
"""
gui/correction_frame.py

Aba "Correção": equivalente ao modo @RELATORIO_OU_CORRECAO = 'C' do script
original. Como são comandos UPDATE em dados fiscais, esta aba adiciona
camadas de segurança que NÃO existem no script original:

  1. É necessário rodar uma pré-visualização (COUNT) antes de poder executar.
  2. A execução exige confirmação explícita, digitando uma palavra-chave.
  3. Todos os UPDATEs roda dentro de uma única transação, com ROLLBACK
     automático em caso de erro (o script original não tinha tratamento de
     erro: qualquer falha podia deixar a transação aberta).
  4. Um log detalhado mostra cada comando e quantas linhas foram afetadas.
"""

import queue
import tkinter as tk
from tkinter import ttk, messagebox

import query_builder as qb
from db_connection import ConnectionManager
from gui.threading_utils import run_in_background

CONFIRM_WORD = "CONFIRMAR"


class CorrectionFrame(ttk.Frame):
    def __init__(self, master, connection_manager: ConnectionManager, config_frame):
        super().__init__(master, padding=10)
        self.cm = connection_manager
        self.config_frame = config_frame

        self._last_preview_signature = None
        self._last_preview_counts = None
        self._log_queue: "queue.Queue" = queue.Queue()
        self._running = False

        self._build_ui()

    # ------------------------------------------------------------ UI
    def _build_ui(self):
        top = ttk.Frame(self)
        top.pack(fill="x", pady=(0, 6))
        ttk.Button(top, text="Atualizar resumo das ações", command=self._refresh_summary).pack(side="left")
        ttk.Button(top, text="Ver SQL completo (não executa)", command=self._on_view_sql).pack(side="left", padx=6)

        frm_summary = ttk.LabelFrame(self, text="Ações habilitadas (configuradas na aba 'Configuração')")
        frm_summary.pack(fill="x", pady=(0, 6))
        self.txt_summary = tk.Text(frm_summary, height=6, wrap="word", state="disabled")
        self.txt_summary.pack(fill="x", padx=4, pady=4)

        frm_preview = ttk.LabelFrame(self, text="Passo 1 — Pré-visualizar registros afetados")
        frm_preview.pack(fill="x", pady=(0, 6))
        ttk.Button(frm_preview, text="Pré-visualizar (contar registros)", command=self._on_preview).pack(
            side="left", padx=4, pady=4
        )
        self.lbl_preview = ttk.Label(frm_preview, text="Nenhuma pré-visualização executada ainda.")
        self.lbl_preview.pack(side="left", padx=10)

        frm_exec = ttk.LabelFrame(self, text="Passo 2 — Executar correção")
        frm_exec.pack(fill="x", pady=(0, 6))
        self.btn_execute = ttk.Button(
            frm_exec, text="Executar correção...", command=self._on_execute_clicked, state="disabled"
        )
        self.btn_execute.pack(side="left", padx=4, pady=4)
        ttk.Label(
            frm_exec,
            text="O botão só é habilitado depois de uma pré-visualização bem-sucedida com a "
                 "configuração atual.",
            foreground="#666666"
        ).pack(side="left", padx=10)

        frm_log = ttk.LabelFrame(self, text="Log da execução")
        frm_log.pack(fill="both", expand=True)
        self.txt_log = tk.Text(frm_log, wrap="word", state="disabled")
        vsb = ttk.Scrollbar(frm_log, orient="vertical", command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=vsb.set)
        self.txt_log.pack(side="left", fill="both", expand=True, padx=(4, 0), pady=4)
        vsb.pack(side="left", fill="y")

        self._refresh_summary()

    # ------------------------------------------------------------ helpers
    def _append_log(self, text: str):
        self.txt_log.configure(state="normal")
        self.txt_log.insert("end", text + "\n")
        self.txt_log.see("end")
        self.txt_log.configure(state="disabled")

    def _get_validated_config(self):
        cfg, errors = self.config_frame.get_config()
        if errors:
            messagebox.showwarning("Configuração incompleta", "\n".join(errors))
            return None
        return cfg

    def _config_signature(self, cfg):
        return tuple(sorted(cfg.to_dict().items()))

    def _refresh_summary(self):
        cfg, errors = self.config_frame.get_config()
        plan = qb.build_correction_plan(cfg)
        self.txt_summary.configure(state="normal")
        self.txt_summary.delete("1.0", "end")
        if errors:
            self.txt_summary.insert("end", "Configuração incompleta:\n" + "\n".join(errors))
        elif not plan:
            self.txt_summary.insert(
                "end",
                "Nenhuma ação de correção está habilitada na aba 'Configuração'.\n"
                "Marque ao menos uma opção marcada como [AÇÃO]."
            )
        else:
            lines = [f"{i}. {label}" for i, (label, _sql, _params) in enumerate(plan, start=1)]
            self.txt_summary.insert("end", "\n".join(lines))
        self.txt_summary.configure(state="disabled")

    def _on_view_sql(self):
        cfg = self._get_validated_config()
        if cfg is None:
            return
        plan = qb.build_correction_plan(cfg)
        if not plan:
            messagebox.showinfo("Nada para executar", "Nenhuma ação de correção está habilitada.")
            return
        parts = []
        for i, (label, sql, params) in enumerate(plan, start=1):
            parts.append(f"-- {i}. {label} --")
            parts.append(qb.format_sql_preview(sql, params))
            parts.append("")
        self._show_text_dialog("SQL de correção (não executado)", "\n".join(parts))

    def _show_text_dialog(self, title, text):
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry("800x560")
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

    # ------------------------------------------------------------ preview
    def _on_preview(self):
        if not self.cm.is_connected():
            messagebox.showwarning("Sem conexão", "Conecte-se ao SQL Server na aba 'Conexão' antes de pré-visualizar.")
            return
        cfg = self._get_validated_config()
        if cfg is None:
            return
        sql, params = qb.build_preview_query(cfg)
        self.lbl_preview.configure(text="Consultando...")

        def work():
            conn = self.cm.get_connection()
            cur = conn.cursor()
            cur.execute(sql, params)
            row = cur.fetchone()
            return (row.QTD_ITENS, row.QTD_NOTAS) if row else (0, 0)

        def done(result):
            qtd_itens, qtd_notas = result
            self._last_preview_signature = self._config_signature(cfg)
            self._last_preview_counts = (qtd_itens, qtd_notas)
            self.lbl_preview.configure(
                text=f"{qtd_itens} item(ns) de produto em {qtd_notas} nota(s) seriam afetados."
            )
            plan = qb.build_correction_plan(cfg)
            self.btn_execute.configure(state="normal" if plan else "disabled")

        def err(exc, tb):
            self.lbl_preview.configure(text="Erro ao pré-visualizar.")
            messagebox.showerror("Erro na pré-visualização", str(exc))

        run_in_background(self, work, done, err)

    # ------------------------------------------------------------ execução
    def _on_execute_clicked(self):
        cfg = self._get_validated_config()
        if cfg is None:
            return
        plan = qb.build_correction_plan(cfg)
        if not plan:
            messagebox.showinfo("Nada para executar", "Nenhuma ação de correção está habilitada.")
            return
        if self._config_signature(cfg) != self._last_preview_signature:
            messagebox.showwarning(
                "Pré-visualização desatualizada",
                "A configuração foi alterada desde a última pré-visualização (ou nunca foi "
                "executada). Clique em 'Pré-visualizar' novamente antes de executar a correção."
            )
            self.btn_execute.configure(state="disabled")
            return
        if not self.cm.is_connected():
            messagebox.showwarning("Sem conexão", "Conecte-se ao SQL Server antes de executar.")
            return

        self._open_confirmation_dialog(cfg, plan)

    def _open_confirmation_dialog(self, cfg, plan):
        qtd_itens, qtd_notas = self._last_preview_counts or (0, 0)
        win = tk.Toplevel(self)
        win.title("Confirmar correção")
        win.geometry("560x420")
        win.transient(self)
        win.grab_set()

        msg = (
            f"Você está prestes a executar {len(plan)} comando(s) de UPDATE no banco "
            f"'{self.cm.active_database_name()}'.\n\n"
            f"Última pré-visualização indicou: {qtd_itens} item(ns) em {qtd_notas} nota(s).\n\n"
            "Ações que serão executadas:\n" + "\n".join(f" • {label}" for label, _s, _p in plan) +
            "\n\nEsta operação ALTERA DADOS FISCAIS e não pode ser desfeita automaticamente.\n"
            f"Para confirmar, digite a palavra {CONFIRM_WORD} abaixo:"
        )
        ttk.Label(win, text=msg, wraplength=520, justify="left").pack(padx=12, pady=12, fill="both")

        var_confirm = tk.StringVar()
        ent = ttk.Entry(win, textvariable=var_confirm, width=20)
        ent.pack(pady=4)
        ent.focus_set()

        frm_btn = ttk.Frame(win)
        frm_btn.pack(pady=10)
        btn_ok = ttk.Button(
            frm_btn, text="Confirmar e executar", state="disabled",
            command=lambda: self._start_execution(win, cfg, plan)
        )
        btn_ok.pack(side="left", padx=6)
        ttk.Button(frm_btn, text="Cancelar", command=win.destroy).pack(side="left", padx=6)

        def _on_change(*_):
            btn_ok.configure(state="normal" if var_confirm.get().strip().upper() == CONFIRM_WORD else "disabled")

        var_confirm.trace_add("write", _on_change)

    def _start_execution(self, dialog_win, cfg, plan):
        dialog_win.destroy()
        self.btn_execute.configure(state="disabled")
        self._running = True
        self._append_log("=" * 70)
        self._append_log(f"Iniciando execução de {len(plan)} comando(s)...")

        def work():
            conn = self.cm.get_connection()
            cur = conn.cursor()
            results = []
            try:
                for label, sql, params in plan:
                    cur.execute(sql, params)
                    results.append((label, cur.rowcount))
                    self._log_queue.put(("step", label, cur.rowcount))
                conn.commit()
                self._log_queue.put(("commit", None, None))
            except Exception as exc:
                conn.rollback()
                self._log_queue.put(("rollback", str(exc), None))
                raise
            return results

        def done(_results):
            self._running = False
            self._drain_log_queue()
            self.lbl_preview.configure(text="Correção concluída. Execute uma nova pré-visualização antes de corrigir novamente.")
            self._last_preview_signature = None
            self.btn_execute.configure(state="disabled")

        def err(exc, tb):
            self._running = False
            self._drain_log_queue()
            self._append_log(f"ERRO: {exc}")
            self._append_log("Transação desfeita (ROLLBACK). Nenhuma alteração foi salva.")
            messagebox.showerror("Erro na correção", f"A transação foi desfeita (ROLLBACK).\n\nDetalhe: {exc}")

        run_in_background(self, work, done, err)
        self.after(100, self._poll_log_queue)

    def _drain_log_queue(self):
        while not self._log_queue.empty():
            kind, a, b = self._log_queue.get()
            if kind == "step":
                self._append_log(f"  ✓ {a}: {b} linha(s) afetada(s).")
            elif kind == "commit":
                self._append_log("COMMIT realizado com sucesso. Alterações salvas no banco.")
            elif kind == "rollback":
                self._append_log(f"ROLLBACK: {a}")

    def _poll_log_queue(self):
        self._drain_log_queue()
        if self._running:
            self.after(100, self._poll_log_queue)
