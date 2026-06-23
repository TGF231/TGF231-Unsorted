"""Preview da migração: amostra do resultado transformado em tabela."""

from __future__ import annotations

import pandas as pd
from PyQt6.QtWidgets import (
    QHeaderView, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)


class PreviewView(QWidget):
    def __init__(self):
        super().__init__()
        self.table = QTableWidget(0, 0)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)
        layout = QVBoxLayout(self)
        layout.addWidget(self.table)

    def show_df(self, df: pd.DataFrame, max_rows: int = 50) -> None:
        sample = df.head(max_rows)
        self.table.clear()
        self.table.setColumnCount(len(sample.columns))
        self.table.setRowCount(len(sample))
        self.table.setHorizontalHeaderLabels(list(sample.columns))
        for i, (_, row) in enumerate(sample.iterrows()):
            for j, col in enumerate(sample.columns):
                self.table.setItem(i, j, QTableWidgetItem(str(row[col])))
