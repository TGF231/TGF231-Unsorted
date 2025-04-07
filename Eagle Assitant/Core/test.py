import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout,
    QHBoxLayout, QPushButton, QStackedWidget, QLabel, QMenuBar, 
    QMenu, QSpacerItem, QSizePolicy, QDialog, QLineEdit 
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from datetime import datetime

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Eagle Assistant")
        self.setGeometry(150, 150, 800, 600)

        # ====== Configuração Principal ======
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)

        # ====== Menu Superior ======
        self.setup_menu()

        # ====== Área de Conteúdo Dinâmico ======
        self.setup_content_area()

        # ====== Botões Principais ======
        self.setup_main_buttons()

        # Mostrar os botões inicialmente
        self.show_main_buttons()

    def setup_menu(self):
        menu_bar = QMenuBar(self)

        # ===== Menu Início =====
        menu_inicio = QMenu("Início", self)

        # Ação Sair
        sair_action = QAction("Sair", self)
        sair_action.triggered.connect(self.close)

        menu_inicio.addAction(sair_action)

        # ===== Menu Configurações =====
        menu_config = QMenu("Configurações", self)

        # Ação Conexão BD
        config_bd_action = QAction("Configurar Conexão", self)
        config_bd_action.triggered.connect(self.on_config_bd_clicked)

        menu_config.addAction(config_bd_action)

        # ===== Menu Ajuda =====
        menu_ajuda = QMenu("Ajuda", self)

        # Ação Documentação
        ajuda_action = QAction("Documentação", self)
        ajuda_action.triggered.connect(self.on_ajuda_clicked)

        menu_ajuda.addAction(ajuda_action)

        # ===== Menu Sobre =====
        menu_sobre = QMenu("Sobre", self)

        # Ação Versão
        sobre_action = QAction("Versão", self)
        sobre_action.triggered.connect(self.on_sobre_clicked)

        menu_sobre.addAction(sobre_action)

        # Adicionar todos os menus à barra
        menu_bar.addMenu(menu_inicio)
        menu_bar.addMenu(menu_config)
        menu_bar.addMenu(menu_ajuda)
        menu_bar.addMenu(menu_sobre)

        self.setMenuBar(menu_bar)

    def on_config_bd_clicked(self):
        # Primeiro verificar a senha
        if not self.verificar_senha():
            return

        # Se a senha estiver correta, mostrar janela de configuração
        self.mostrar_janela_configuracao()

    def verificar_senha(self):
        # Calcula a senha baseada na data atual
        hoje = datetime.now()
        senha_correta = (30676 * hoje.month * hoje.day) + hoje.year

        # Cria diálogo de autenticação
        dialog = QDialog(self)
        dialog.setWindowTitle("Autenticação Requerida")

        layout = QVBoxLayout()
        lbl_info = QLabel("Digite a senha de acesso:")
        input_senha = QLineEdit()
        input_senha.setEchoMode(QLineEdit.Password)
        btn_ok = QPushButton("OK")

        # Estilização
        dialog.setStyleSheet(
            """
            QDialog {
                background-color: #f5f5f5;
            }
            QLabel {
                font-size: 14px;
                color: #333;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ccc;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """
        )

        def validar():
            try:
                if int(input_senha.text()) == senha_correta:
                    dialog.accept()
                else:
                    QMessageBox.critical(
                        dialog, "Erro", "Senha incorreta!", QMessageBox.Ok
                    )
            except ValueError:
                QMessageBox.critical(
                    dialog, "Erro", "Digite apenas números!", QMessageBox.Ok
                )

        btn_ok.clicked.connect(validar)

        layout.addWidget(lbl_info)
        layout.addWidget(input_senha)
        layout.addWidget(btn_ok)
        dialog.setLayout(layout)

        return dialog.exec() == QDialog.Accepted

    def mostrar_janela_configuracao(self):
        from PySide6.QtWidgets import QDialog, QFormLayout, QLineEdit, QDialogButtonBox

        dialog = QDialog(self)
        dialog.setWindowTitle("Configuração do Banco de Dados")

        layout = QFormLayout()

        # Campos de configuração
        host = QLineEdit()
        database = QLineEdit()
        user = QLineEdit()
        password = QLineEdit()
        password.setEchoMode(QLineEdit.Password)

        layout.addRow("Servidor:", host)
        layout.addRow("Banco de Dados:", database)
        layout.addRow("Usuário:", user)
        layout.addRow("Senha:", password)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel,
            parent=dialog
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addRow(buttons)
        dialog.setLayout(layout)

        if dialog.exec():
            print("Salvar configurações:", {
                "host": host.text(),
                "database": database.text(),
                "user": user.text(),
                "password": password.text()
            })

    def on_ajuda_clicked(self):
        from PySide6.QtWidgets import QMessageBox

        QMessageBox.information(
            self,
            "Ajuda",
            "Manual do Sistema:\n\n1. Importar: Carregue arquivos XLS/XLSX\n2. Exportar: Salve dados em CSV\n3. Procedimentos: Execute scripts SQL",
            QMessageBox.Ok,
        )

    def on_sobre_clicked(self):
        from PySide6.QtWidgets import QMessageBox

        QMessageBox.about(
            self,
            "Sobre",
            "Sistema Firebird v1.0\n\nDesenvolvido por [Sua Empresa]\n2024",
        )

    def setup_content_area(self):
        # Stack para as diferentes telas
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        # Criar páginas com botão de voltar
        self.pages = {
            "Importar": self.create_page("Área de Importação"),
            "Exportar": self.create_page("Área de Exportação"),
            "Procedimentos": self.create_page("Procedimentos Armazenados"),
            "Relatórios": self.create_page("Relatórios Personalizados")
        }

        for name, widget in self.pages.items():
            self.stacked_widget.addWidget(widget)

    def create_page(self, title):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)  # Remove margens da página
        layout.setSpacing(0)

        # --- Cabeçalho Fixo ---
        header = QWidget()
        header.setFixedHeight(50)  # Altura fixa para o cabeçalho
        header.setStyleSheet("background-color: #f0f0f0; border-bottom: 1px solid #ddd;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)  # Margens internas

        # Título
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet(
            """
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #333;
            }
        """
        )
        header_layout.addWidget(lbl_title)

        # Espaçador para empurrar o botão para a direita
        header_layout.addStretch()

        # Botão Voltar
        btn_voltar = QPushButton("← Voltar")
        btn_voltar.setFixedSize(100, 30)
        btn_voltar.setStyleSheet(
            """
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """
        )
        btn_voltar.clicked.connect(self.show_main_buttons)
        header_layout.addWidget(btn_voltar)

        layout.addWidget(header, alignment=Qt.AlignTop)  # Fixa no topo

        # --- Área de Conteúdo ---
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.addWidget(QLabel("Conteúdo específico da página..."))

        # Adiciona espaço expansível abaixo do conteúdo
        content_layout.addStretch()

        layout.addWidget(content)

        return page

    def setup_main_buttons(self):
        # Widget container para os botões
        self.buttons_widget = QWidget()
        grid = QGridLayout(self.buttons_widget)
        grid.setContentsMargins(50, 50, 50, 50)
        grid.setSpacing(20)

        # Estilo dos botões
        btn_style = """
            QPushButton {
                background-color: #3498db;
                color: white;
                font-size: 16px;
                border-radius: 10px;
                min-width: 150px;
                min-height: 150px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """

        # Criar e posicionar botões
        self.btn_importar = QPushButton("Importar")
        self.btn_exportar = QPushButton("Exportar")
        self.btn_procedimentos = QPushButton("Procedimentos")
        self.btn_relatorios = QPushButton("Relatórios")

        for btn in [self.btn_importar, self.btn_exportar, 
                   self.btn_procedimentos, self.btn_relatorios]:
            btn.setStyleSheet(btn_style)
            btn.clicked.connect(self.on_button_clicked)

        grid.addWidget(self.btn_importar, 0, 0)
        grid.addWidget(self.btn_exportar, 0, 1)
        grid.addWidget(self.btn_procedimentos, 1, 0)
        grid.addWidget(self.btn_relatorios, 1, 1)

        # Adicionar espaçadores para centralizar
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)

    def on_button_clicked(self):
        sender = self.sender()
        index = list(self.pages.keys()).index(sender.text())
        self.stacked_widget.setCurrentIndex(index)
        self.buttons_widget.hide()
        self.stacked_widget.show()

    def show_main_buttons(self):
        self.stacked_widget.hide()
        self.main_layout.insertWidget(0, self.buttons_widget)
        self.buttons_widget.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
