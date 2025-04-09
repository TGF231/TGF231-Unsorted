import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout,
    QHBoxLayout, QPushButton, QStackedWidget, QLabel, QMenuBar, 
    QMenu, QSizePolicy, QLineEdit, QFormLayout, 
    QDialogButtonBox, QMessageBox, QDialog
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from datetime import datetime

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Eagle Assistant")
        self.setGeometry(150, 150, 800, 600)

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

    def setup_styles(self):
        self.setStyleSheet(
            """
            QWidget {
                font-family: 'Helvetica', Arial, sans-serif;
                background-color: #EEEEEE;
            }
            QPushButton {
                background-color: #EC8338;
                color: white;
                font-size: 24px;
                border: none;
                padding: 15px;
                min-width: 150px;
                min-height: 150px;
                border-radius: 3px;
            }
            
            /* Estilo específico para o botão de autenticação */
            QPushButton[class="auth-button"] {
                min-width: 150px;
                max-width: 200px;
                min-height:20px;
                max-height: 30px;
                margin: 0;
                padding: 6px;
                font-size: 12px;
            }
            
            QPushButton:hover {
                background-color: #008B96;
            }
            QPushButton[accessibleName="backButton"] {
                background-color: #B3B3B3;
                color: white;
                font-size: 14px;
                padding: 8px 15px;
                max-width: 100px;
                border: none;
            }
            QPushButton[accessibleName="backButton"]:hover {
                background-color: #999999;
            }
            QWidget[accessibleName="header"] {
                background-color: #EC8338;
                border: none;
            }
            QLabel[accessibleName="title"] {
                color: white;
                font-size: 18px;
                font-weight: bold;
            }
            QLineEdit {
                background-color: white;
                border: 1px solid #B3B3B3;
                padding: 8px;
                font-size: 14px;
                border-radius: 3px;
            }
            QMenuBar {
                background-color: #EC8338;
                color: white;
            }
            QMenuBar::item:selected {
                background-color: #008B96;
            }
            QMenu {
                background-color: white;
                border: 1px solid #B3B3B3;
            }
            QMenu::item:selected {
                background-color: #EEEEEE;
            }
            QDialog, QMessageBox {
                background-color: #EEEEEE;
            }
            QMessageBox QPushButton {
                min-width: 150px;
                max-width: 200px;
                min-height:20px;
                max-height: 30px;
                font-size: 12px;
            }
            QPushButton[class="cancel-button"] {
                background-color: #B3B3B3;
                color: white;
                min-width: 80px;
                padding: 8px;
                font-size: 14px;
                border-radius: 3px;
            }
            QPushButton[class="cancel-button"]:hover {
                background-color: #999999;
            }
        """
        )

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
        config_action.triggered.connect(lambda: self.on_menu_clicked("Configurações"))
        menu_config.addAction(config_action)

        # Menu Ajuda
        menu_ajuda = QMenu("Ajuda", self)
        ajuda_action = QAction("Documentação", self)
        ajuda_action.triggered.connect(lambda: self.on_menu_clicked("Ajuda"))
        menu_ajuda.addAction(ajuda_action)

        # Menu Sobre
        menu_sobre = QMenu("Sobre", self)
        sobre_action = QAction("Versão", self)
        sobre_action.triggered.connect(lambda: self.on_menu_clicked("Sobre"))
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
            "Sobre": self.create_about_page()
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
            QPushButton("Relatórios")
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

    def create_page(self, title):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Cabeçalho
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

        layout.addWidget(header)
        layout.addWidget(QLabel("Conteúdo específico da página..."))
        return page

    def create_config_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        # Cabeçalho
        header = QWidget()
        header.setFixedHeight(50)
        header.setProperty("accessibleName", "header")
        header_layout = QHBoxLayout(header)

        lbl_title = QLabel("Configurações do Banco de Dados")
        lbl_title.setProperty("accessibleName", "title")
        header_layout.addWidget(lbl_title)

        btn_voltar = QPushButton("← Voltar")
        btn_voltar.setAccessibleName("backButton")
        btn_voltar.clicked.connect(self.show_main)
        header_layout.addWidget(btn_voltar)

        layout.addWidget(header)

        # Conteúdo
        form = QFormLayout()
        inputs = {
            "Servidor:": QLineEdit(),
            "Banco de Dados:": QLineEdit(),
            "Usuário:": QLineEdit(),
            "Senha:": QLineEdit()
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
        layout.addWidget(QLabel(
            "Manual do Sistema:\n\n1. Importar: Carregue arquivos XLS/XLSX\n2. Exportar: Salve dados em CSV\n3. Procedimentos: Execute scripts SQL"
        ))
        return page

    def create_about_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        header = self.create_header("Sobre")
        layout.addWidget(header)
        layout.addWidget(QLabel(
            "Assistente de banco de dados Firebird 2.5. Desenvolvido por Thiago Gomes. 2025"
        ))
        return page

    def create_header(self, title):
        header = QWidget()
        header.setFixedHeight(50)
        header.setProperty("accessibleName", "header")
        header_layout = QHBoxLayout(header)

        lbl_title = QLabel(title)
        lbl_title.setProperty("accessibleName", "title")
        header_layout.addWidget(lbl_title)

        btn_voltar = QPushButton("← Voltar")
        btn_voltar.setAccessibleName("backButton")
        btn_voltar.clicked.connect(self.show_main)
        header_layout.addWidget(btn_voltar)

        return header

    def on_menu_clicked(self, page_name):
        if page_name == "Configurações":
            if not self.verificar_senha():
                return
        self.stacked_widget.setCurrentWidget(self.pages[page_name])


    def verificar_senha(self):
        hoje = datetime.now()
        senha_correta = (30676 * hoje.month * hoje.day) + hoje.year
    
        dialog = QDialog(self)
        # Remover Qt.CustomizeWindowHint para habilitar botões padrão
        dialog.setWindowFlags(Qt.Window | Qt.WindowTitleHint)  # Alterado aqui
        dialog.setFixedSize(300, 150)
        dialog.setWindowModality(Qt.WindowModal)
        dialog.setWindowTitle("Autenticação Requerida")
    
        layout = QVBoxLayout(dialog)
    
        lbl_info = QLabel("Digite a senha de acesso:")
        input_senha = QLineEdit()
        input_senha.setEchoMode(QLineEdit.Password)
    
        # Container para os botões
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
    
        btn_ok = QPushButton("OK")
        btn_ok.setProperty("class", "auth-button")
    
        # Remover o botão Cancelar
        def validar():
            try:
                senha = int(input_senha.text())
            except ValueError:
                senha = None
    
            if senha == senha_correta:
                dialog.accept()
            else:
                msg = QMessageBox()
                msg.setStyleSheet(self.styleSheet())
                msg.setWindowTitle("Erro")
                msg.setText("Senha incorreta!")
                msg.move(dialog.x(), dialog.y() - 100)
                ok_button = msg.addButton("OK", QMessageBox.AcceptRole)
                ok_button.setProperty("class", "auth-button")
                msg.exec()
    
        btn_ok.clicked.connect(validar)
    
        button_layout.addWidget(btn_ok)
        # Remover adição do botão Cancelar
    
        layout.addWidget(lbl_info)
        layout.addWidget(input_senha)
        layout.addWidget(button_container)
    
        return dialog.exec() == QDialog.Accepted

    def on_button_clicked(self):
        sender = self.sender()
        page_name = sender.text()
        self.stacked_widget.setCurrentWidget(self.pages[page_name])

    def show_main(self):
        self.stacked_widget.setCurrentWidget(self.pages["Main"])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
