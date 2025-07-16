import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QStackedWidget,
    QToolBar,
    QPushButton,
    QGridLayout,
    QVBoxLayout,
)
from PySide6.QtGui import QAction, QIcon
from PySide6.QtCore import Qt

from modules.config_page import ConfigPage
from modules.import_page import ImportPage
from modules.export_page import ExportPage
from modules.procedures_page import ProceduresPage
from modules.reports_page import ReportsPage
from modules.help_page import HelpPage
from modules.about_page import AboutPage


class HomePage(QWidget):
    def __init__(self, switch_callback, parent=None):
        super().__init__(parent)
        layout = QGridLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        btn_import = QPushButton("Importar")
        btn_export = QPushButton("Exportar")
        btn_proc = QPushButton("Procedimentos")
        btn_reports = QPushButton("Relatórios")

        btn_import.clicked.connect(lambda: switch_callback("Importar"))
        btn_export.clicked.connect(lambda: switch_callback("Exportar"))
        btn_proc.clicked.connect(lambda: switch_callback("Procedimentos"))
        btn_reports.clicked.connect(lambda: switch_callback("Relatórios"))

        layout.addWidget(btn_import, 0, 0)
        layout.addWidget(btn_export, 0, 1)
        layout.addWidget(btn_proc, 1, 0)
        layout.addWidget(btn_reports, 1, 1)

        layout.setRowStretch(0, 1)
        layout.setRowStretch(1, 1)
        layout.setColumnStretch(0, 1)
        layout.setColumnStretch(1, 1)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Meu Sistema Firebird")
        self.resize(800, 600)

        # Central widget and layout
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Setup pages
        self.pages = QStackedWidget()
        self.home = HomePage(self.goto_page)
        self.pages.addWidget(self.home)
        self.pages.addWidget(ConfigPage())
        self.pages.addWidget(ImportPage())
        self.pages.addWidget(ExportPage())
        self.pages.addWidget(ProceduresPage())
        self.pages.addWidget(ReportsPage())
        self.pages.addWidget(HelpPage())
        self.pages.addWidget(AboutPage())
        main_layout.addWidget(self.pages)

        self.setCentralWidget(central_widget)

        # Toolbar estilo Windows
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setIconSize(toolbar.iconSize())
        self.addToolBar(Qt.TopToolBarArea, toolbar)

        # Criando ações na toolbar
        actions = [
            ("Início", lambda: self.goto_page("Início")),
            ("Configurações", lambda: self.goto_page("Configurações")),
            ("Importar", lambda: self.goto_page("Importar")),
            ("Exportar", lambda: self.goto_page("Exportar")),
            ("Procedimentos", lambda: self.goto_page("Procedimentos")),
            ("Relatórios", lambda: self.goto_page("Relatórios")),
            ("Ajuda", lambda: self.goto_page("Ajuda")),
            ("Sobre", lambda: self.goto_page("Sobre")),
            ("Sair", self.close),
        ]
        for text, slot in actions:
            act = QAction(QIcon(), text, self)
            act.triggered.connect(slot)
            toolbar.addAction(act)

        self.goto_page("Início")

    def goto_page(self, name: str):
        mapping = {
            "Início": self.pages.indexOf(self.home),
            "Configurações": self.pages.indexOf(self.findChild(ConfigPage)),
            "Importar": self.pages.indexOf(self.findChild(ImportPage)),
            "Exportar": self.pages.indexOf(self.findChild(ExportPage)),
            "Procedimentos": self.pages.indexOf(self.findChild(ProceduresPage)),
            "Relatórios": self.pages.indexOf(self.findChild(ReportsPage)),
            "Ajuda": self.pages.indexOf(self.findChild(HelpPage)),
            "Sobre": self.pages.indexOf(self.findChild(AboutPage)),
        }
        idx = mapping.get(name, 0)
        self.pages.setCurrentIndex(idx)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
