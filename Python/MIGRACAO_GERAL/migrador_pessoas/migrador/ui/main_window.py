"""Janela principal — orquestra o fluxo: carregar -> mapear -> migrar -> revisar -> exportar."""

from __future__ import annotations

import pandas as pd
from PyQt6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QFileDialog, QHBoxLayout, QInputDialog,
    QLabel, QMessageBox, QPushButton, QRadioButton, QStatusBar, QTabWidget,
    QVBoxLayout, QWidget,
)

from ..config import DEFAULT_LAYOUTS
from ..io.loaders import signature
from ..io.writer import write_xlsx
from ..persistence.repo import Repo
from ..pipeline.dedup import dedup
from ..pipeline.identity import assign_ids
from ..pipeline.runner import MigrationResult
from .mapping_view import MappingView
from .preview_view import PreviewView
from .review_view import ReviewView
from .workers import LoadWorker, MigrateWorker


class MainWindow(QWidget):
    def __init__(self, repo: Repo | None = None):
        super().__init__()
        self.setWindowTitle("Migrador de Pessoas")
        self.resize(1100, 720)

        self.repo = repo or Repo("migrador.db")
        self.df_origem: pd.DataFrame | None = None
        self.result: MigrationResult | None = None
        self._seed_default_layouts()

        # ── barra de ações ────────────────────────────────────────────────────
        self.btn_open = QPushButton("1. Abrir arquivo de origem")
        self.layout_combo = QComboBox()
        self._refresh_layouts()
        self.btn_load_layout = QPushButton("Carregar layout")
        self.btn_migrate = QPushButton("2. Migrar (preview)")
        self.btn_save_layout = QPushButton("Salvar layout")
        self.btn_export = QPushButton("3. Exportar xlsx")
        for b in (self.btn_migrate, self.btn_save_layout, self.btn_export):
            b.setEnabled(False)

        top = QHBoxLayout()
        for w in (self.btn_open, QLabel("Layout:"), self.layout_combo, self.btn_load_layout,
                  self.btn_migrate, self.btn_save_layout, self.btn_export):
            top.addWidget(w)
        top.addStretch()

        # ── pós-processamento: dedup e atribuição de IDs ──────────────────────
        self.rb_manter = QRadioButton("Manter ID")
        self.rb_novos = QRadioButton("Novos IDs")
        self.rb_novos.setChecked(True)
        self.id_group = QButtonGroup(self)
        self.id_group.addButton(self.rb_manter)
        self.id_group.addButton(self.rb_novos)
        self.chk_continuar = QCheckBox("Continuar numeração do último arquivo")
        self.chk_sem_nome = QCheckBox("Dedup sem comparar nome")
        self.btn_dedup = QPushButton("Remover duplicados")
        self.btn_ids = QPushButton("Atribuir IDs")
        for b in (self.btn_dedup, self.btn_ids):
            b.setEnabled(False)

        post = QHBoxLayout()
        for w in (QLabel("IDs:"), self.rb_manter, self.rb_novos, self.chk_continuar,
                  self.btn_ids, QLabel("  |  "), self.chk_sem_nome, self.btn_dedup):
            post.addWidget(w)
        post.addStretch()

        # ── abas ──────────────────────────────────────────────────────────────
        self.mapping_view = MappingView()
        self.preview_view = PreviewView()
        self.review_view = ReviewView()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.mapping_view, "Mapeamento")
        self.tabs.addTab(self.preview_view, "Preview")
        self.tabs.addTab(self.review_view, "Revisão")

        self.status = QStatusBar()
        root = QVBoxLayout(self)
        root.addLayout(top)
        root.addLayout(post)
        root.addWidget(self.tabs)
        root.addWidget(self.status)

        # ── conexões ──────────────────────────────────────────────────────────
        self.btn_open.clicked.connect(self.on_open)
        self.btn_load_layout.clicked.connect(self.on_load_layout)
        self.btn_migrate.clicked.connect(self.on_migrate)
        self.btn_save_layout.clicked.connect(self.on_save_layout)
        self.btn_export.clicked.connect(self.on_export)
        self.btn_dedup.clicked.connect(self.on_dedup)
        self.btn_ids.clicked.connect(self.on_assign_ids)

    # ── infra ─────────────────────────────────────────────────────────────────
    def _seed_default_layouts(self):
        from ..mapping.model import Layout
        existing = set(self.repo.list_layouts())
        for nome, rules in DEFAULT_LAYOUTS.items():
            if nome not in existing:
                self.repo.save_layout(Layout.from_dicts(nome, rules))

    def _refresh_layouts(self):
        self.layout_combo.clear()
        self.layout_combo.addItems(self.repo.list_layouts())

    # ── ações ───────────────────────────────────────────────────────────────────
    def on_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir origem", "",
            "Planilhas/CSV (*.csv *.txt *.xls *.xlsx);;Todos (*)")
        if not path:
            return
        self.status.showMessage(f"Carregando {path}…")
        self._loader = LoadWorker(path)
        self._loader.done.connect(self._on_loaded)
        self._loader.failed.connect(lambda m: QMessageBox.critical(self, "Erro", m))
        self._loader.start()

    def _on_loaded(self, df: pd.DataFrame):
        self.df_origem = df
        self.mapping_view.set_source_columns(list(df.columns))
        self.btn_migrate.setEnabled(True)
        self.btn_save_layout.setEnabled(True)
        self.status.showMessage(f"{len(df)} linhas · {len(df.columns)} colunas carregadas")

    def on_load_layout(self):
        nome = self.layout_combo.currentText()
        layout = self.repo.load_layout(nome)
        if layout:
            self.mapping_view.load_layout(layout)
            self.status.showMessage(f"Layout '{nome}' carregado")

    def on_migrate(self):
        if self.df_origem is None:
            return
        nome = self.layout_combo.currentText() or "ad-hoc"
        layout = self.mapping_view.to_layout(nome, signature(self.df_origem))
        self.status.showMessage("Migrando…")
        self._mig = MigrateWorker(self.df_origem, layout)
        self._mig.done.connect(self._on_migrated)
        self._mig.failed.connect(lambda m: QMessageBox.critical(self, "Erro", m))
        self._mig.start()

    def _on_migrated(self, result: MigrationResult):
        self.result = result
        self.repo.save_log(result.log)
        self.preview_view.show_df(result.df_destino)
        self.review_view.load_result(result)
        self.btn_export.setEnabled(True)
        self.btn_dedup.setEnabled(True)
        self.btn_ids.setEnabled(True)
        s = result.stats()
        self.status.showMessage(
            f"Migração {result.run_id}: {s['linhas']} linhas · {s['para_revisar']} para revisar")
        self.tabs.setCurrentWidget(self.preview_view)

    def on_dedup(self):
        if self.result is None:
            return
        before = len(self.result.df_destino)
        deduped, rep = dedup(self.result.df_destino,
                             match_name=not self.chk_sem_nome.isChecked())
        self.result.df_destino = deduped
        self.preview_view.show_df(deduped)
        self.status.showMessage(
            f"Dedup: {rep.total_in} -> {rep.total_out} ({rep.grupos_mesclados} grupos mesclados)")
        QMessageBox.information(
            self, "Deduplicação",
            f"{before - len(deduped)} duplicados removidos.\n"
            f"{rep.grupos_mesclados} grupos mesclados (flags de cadastro combinadas).")

    def on_assign_ids(self):
        if self.result is None:
            return
        mode = "manter" if self.rb_manter.isChecked() else "novos"
        continue_from = self.repo.get_last_id() if self.chk_continuar.isChecked() else None
        idr = assign_ids(self.result.df_destino, mode=mode, continue_from=continue_from)
        self.result.df_destino = idr.df
        self.repo.set_last_id(idr.last_id)       # memoriza p/ o próximo arquivo
        self.preview_view.show_df(idr.df)
        self.status.showMessage(
            f"IDs ({mode}): último={idr.last_id} · consumidor ignorado={idr.skipped_consumidor} "
            f"· realocados={idr.deferred}")

    def on_save_layout(self):
        if self.df_origem is None:
            return
        nome, ok = QInputDialog.getText(self, "Salvar layout", "Nome do layout:",
                                        text=self.layout_combo.currentText())
        if not ok or not nome:
            return
        layout = self.mapping_view.to_layout(nome, signature(self.df_origem))
        self.repo.save_layout(layout)
        self._refresh_layouts()
        self.status.showMessage(f"Layout '{nome}' salvo")

    def on_export(self):
        if self.result is None:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Exportar", "PESSOAS.xlsx", "Excel (*.xlsx)")
        if not path:
            return
        write_xlsx(self.result.df_destino, path)
        self.status.showMessage(f"Exportado: {path}")
        QMessageBox.information(self, "Pronto", f"Arquivo salvo em:\n{path}")
