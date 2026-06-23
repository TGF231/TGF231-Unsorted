"""Fila de revisão (human-in-the-loop): apenas os itens com needs_review=True.

Mostra valor bruto, valor proposto e a nota do motivo. O usuário pode editar o
valor final, que é gravado de volta no DataFrame de destino.
"""

from __future__ import annotations

import pandas as pd
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHeaderView, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from ..pipeline.runner import MigrationResult


class ReviewView(QWidget):
    def __init__(self):
        super().__init__()
        self._result: MigrationResult | None = None
        self.info = QLabel("Nenhuma migração executada.")
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["Linha", "Coluna destino", "Valor bruto", "Valor proposto", "Motivo", "Valor final"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.itemChanged.connect(self._on_edit)

        layout = QVBoxLayout(self)
        layout.addWidget(self.info)
        layout.addWidget(self.table)

    def load_result(self, result: MigrationResult) -> None:
        self._result = result
        items = result.review_items
        self.info.setText(
            f"{len(items)} itens para revisar em {result.stats()['linhas']} linhas "
            f"(run {result.run_id}).")
        self.table.blockSignals(True)
        self.table.setRowCount(0)
        for e in items:
            r = self.table.rowCount()
            self.table.insertRow(r)
            for c, val in enumerate(
                    [str(e.linha_origem), e.col_destino, e.valor_bruto, e.valor_final, e.nota]):
                it = QTableWidgetItem(val)
                if c < 5:
                    it.setFlags(it.flags() & ~Qt.ItemFlag.ItemIsEditable)  # só "Valor final" edita
                self.table.setItem(r, c, it)
            final = QTableWidgetItem(e.valor_final)
            self.table.setItem(r, 5, final)
        self.table.blockSignals(False)

    def _on_edit(self, item: QTableWidgetItem) -> None:
        """Grava a correção do usuário de volta no DataFrame de destino."""
        if self._result is None or item.column() != 5:
            return
        items = self._result.review_items
        e = items[item.row()]
        df: pd.DataFrame = self._result.df_destino
        # linha_origem é o índice posicional da origem == índice do destino
        df.at[e.linha_origem, e.col_destino] = item.text()
