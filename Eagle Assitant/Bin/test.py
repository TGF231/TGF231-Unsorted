import os
import sys
import hashlib
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QGridLayout,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QStackedWidget,
    QLabel,
    QMenuBar,
    QMenu,
    QSizePolicy,
    QLineEdit,
    QFormLayout,
    QDialogButtonBox,
    QMessageBox,
    QDialog,
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from datetime import datetime


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Eagle Assistant")
        x = int(os.getenv("WINDOW_X", 150))
        y = int(os.getenv("WINDOW_Y", 150))
        width = int(os.getenv("WINDOW_WIDTH", 800))
        height = int(os.getenv("WINDOW_HEIGHT", 600))
        self.setGeometry(x, y, width, height)

        # Configuração de estilo
        self.setup_styles()

        # ====== Configuração Principal ======
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)

        # ====== Menu Superior ======
        self.setup_menu()

        # ====== Área de Conteúdo Dinâmico ======
        self.setup_content_area()

        # Mostrar a tela principal inicialmente
        self.stacked_widget.setCurrentWidget(self.pages["Main"])

    def show_main(self):
        # Navigate to the main page
        self.stacked_widget.setCurrentWidget(self.pages["Main"])

    def setup_styles(self):
        with open("Styles/Styles.qss", "r") as file:
            self.setStyleSheet(file.read())

    def setup_menu(self):
        menu_bar = QMenuBar(self)

        # Menu Início
        menu_inicio = QMenu("Início", self)
        sair_action = QAction("Sair", self)
        sair_action.triggered.connect(self.close)
        menu_inicio.addAction(sair_action)

        # Menu Configurações
        menu_config = QMenu("Configurações", self)
        config_action = QAction("Configurar Conexão", self)
        config_action.triggered.connect(lambda: self.navigate_to_page("Configurações"))
        menu_config.addAction(config_action)

        # Menu Ajuda
        menu_ajuda = QMenu("Ajuda", self)
        ajuda_action = QAction("Documentação", self)
        ajuda_action.triggered.connect(lambda: self.navigate_to_page("Ajuda"))
        menu_ajuda.addAction(ajuda_action)

        # Menu Sobre
        menu_sobre = QMenu("Sobre", self)
        sobre_action = QAction("Versão", self)
        sobre_action.triggered.connect(lambda: self.navigate_to_page("Sobre"))
        menu_sobre.addAction(sobre_action)

        menu_bar.addMenu(menu_inicio)
        menu_bar.addMenu(menu_config)
        menu_bar.addMenu(menu_ajuda)
        menu_bar.addMenu(menu_sobre)
        self.setMenuBar(menu_bar)

    def setup_content_area(self):
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        self.pages = {
            "Main": self.create_main_buttons_widget(),
            "Importar": self.create_page("Área de Importação"),
            "Exportar": self.create_page("Área de Exportação"),
            "Procedimentos": self.create_page("Procedimentos Armazenados"),
            "Relatórios": self.create_page("Relatórios Personalizados"),
            "Configurações": self.create_config_page(),
            "Ajuda": self.create_help_page(),
            "Sobre": self.create_about_page(),
        }

        for name, widget in self.pages.items():
            self.stacked_widget.addWidget(widget)

    def create_main_buttons_widget(self):
        widget = QWidget()
        grid = QGridLayout(widget)
        grid.setContentsMargins(50, 50, 50, 50)
        grid.setSpacing(20)

        buttons = [
            QPushButton("Importar"),
            QPushButton("Exportar"),
            QPushButton("Procedimentos"),
            QPushButton("Relatórios"),
        ]

        for btn in buttons:
            btn.clicked.connect(self.on_button_clicked)
            grid.addWidget(btn)

        grid.addWidget(buttons[0], 0, 0)
        grid.addWidget(buttons[1], 0, 1)
        grid.addWidget(buttons[2], 1, 0)
        grid.addWidget(buttons[3], 1, 1)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)

        return widget

    def on_button_clicked(self):
        # Get the button that was clicked
        button = self.sender()
        button_text = button.text()

        # Map button text to page names
        page_map = {
            "Importar": "Importar",
            "Exportar": "Exportar",
            "Procedimentos": "Procedimentos",
            "Relatórios": "Relatórios",
        }

        # Navigate to the corresponding page
        if button_text in page_map:
            self.navigate_to_page(page_map[button_text])
    def create_page(self, title):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Cabeçalho
        header = self.create_header(title)
        layout.addWidget(header)
        layout.addWidget(QLabel("Conteúdo específico da página..."))
        return page

    def create_config_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        # Cabeçalho
        header = self.create_header("Configurações do Banco de Dados")
        layout.addWidget(header)

        # Conteúdo
        form = QFormLayout()
        inputs = {
            "Servidor:": QLineEdit(),
            "Banco de Dados:": QLineEdit(),
            "Usuário:": QLineEdit(),
            "Senha:": QLineEdit(),
        }
        inputs["Senha:"].setEchoMode(QLineEdit.Password)

        for label, field in inputs.items():
            form.addRow(label, field)

        layout.addLayout(form)
        return page

    def create_help_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        header = self.create_header("Ajuda")
        layout.addWidget(header)
        layout.addWidget(
            QLabel(
                "Manual do Sistema:\n\n1. Importar: Carregue arquivos XLS/XLSX\n2. Exportar: Salve dados em CSV\n3. Procedimentos: Execute scripts SQL"
            )
        )
        return page

    def create_about_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        header = self.create_header("Sobre")
        layout.addWidget(header)
        layout.addWidget(
            QLabel(
                "Assistente de banco de dados Firebird 2.5. Desenvolvido por Thiago Gomes. 2025"
            )
        )
        return page

    def create_header(self, title):
        header = QWidget()
        header.setFixedHeight(50)
        header.setProperty("accessibleName", "header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)

        lbl_title = QLabel(title)
        lbl_title.setProperty("accessibleName", "title")
        header_layout.addWidget(lbl_title)

        header_layout.addStretch()

        btn_voltar = QPushButton("← Voltar")
        btn_voltar.setAccessibleName("backButton")
        btn_voltar.clicked.connect(self.show_main)
        header_layout.addWidget(btn_voltar)

        return header

    def navigate_to_page(self, page_name):
        if page_name == "Configurações":
            if not self.verificar_senha():
                return
        self.stacked_widget.setCurrentWidget(self.pages[page_name])

    def get_stored_hashed_password(self):
        hoje = datetime.now()
        calculated_password = (30676 * hoje.month * hoje.day) + hoje.year
        return hashlib.sha256(str(calculated_password).encode()).hexdigest()

    def validar_senha(self, dialog, input_senha, senha_correta):
        entered_value = input_senha.text()
        hashed_input = hashlib.sha256(entered_value.encode()).hexdigest()
        
        if hashed_input == senha_correta:
            dialog.accept()
        else:
            self.show_error_message("Senha incorreta!")

    def verificar_senha(self):
        hashed_password = self.get_stored_hashed_password()

        dialog = QDialog(self)
        dialog.setWindowTitle("Autenticação Requerida")
        dialog.setWindowModality(Qt.WindowModal)

        # Layout principal
        layout = QVBoxLayout(dialog)

        lbl_info = QLabel("Digite a senha de acesso:")
        input_senha = QLineEdit()
        input_senha.setEchoMode(QLineEdit.Password)

        # Container para botões personalizados
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)

        # Botões com tamanho fixo
        btn_ok = QPushButton("OK")
        btn_ok.setFixedSize(100, 30)
        btn_ok.setProperty("class", "auth-button")

        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setFixedSize(100, 30)
        btn_cancelar.setProperty("class", "auth-button")

        button_layout.addWidget(btn_ok)
        button_layout.addWidget(btn_cancelar)

        layout.addWidget(lbl_info)
        layout.addWidget(input_senha)
        layout.addWidget(button_container)

        # Conexões
        btn_ok.clicked.connect(
            lambda: self.validar_senha(dialog, input_senha, hashed_password)
        )
        btn_cancelar.clicked.connect(dialog.reject)

        return dialog.exec() == QDialog.Accepted

    def show_error_message(self, message):
        """Display an error message dialog"""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle("Erro")
        msg.setText(message)

        # Create custom OK button with styling
        btn_ok = msg.addButton("OK", QMessageBox.AcceptRole)
        btn_ok.setFixedSize(100, 30)
        btn_ok.setProperty("class", "auth-button")

        msg.exec()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
