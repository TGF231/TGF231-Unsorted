from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class ReportsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Página de Relatórios - implementar aqui"))