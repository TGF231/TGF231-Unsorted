"""Editor de mapeamento: tabela de regras destino<-origem com transform por linha."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox, QHeaderView, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from ..mapping.model import Layout, MappingRule
from ..transforms import REGISTRY


class MappingView(QWidget):
    """Mostra/edita as regras de um Layout. Colunas: destino | origem | transform | const."""

    def __init__(self):
        super().__init__()
        self._source_cols: list[str] = []
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Destino", "Origem", "Transformação", "Constante"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table)

    def set_source_columns(self, cols: list[str]) -> None:
        self._source_cols = cols

    def load_layout(self, layout: Layout) -> None:
        self.table.setRowCount(0)
        for rule in layout.rules:
            self._add_row(rule)

    def _add_row(self, rule: MappingRule) -> None:
        r = self.table.rowCount()
        self.table.insertRow(r)

        # destino: somente leitura (faz parte do esquema fixo PESSOAS)
        item = QTableWidgetItem(rule.col_destino)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        self.table.setItem(r, 0, item)

        # origem: combo com colunas da fonte (+ vazio)
        origem = QComboBox()
        origem.addItem("")
        origem.addItems(self._source_cols)
        if rule.col_origem:
            origem.setCurrentText(rule.col_origem)
        self.table.setCellWidget(r, 1, origem)

        # transform: combo com o registry
        tf = QComboBox()
        tf.addItem("(cópia direta)", userData=None)
        for tid, t in REGISTRY.items():
            tf.addItem(t.label, userData=tid)
        if rule.transform:
            idx = tf.findData(rule.transform)
            if idx >= 0:
                tf.setCurrentIndex(idx)
        self.table.setCellWidget(r, 2, tf)

        # constante
        self.table.setItem(r, 3, QTableWidgetItem(rule.const or ""))

    def to_layout(self, nome: str, assinatura: str = "") -> Layout:
        rules: list[MappingRule] = []
        for r in range(self.table.rowCount()):
            destino = self.table.item(r, 0).text()
            origem = self.table.cellWidget(r, 1).currentText() or None
            tf = self.table.cellWidget(r, 2).currentData()
            const_item = self.table.item(r, 3)
            const = const_item.text() if const_item and const_item.text() else None
            rules.append(MappingRule(col_destino=destino, col_origem=origem,
                                     transform=tf, const=const))
        return Layout(nome=nome, rules=rules, fonte_assinatura=assinatura)
