from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class ExportPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel("Página de Exportação - implementar lógica de exportação")
        )
