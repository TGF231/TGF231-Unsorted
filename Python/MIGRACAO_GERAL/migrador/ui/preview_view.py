"""Preview da migração: QTableView virtualizado (mostra o DataFrame inteiro).

Sem limite de linhas e sem peso — o modelo carrega em blocos conforme a rolagem.
"""

from __future__ import annotations

import pandas as pd
from PyQt6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QTableView, QVBoxLayout, QWidget,
)

from .pandas_model import PandasTableModel


class PreviewView(QWidget):
    def __init__(self):
        super().__init__()
        self.model = PandasTableModel()
        self.view = QTableView()
        self.view.setModel(self.model)
        self.view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.view.setAlternatingRowColors(True)
        self.view.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)
        self.view.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)

        self.info = QLabel("Nenhum dado.")
        layout = QVBoxLayout(self)
        layout.addWidget(self.info)
        layout.addWidget(self.view)

    def show_df(self, df: pd.DataFrame) -> None:
        self.model.set_df(df)
        self.info.setText(f"{len(df)} linhas · {len(df.columns)} colunas "
                          f"(role para carregar mais)")
