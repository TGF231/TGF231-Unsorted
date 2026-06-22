# -*- coding: utf-8 -*-
"""
gui/app.py

Janela principal: organiza as quatro abas (Conexão, Configuração, Relatório,
Correção) e mantém o estado compartilhado (ConnectionManager e ScriptConfig).
"""

import tkinter as tk
from tkinter import ttk

from config import ScriptConfig
from db_connection import ConnectionManager
from gui.connection_frame import ConnectionFrame
from gui.config_frame import ConfigFrame
from gui.report_frame import ReportFrame
from gui.correction_frame import CorrectionFrame


class App(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        master.title("Corretor de Entrada/Saída ETRADE — Relatório & Correção Fiscal")
        master.geometry("1080x760")
        master.minsize(900, 600)

        self.connection_manager = ConnectionManager()
        self.cfg = ScriptConfig()

        self.pack(fill="both", expand=True)
        self._build_ui()

    def _build_ui(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        self.connection_frame = ConnectionFrame(
            notebook, self.connection_manager, on_status_change=self._refresh_status_bar
        )
        self.config_frame = ConfigFrame(notebook, self.cfg)
        self.report_frame = ReportFrame(notebook, self.connection_manager, self.config_frame)
        self.correction_frame = CorrectionFrame(notebook, self.connection_manager, self.config_frame)

        notebook.add(self.connection_frame, text="1. Conexão")
        notebook.add(self.config_frame, text="2. Configuração")
        notebook.add(self.report_frame, text="3. Relatório")
        notebook.add(self.correction_frame, text="4. Correção")

        self.status_bar = ttk.Label(self, text="Nenhuma conexão ativa.", anchor="w", relief="sunken")
        self.status_bar.pack(fill="x", side="bottom")

        notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _on_tab_changed(self, _event):
        # Mantém o resumo de ações da aba de Correção sempre atualizado.
        try:
            self.correction_frame._refresh_summary()
        except Exception:
            pass

    def _refresh_status_bar(self):
        if self.connection_manager.is_connected():
            self.status_bar.configure(text=f"Conectado: {self.connection_manager.active_profile_label()}")
        else:
            self.status_bar.configure(text="Nenhuma conexão ativa.")
