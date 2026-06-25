"""Modelo de tabela virtualizado para preview de DataFrames grandes.

QTableView só desenha as células visíveis, então mesmo milhares de linhas não pesam.
canFetchMore/fetchMore carregam o conteúdo em blocos conforme o usuário rola — o
DataFrame inteiro fica disponível sem materializar todas as linhas de uma vez.
"""

from __future__ import annotations

import pandas as pd
from PyQt6.QtCore import QAbstractTableModel, QModelIndex, Qt


class PandasTableModel(QAbstractTableModel):
    def __init__(self, df: pd.DataFrame | None = None, chunk: int = 200):
        super().__init__()
        self._df = df if df is not None else pd.DataFrame()
        self._chunk = chunk
        self._loaded = min(chunk, len(self._df))

    # ── dados ──────────────────────────────────────────────────────────────────
    def set_df(self, df: pd.DataFrame) -> None:
        self.beginResetModel()
        self._df = df
        self._loaded = min(self._chunk, len(df))
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return self._loaded

    def columnCount(self, parent=QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return len(self._df.columns)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None
        val = self._df.iat[index.row(), index.column()]
        return "" if val is None else str(val)

    def headerData(self, section: int, orientation: Qt.Orientation,
                   role: int = Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        if orientation == Qt.Orientation.Horizontal:
            return str(self._df.columns[section])
        return str(self._df.index[section]) if section < len(self._df.index) else ""

    # ── carregamento incremental ────────────────────────────────────────────────
    def canFetchMore(self, parent=QModelIndex()) -> bool:
        if parent.isValid():
            return False
        return self._loaded < len(self._df)

    def fetchMore(self, parent=QModelIndex()) -> None:
        if parent.isValid():
            return
        remaining = len(self._df) - self._loaded
        to_add = min(self._chunk, remaining)
        if to_add <= 0:
            return
        self.beginInsertRows(QModelIndex(), self._loaded, self._loaded + to_add - 1)
        self._loaded += to_add
        self.endInsertRows()

    @property
    def total_rows(self) -> int:
        return len(self._df)
