# File: modules/config_page.py
import os
import configparser
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QMessageBox,
)
from PySide6.QtCore import Qt


class ConfigPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.rows = []
        self.init_ui()

    def init_ui(self):
        # Main layout aligned to top
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        layout.setAlignment(Qt.AlignTop)

        # Container for rows + add button, aligned top
        self.container = QVBoxLayout()
        self.container.setSpacing(5)
        self.container.setAlignment(Qt.AlignTop)
        layout.addLayout(self.container)

        # Add button row within container
        self.add_layout = QHBoxLayout()
        self.add_layout.setAlignment(Qt.AlignLeft)
        self.btn_add = QPushButton("+")
        self.btn_add.setFixedSize(30, 30)
        self.btn_add.setToolTip("Adicionar conexão")
        self.btn_add.clicked.connect(self.add_row)
        self.add_layout.addWidget(self.btn_add)
        self.add_layout.addStretch()
        self.container.addLayout(self.add_layout)

        # Save button at bottom, aligned right
        save_layout = QHBoxLayout()
        save_layout.setAlignment(Qt.AlignRight)
        btn_save = QPushButton("Salvar")
        btn_save.clicked.connect(self.save_to_file)
        save_layout.addWidget(btn_save)
        layout.addLayout(save_layout)

        # First mandatory row
        self.add_row()

    def add_row(self):
        # Insert new row above the add button layout
        idx = self.container.indexOf(self.add_layout)
        row = QHBoxLayout()
        row.setAlignment(Qt.AlignTop)
        le_host = QLineEdit()
        le_host.setPlaceholderText("HOST")
        le_alias = QLineEdit()
        le_alias.setPlaceholderText("ALIAS")
        le_user = QLineEdit()
        le_user.setPlaceholderText("USER")
        le_password = QLineEdit()
        le_password.setPlaceholderText("PASSWORD")
        le_password.setEchoMode(QLineEdit.Password)
        btn_remove = QPushButton("–")
        btn_remove.setFixedSize(30, 30)
        btn_remove.setToolTip("Remover conexão")
        btn_remove.clicked.connect(lambda: self.remove_row(row))
        for w in (le_host, le_alias, le_user, le_password, btn_remove):
            row.addWidget(w)
        self.container.insertLayout(idx, row)
        self.rows.append((row, le_host, le_alias, le_user, le_password))

    def remove_row(self, layout):
        if len(self.rows) <= 1:
            return
        for i, (l, *_) in enumerate(self.rows):
            if l is layout:
                while l.count():
                    item = l.takeAt(0)
                    w = item.widget()
                    if w:
                        w.deleteLater()
                self.container.removeItem(l)
                self.rows.pop(i)
                break

    def save_to_file(self):
        cfg = configparser.ConfigParser()
        for idx, (_l, host, alias, user, pwd) in enumerate(self.rows, 1):
            cfg[f"connection_{idx}"] = {
                "host": host.text().strip(),
                "alias": alias.text().strip(),
                "user": user.text().strip(),
                "password": pwd.text().strip(),
            }
        path, _ = QFileDialog.getSaveFileName(
            self, "Salvar .conf", os.getcwd(), "Config Files (*.conf)"
        )
        if not path:
            return
        try:
            with open(path, "w") as f:
                cfg.write(f)
            QMessageBox.information(self, "Sucesso", f"Salvo em {path}")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha: {e}")
