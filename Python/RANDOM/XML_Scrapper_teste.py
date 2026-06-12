import sys
import os
import re
from lxml import etree
import pandas as pd
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QPushButton,
    QWidget,
    QFileDialog,
    QDialog,
    QComboBox,
    QLineEdit,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHBoxLayout,
    QVBoxLayout,
    QGroupBox,
    QHeaderView,
    QListWidget,
    QAbstractItemView,
)
from PyQt6.QtCore import Qt, QThreadPool, QRunnable
from PyQt6.QtGui import QIcon

# ============================================================
# Namespaces e constantes
# ============================================================
NAMESPACES = {"ns": "http://www.portalfiscal.inf.br/nfe"}

DEFAULT_FIELDS = [
    ("Número", "//ns:infNFe/ns:ide/ns:nNF", "documento"),
    ("Modelo", "//ns:infNFe/ns:ide/ns:mod", "documento"),
    ("Série", "//ns:infNFe/ns:ide/ns:serie", "documento"),
    ("NItem", "@nItem", "item"),
    ("Código", "ns:prod/ns:cProd", "item"),
    ("Produto", "ns:prod/ns:xProd", "item"),
    ("NCM", "ns:prod/ns:NCM", "item"),
    ("Quantidade", "ns:prod/ns:qCom", "item"),
    ("Valor Un", "ns:prod/ns:vUnCom", "item"),
    ("Desconto", "ns:prod/ns:vDesc", "item"),
    ("Origem ICMS", "ns:imposto/ns:ICMS/*/ns:orig", "item"),
    ("CST ICMS", "ns:imposto/ns:ICMS/*/ns:CST", "item"),
    ("CFOP", "ns:prod/ns:CFOP", "item"),
    ("BC ICMS", "ns:imposto/ns:ICMS/*/ns:vBC", "item"),
    ("Aliq ICMS", "ns:imposto/ns:ICMS/*/ns:pICMS", "item"),
    ("Valor ICMS", "ns:imposto/ns:ICMS/*/ns:vICMS", "item"),
    ("BC ICMS ST", "ns:imposto/ns:ICMS/ns:ICMS60/ns:vBCSTRet", "item"),
    ("ICMS Sub", "ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSubstituto", "item"),
    ("ICMS Ret", "ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSTRet", "item"),
    ("CST PIS", "ns:imposto/ns:PIS/*/ns:CST", "item"),
    ("BC PIS", "ns:imposto/ns:PIS/*/ns:vBC", "item"),
    ("VL PIS", "ns:imposto/ns:PIS/*/ns:vPIS", "item"),
    ("CST COFINS", "ns:imposto/ns:COFINS/*/ns:CST", "item"),
    ("BC COFINS", "ns:imposto/ns:COFINS/*/ns:vBC", "item"),
    ("VL COFINS", "ns:imposto/ns:COFINS/*/ns:vCOFINS", "item"),
]

C190_FIELDS = [
    ("VL_OPR", "ns:prod/ns:vProd", "item"),
    ("BC_ICMS", "ns:imposto/ns:ICMS/*/ns:vBC", "item"),
    ("VL_ICMS", "ns:imposto/ns:ICMS/*/ns:vICMS", "item"),
    ("BC_ICMS_ST", "ns:imposto/ns:ICMS/ns:ICMS60/ns:vBCSTRet", "item"),
    ("VL_ICMS_ST", "ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSTRet", "item"),
    ("VL_IPI", "ns:imposto/ns:IPI/*/ns:vIPI", "item"),
    ("VL_PIS", "ns:imposto/ns:PIS/*/ns:vPIS", "item"),
    ("VL_COFINS", "ns:imposto/ns:COFINS/*/ns:vCOFINS", "item"),
]

# Agrupamento C190 – campos que variam por item agora têm escopo 'item'
C190_GROUPING = [
    ("Número", "ide > nNF", "documento"),
    ("Série", "ide > serie", "documento"),
    ("Modelo", "ide > mod", "documento"),
    ("CST_ICMS", "imposto > ICMS > * > CST", "item"),
    ("CFOP", "prod > CFOP", "item"),
    ("Aliq_ICMS", "imposto > ICMS > * > pICMS", "item"),
]


def xpath_to_regex(xpath):
    if xpath.startswith("@"):
        attr_name = xpath[1:]
        return rf'(?<=[ "\']){attr_name}[ "\']?=[ "\']?)([^"\'<>]+)(?=[ "\']?[ />])'
    tag_name = xpath.split("/")[-1].split(":")[-1]
    tag_name = re.escape(tag_name)
    return rf"(?<=<ns?:{tag_name}>)(.*?)(?=</ns?:{tag_name}>)"


def get_default_fields_for_mode(mode):
    if mode == "Tag":
        return [list(f) for f in DEFAULT_FIELDS]
    elif mode == "Regex":
        return [
            [nome, xpath_to_regex(xpath), escopo]
            for nome, xpath, escopo in DEFAULT_FIELDS
        ]
    elif mode == "C190_Tag":
        return [list(f) for f in C190_FIELDS]
    elif mode == "C190_Regex":
        return [
            [nome, xpath_to_regex(xpath), escopo] for nome, xpath, escopo in C190_FIELDS
        ]
    return []


# ============================================================
# Processador de XML (thread separada)
# ============================================================
class XMLProcessor(QRunnable):
    def __init__(self, file_path, fields, grouping_fields, content_mode):
        super().__init__()
        self.file_path = file_path
        self.fields = fields
        self.grouping_fields = grouping_fields  # (nome, expr, is_tag, escopo)
        self.content_mode = content_mode
        self.result = None

    def run(self):
        self.result = self.process_xml()

    def process_xml(self):
        try:
            parser = etree.XMLParser(recover=True, encoding="utf-8")
            tree = etree.parse(self.file_path, parser)
            root = tree.getroot()

            # Separa campos de agrupamento por escopo
            doc_group = [g for g in self.grouping_fields if g[3] == "documento"]
            item_group = [g for g in self.grouping_fields if g[3] == "item"]

            # Extrai valores de documento (raiz)
            doc_values = {}
            for nome, expr, is_tag, _ in doc_group:
                doc_values[nome] = self._extract_grouping(root, expr, is_tag) or ""

            # Dados do documento (campos de conteúdo com escopo 'documento')
            doc_data = {}
            for field_name, expr, scope in self.fields:
                if scope == "documento":
                    doc_data[field_name] = self._extract_value(root, expr)
            doc_data.update(doc_values)

            # Processa itens
            dets = root.xpath("//ns:det", namespaces=NAMESPACES)
            if not dets:
                # Se não houver itens, ainda assim retorna uma linha com os dados do documento
                row = doc_data.copy()
                for g in item_group:
                    row[g[0]] = ""
                return [row]

            rows = []
            for det in dets:
                row = doc_data.copy()
                # Extrai campos de agrupamento do item
                for nome, expr, is_tag, _ in item_group:
                    val = self._extract_grouping(det, expr, is_tag, from_item=True)
                    row[nome] = val if val else ""
                # Extrai campos de conteúdo do item
                for field_name, expr, scope in self.fields:
                    if scope == "item":
                        row[field_name] = self._extract_value(det, expr)
                rows.append(row)
            return rows
        except Exception as e:
            print(f"Erro: {self.file_path} - {e}")
            return []

    def _extract_grouping(self, element, expr, is_tag, from_item=False):
        """Extrai valor de agrupamento. Se from_item=True, o caminho já é relativo ao det."""
        try:
            if is_tag:
                if from_item:
                    # Caminho relativo ao det: já vem sem './/'
                    xpath = "./" + "/".join([f"ns:{p}" for p in expr.split(" > ")])
                else:
                    xpath = ".//" + "/".join([f"ns:{p}" for p in expr.split(" > ")])
                elems = element.xpath(xpath, namespaces=NAMESPACES)
                return elems[0].text.strip() if elems else None
            else:
                # Regex: processa no XML completo (tostring do elemento raiz)
                root = element.getroottree().getroot() if not from_item else element
                xml_str = etree.tostring(root, encoding="unicode")
                match = re.search(expr, xml_str, re.DOTALL)
                return match.group(0).strip() if match else None
        except:
            return None

    def _extract_value(self, element, expr):
        try:
            if self.content_mode == "Tag":
                if expr.startswith("@"):
                    return element.get(expr[1:])
                elems = element.xpath(expr, namespaces=NAMESPACES)
                return elems[0].text.strip() if elems else None
            else:
                root = element.getroottree().getroot()
                xml_str = etree.tostring(root, encoding="unicode")
                match = re.search(expr, xml_str, re.DOTALL)
                if match:
                    return (
                        match.group(1).strip()
                        if match.lastindex
                        else match.group(0).strip()
                    )
                return None
        except:
            return None


# ============================================================
# Diálogos
# ============================================================
class GroupingFieldDialog(QDialog):
    def __init__(
        self,
        mode,
        current_name="",
        current_expr="",
        current_scope="documento",
        parent=None,
    ):
        super().__init__(parent)
        self.mode = mode
        self.setWindowTitle(f"Campo de Agrupamento ({mode})")
        self.setModal(True)
        self.resize(500, 450)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Nome (usado como cabeçalho):"))
        self.name_edit = QLineEdit(current_name)
        layout.addWidget(self.name_edit)

        layout.addWidget(
            QLabel(
                f"{'Caminho da Tag (ex: ide > nNF)' if mode == 'Tag' else 'Expressão Regular'}:"
            )
        )
        self.expr_edit = QLineEdit(current_expr)
        layout.addWidget(self.expr_edit)

        layout.addWidget(QLabel("Escopo:"))
        self.scope_combo = QComboBox()
        self.scope_combo.addItems(["documento", "item"])
        self.scope_combo.setCurrentText(current_scope)
        layout.addWidget(self.scope_combo)

        # Sugestões (apenas campos de documento originais)
        layout.addWidget(QLabel("Sugestões (clique duas vezes):"))
        self.suggest_table = QTableWidget()
        self.suggest_table.setColumnCount(2)
        self.suggest_table.setHorizontalHeaderLabels(["Nome", "Expressão"])
        self.suggest_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        suggestions = []
        for nome, xpath, escopo in DEFAULT_FIELDS:
            if escopo == "documento":
                expr = (
                    xpath.replace("//ns:", "").replace("ns:", "").replace("/", " > ")
                    if mode == "Tag"
                    else xpath_to_regex(xpath)
                )
                suggestions.append((nome, expr))
        self.suggest_table.setRowCount(len(suggestions))
        for i, (nome, expr) in enumerate(suggestions):
            self.suggest_table.setItem(i, 0, QTableWidgetItem(nome))
            self.suggest_table.setItem(i, 1, QTableWidgetItem(expr))
        self.suggest_table.itemDoubleClicked.connect(self.on_suggest_double_click)
        layout.addWidget(self.suggest_table)

        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancelar")
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def on_suggest_double_click(self, item):
        row = item.row()
        expr = self.suggest_table.item(row, 1).text()
        self.expr_edit.setText(expr)
        if not self.name_edit.text():
            self.name_edit.setText(self.suggest_table.item(row, 0).text())

    def get_data(self):
        nome = self.name_edit.text().strip()
        expr = self.expr_edit.text().strip()
        scope = self.scope_combo.currentText()
        if not expr:
            return None, None, None
        if not nome:
            nome = expr
        return nome, expr, scope


class ShowFieldsDialog(QDialog):
    def __init__(self, title, fields, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(700, 400)
        layout = QVBoxLayout(self)
        table = QTableWidget()
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["Nome", "Expressão", "Escopo"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setRowCount(len(fields))
        for i, (nome, expr, escopo) in enumerate(fields):
            table.setItem(i, 0, QTableWidgetItem(nome))
            table.setItem(i, 1, QTableWidgetItem(expr))
            table.setItem(i, 2, QTableWidgetItem(escopo))
        layout.addWidget(table)
        btn = QPushButton("Fechar")
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)


class EditFieldsDialog(QDialog):
    def __init__(self, fields, mode, parent=None):
        super().__init__(parent)
        self.fields = fields
        self.mode = mode
        self.setWindowTitle(f"Editar Campos ({mode})")
        self.resize(800, 500)
        self.setModal(True)
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Nome", "Expressão", "Escopo"])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._populate()
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Adicionar")
        edit_btn = QPushButton("Editar")
        remove_btn = QPushButton("Remover")
        restore_btn = QPushButton("Restaurar Padrão")
        save_btn = QPushButton("Salvar")
        cancel_btn = QPushButton("Cancelar")
        add_btn.clicked.connect(self._add)
        edit_btn.clicked.connect(self._edit)
        remove_btn.clicked.connect(self._remove)
        restore_btn.clicked.connect(self._restore)
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(remove_btn)
        btn_layout.addWidget(restore_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def _populate(self):
        self.table.setRowCount(len(self.fields))
        for i, (nome, expr, escopo) in enumerate(self.fields):
            self.table.setItem(i, 0, QTableWidgetItem(nome))
            self.table.setItem(i, 1, QTableWidgetItem(expr))
            self.table.setItem(i, 2, QTableWidgetItem(escopo))

    def _add(self):
        dialog = FieldEditDialog(self.mode, self)
        if dialog.exec():
            self.fields.append(dialog.get_data())
            self._populate()

    def _edit(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Seleção", "Selecione um campo.")
            return
        nome, expr, escopo = self.fields[row]
        dialog = FieldEditDialog(self.mode, self, nome, expr, escopo)
        if dialog.exec():
            self.fields[row] = dialog.get_data()
            self._populate()

    def _remove(self):
        row = self.table.currentRow()
        if row >= 0:
            del self.fields[row]
            self._populate()

    def _restore(self):
        self.fields = get_default_fields_for_mode(self.mode)
        self._populate()


class FieldEditDialog(QDialog):
    def __init__(self, mode, parent=None, nome="", expr="", escopo="item"):
        super().__init__(parent)
        self.mode = mode
        self.setWindowTitle("Campo")
        self.setModal(True)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Nome:"))
        self.nome_edit = QLineEdit(nome)
        layout.addWidget(self.nome_edit)
        layout.addWidget(QLabel("Expressão:" if mode == "Tag" else "Regex:"))
        self.expr_edit = QLineEdit(expr)
        layout.addWidget(self.expr_edit)
        layout.addWidget(QLabel("Escopo:"))
        self.escopo_combo = QComboBox()
        self.escopo_combo.addItems(["documento", "item"])
        self.escopo_combo.setCurrentText(escopo)
        layout.addWidget(self.escopo_combo)
        btn_layout = QHBoxLayout()
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancelar")
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

    def get_data(self):
        return (
            self.nome_edit.text().strip(),
            self.expr_edit.text().strip(),
            self.escopo_combo.currentText(),
        )


class GroupingEditorDialog(QDialog):
    def __init__(self, grouping_fields, parent=None):
        super().__init__(parent)
        self.grouping_fields = grouping_fields[:]  # (nome, expr, is_tag, escopo)
        self.setWindowTitle("Editar Agrupamentos")
        self.resize(550, 450)
        self.setModal(True)
        layout = QVBoxLayout(self)

        self.list_widget = QListWidget()
        self._refresh_list()
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()
        add_tag_btn = QPushButton("Adicionar Tag")
        add_regex_btn = QPushButton("Adicionar Regex")
        edit_btn = QPushButton("Editar")
        remove_btn = QPushButton("Remover")
        up_btn = QPushButton("▲")
        down_btn = QPushButton("▼")
        load_c190_btn = QPushButton("C190")
        load_default_btn = QPushButton("Padrão (NF/Série/Mod)")
        clear_btn = QPushButton("Limpar")

        add_tag_btn.clicked.connect(lambda: self.add_field("Tag"))
        add_regex_btn.clicked.connect(lambda: self.add_field("Regex"))
        edit_btn.clicked.connect(self.edit_field)
        remove_btn.clicked.connect(self.remove_field)
        up_btn.clicked.connect(self.move_up)
        down_btn.clicked.connect(self.move_down)
        load_c190_btn.clicked.connect(self.load_c190)
        load_default_btn.clicked.connect(self.load_default)
        clear_btn.clicked.connect(self.clear_fields)

        btn_layout.addWidget(add_tag_btn)
        btn_layout.addWidget(add_regex_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(remove_btn)
        btn_layout.addWidget(up_btn)
        btn_layout.addWidget(down_btn)
        layout.addLayout(btn_layout)

        quick_layout = QHBoxLayout()
        quick_layout.addWidget(load_c190_btn)
        quick_layout.addWidget(load_default_btn)
        quick_layout.addWidget(clear_btn)
        layout.addLayout(quick_layout)

        button_box = QHBoxLayout()
        ok_btn = QPushButton("OK")
        cancel_btn = QPushButton("Cancelar")
        ok_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        button_box.addStretch()
        button_box.addWidget(ok_btn)
        button_box.addWidget(cancel_btn)
        layout.addLayout(button_box)

    def _refresh_list(self):
        self.list_widget.clear()
        for nome, expr, is_tag, escopo in self.grouping_fields:
            tipo = "Tag" if is_tag else "Regex"
            self.list_widget.addItem(f"{nome} [{tipo}][{escopo}] : {expr}")

    def add_field(self, mode):
        dialog = GroupingFieldDialog(mode, parent=self)
        if dialog.exec():
            nome, expr, escopo = dialog.get_data()
            if nome and expr:
                self.grouping_fields.append((nome, expr, mode == "Tag", escopo))
                self._refresh_list()

    def edit_field(self):
        row = self.list_widget.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um campo para editar.")
            return
        nome, expr, is_tag, escopo = self.grouping_fields[row]
        mode = "Tag" if is_tag else "Regex"
        dialog = GroupingFieldDialog(mode, nome, expr, escopo, self)
        if dialog.exec():
            new_nome, new_expr, new_escopo = dialog.get_data()
            if new_nome and new_expr:
                self.grouping_fields[row] = (new_nome, new_expr, is_tag, new_escopo)
                self._refresh_list()

    def remove_field(self):
        row = self.list_widget.currentRow()
        if row >= 0:
            del self.grouping_fields[row]
            self._refresh_list()

    def move_up(self):
        row = self.list_widget.currentRow()
        if row > 0:
            self.grouping_fields[row], self.grouping_fields[row - 1] = (
                self.grouping_fields[row - 1],
                self.grouping_fields[row],
            )
            self._refresh_list()
            self.list_widget.setCurrentRow(row - 1)

    def move_down(self):
        row = self.list_widget.currentRow()
        if row < len(self.grouping_fields) - 1:
            self.grouping_fields[row], self.grouping_fields[row + 1] = (
                self.grouping_fields[row + 1],
                self.grouping_fields[row],
            )
            self._refresh_list()
            self.list_widget.setCurrentRow(row + 1)

    def load_c190(self):
        # C190_GROUPING tem (nome, expr, escopo). Adiciona is_tag=True para compatibilidade
        self.grouping_fields = [(nome, expr, True, escopo) for nome, expr, escopo in C190_GROUPING]
        self._refresh_list()

    def load_default(self):
        self.grouping_fields = [
            ("Número", "ide > nNF", True, "documento"),
            ("Série", "ide > serie", True, "documento"),
            ("Modelo", "ide > mod", True, "documento"),
        ]
        self._refresh_list()

    def clear_fields(self):
        self.grouping_fields = []
        self._refresh_list()

    def get_fields(self):
        return self.grouping_fields


# ============================================================
# Janela principal (interface compacta)
# ============================================================
class XMLExtractorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.file_paths = []
        self.save_location = ""
        self.fields = get_default_fields_for_mode("Tag")
        # Inicializa com agrupamento padrão (documento)
        self.grouping_fields = [
            ("Número", "ide > nNF", True, "documento"),
            ("Série", "ide > serie", True, "documento"),
            ("Modelo", "ide > mod", True, "documento"),
        ]
        self.initUI()
        self.custom_tag_fields = None      # campos personalizados do modo Tag
        self.custom_regex_fields = None    # campos personalizados do modo Regex

    def initUI(self):
        if hasattr(sys, "_MEIPASS"):
            icon_path = os.path.join(sys._MEIPASS, "icon.ico")
        else:
            icon_path = os.path.abspath("icon.ico")
        self.setWindowTitle("XML Extractor")
        self.setFixedSize(630, 320)
        # Centraliza
        screen = self.screen().availableGeometry()
        x = (screen.width() - 630) // 2
        y = (screen.height() - 320) // 2
        self.setGeometry(x, y, 630, 320)
        self.setWindowIcon(QIcon(icon_path))

        self.setStyleSheet("""
            QWidget { color: white; font-size: 13px; font-family: Arial; background-color: #1f1f1f; }
            QPushButton { background-color: #7d0e0e; color: white; border-radius: 4px; padding: 5px; }
            QPushButton:hover { background-color: #9d0e0e; }
            QLabel { font-weight: bold; margin: 2px 0; }
            QLineEdit, QTextEdit { background-color: #4f4f4f; border: 1px solid #BDC3C7; border-radius: 4px; padding: 3px; }
            QComboBox { background-color: #303134; color: white; border-radius: 4px; padding: 3px; }
            QComboBox:hover { background-color: #404144; }
            QComboBox::drop-down:button { background-color: #7d0e0e; width: 12px; border-radius: 3px; }
            QComboBox::drop-down:hover { background-color: #9d0e0e; }
        """)

        central = QWidget(self)
        self.setCentralWidget(central)

        # Linha 1: Seleção de arquivos
        self.select_combo = QComboBox(central)
        self.select_combo.addItems(["Pasta", "Arquivos"])
        self.select_combo.setGeometry(20, 20, 80, 28)

        self.select_btn = QPushButton("Selecionar", central)
        self.select_btn.setGeometry(110, 20, 80, 28)
        self.select_btn.clicked.connect(self.select_files_or_folder)

        self.file_count_label = QLabel("Arquivos: 0", central)
        self.file_count_label.setGeometry(200, 20, 360, 28)

        # Linha 2: Agrupamento
        self.grouping_btn = QPushButton("Agrupamento...", central)
        self.grouping_btn.setGeometry(20, 70, 130, 28)
        self.grouping_btn.clicked.connect(self.open_grouping_editor)

        self.grouping_summary = QLabel("Número, Série, Modelo", central)
        self.grouping_summary.setGeometry(160, 70, 200, 28)
        self.grouping_summary.setStyleSheet("font-weight: normal; color: #cccccc;")

        self.check_group_btn = QPushButton("Verificar", central)
        self.check_group_btn.setGeometry(420, 70, 80, 28)
        self.check_group_btn.clicked.connect(self.check_grouping_count)

        self.group_count_label = QLabel("Grupos: 0", central)
        self.group_count_label.setGeometry(510, 70, 100, 28)

        # Linha 3: Conteúdo
        self.content_mode_combo = QComboBox(central)
        self.content_mode_combo.addItems(
            [
                "Tag Padrão",
                "Regex Padrão",
                "Tag Personalizado",
                "Regex Personalizado",
                "C190 (Agregado)",
            ]
        )
        self.content_mode_combo.setGeometry(20, 120, 160, 28)
        self.content_mode_combo.currentTextChanged.connect(self.on_content_mode_changed)

        self.edit_content_btn = QPushButton("Editar", central)
        self.edit_content_btn.setGeometry(190, 120, 80, 28)
        self.edit_content_btn.clicked.connect(self.open_fields_editor)
        self.edit_content_btn.setEnabled(False)

        self.content_summary = QLabel("25 campos (Tag)", central)
        self.content_summary.setGeometry(280, 120, 200, 28)
        self.content_summary.setStyleSheet("font-weight: normal; color: #cccccc;")

        self.check_content_btn = QPushButton("Verificar", central)
        self.check_content_btn.setGeometry(420, 120, 80, 28)
        self.check_content_btn.clicked.connect(self.check_content_validity)

        self.content_check_label = QLabel("Não verificado", central)
        self.content_check_label.setGeometry(510, 120, 100, 28)
        self.content_check_label.setStyleSheet("color: #aaaaaa; font-weight: normal;")

        # Linha 4: Salvamento
        self.save_btn = QPushButton("Salvar como...", central)
        self.save_btn.setGeometry(20, 170, 130, 28)
        self.save_btn.clicked.connect(self.select_save_location)

        self.save_location_label = QLabel("Nenhum local selecionado", central)
        self.save_location_label.setGeometry(160, 170, 400, 28)
        self.save_location_label.setWordWrap(True)

        # Botão Extrair
        self.extract_btn = QPushButton("Extrair", central)
        self.extract_btn.setGeometry(210, 220, 260, 60)
        self.extract_btn.setStyleSheet("font-size: 22px; background-color: #9d0e0e;")
        self.extract_btn.clicked.connect(self.start_extraction)

        # Ajuda
        self.help_btn = QPushButton("?", central)
        self.help_btn.setGeometry(580, 20, 30, 28)
        self.help_btn.clicked.connect(self.show_help)

        self._update_ui_state()

    def _update_ui_state(self):
        if not self.grouping_fields:
            self.grouping_summary.setText("Nenhum campo")
        else:
            nomes = [f[0] for f in self.grouping_fields]
            self.grouping_summary.setText(
                ", ".join(nomes[:3]) + ("..." if len(nomes) > 3 else "")
            )

        mode = self.content_mode_combo.currentText()
        self.edit_content_btn.setEnabled(
            mode in ("Tag Personalizado", "Regex Personalizado")
        )

        if mode == "Tag Padrão":
            self.content_summary.setText("25 campos (Tag)")
        elif mode == "Regex Padrão":
            self.content_summary.setText("25 campos (Regex)")
        elif mode == "C190 (Agregado)":
            self.content_summary.setText("8 campos (C190)")
        else:
            self.content_summary.setText(
                f"{len(self.fields)} campos personalizados"
                if self.fields
                else "Nenhum campo"
            )

        self.check_group_btn.setEnabled(len(self.file_paths) > 0)
        self.check_content_btn.setEnabled(len(self.file_paths) > 0)

    # Seleção de arquivos
    def select_files_or_folder(self):
        if self.select_combo.currentText() == "Pasta":
            folder = QFileDialog.getExistingDirectory(self, "Selecionar Pasta")
            if folder:
                self.file_paths = [
                    os.path.join(folder, f)
                    for f in os.listdir(folder)
                    if f.lower().endswith(".xml")
                ]
        else:
            files, _ = QFileDialog.getOpenFileNames(
                self, "Arquivos XML", "", "XML Files (*.xml)"
            )
            self.file_paths = files
        self.file_count_label.setText(f"Arquivos: {len(self.file_paths)}")
        self._update_ui_state()

    # Agrupamento
    def open_grouping_editor(self):
        dialog = GroupingEditorDialog(self.grouping_fields, self)
        if dialog.exec():
            self.grouping_fields = dialog.get_fields()
            self._update_ui_state()

    def check_grouping_count(self):
        if not self.file_paths or not self.grouping_fields:
            self.group_count_label.setText("Grupos: 0")
            return
        group_keys = set()
        for fp in self.file_paths[:200]:
            try:
                parser = etree.XMLParser(recover=True)
                tree = etree.parse(fp, parser)
                root = tree.getroot()
                dets = root.xpath("//ns:det", namespaces=NAMESPACES)
                doc_group = [g for g in self.grouping_fields if g[3] == "documento"]
                item_group = [g for g in self.grouping_fields if g[3] == "item"]

                doc_vals = {}
                for nome, expr, is_tag, _ in doc_group:
                    val = self._extract_grouping_value(root, expr, is_tag)
                    doc_vals[nome] = val if val else ""

                if dets:
                    for det in dets:
                        vals = doc_vals.copy()
                        for nome, expr, is_tag, _ in item_group:
                            val = self._extract_grouping_value(
                                det, expr, is_tag, from_item=True
                            )
                            vals[nome] = val if val else ""
                        group_keys.add("|".join(vals.values()))
                else:
                    group_keys.add("|".join(doc_vals.values()))
            except:
                continue
        self.group_count_label.setText(f"Grupos: {len(group_keys)}")

    def _extract_grouping_value(self, element, expr, is_tag, from_item=False):
        try:
            if is_tag:
                if from_item:
                    xpath = "./" + "/".join([f"ns:{p}" for p in expr.split(" > ")])
                else:
                    xpath = ".//" + "/".join([f"ns:{p}" for p in expr.split(" > ")])
                elems = element.xpath(xpath, namespaces=NAMESPACES)
                return elems[0].text.strip() if elems else None
            else:
                root = element.getroottree().getroot() if not from_item else element
                xml_str = etree.tostring(root, encoding="unicode")
                match = re.search(expr, xml_str, re.DOTALL)
                return match.group(0).strip() if match else None
        except:
            return None

    # Conteúdo
    def on_content_mode_changed(self, text):
        if text == "Tag Padrão":
            self.fields = get_default_fields_for_mode("Tag")
        elif text == "Regex Padrão":
            self.fields = get_default_fields_for_mode("Regex")
        elif text == "Tag Personalizado":
            if self.custom_tag_fields is None:
                self.custom_tag_fields = get_default_fields_for_mode("Tag")
            self.fields = self.custom_tag_fields
        elif text == "Regex Personalizado":
            if self.custom_regex_fields is None:
                self.custom_regex_fields = get_default_fields_for_mode("Regex")
            self.fields = self.custom_regex_fields
        elif text == "C190 (Agregado)":
            self.fields = get_default_fields_for_mode("C190_Tag")
        self._update_ui_state()

    def open_fields_editor(self):
        mode = self.content_mode_combo.currentText()
        if mode not in ("Tag Personalizado", "Regex Personalizado"):
            return
        real_mode = "Tag" if "Tag" in mode else "Regex"
        # Passa uma cópia da lista atual para o diálogo
        dialog = EditFieldsDialog([list(f) for f in self.fields], real_mode, self)
        if dialog.exec():
            # Atualiza a lista e o atributo personalizado correspondente
            if real_mode == "Tag":
                self.custom_tag_fields = dialog.fields
            else:
                self.custom_regex_fields = dialog.fields
            self.fields = dialog.fields
            self._update_ui_state()

    def check_content_validity(self):
        if not self.file_paths:
            return
        fp = self.file_paths[0]
        try:
            tree = etree.parse(fp)
            root = tree.getroot()
            dets = root.xpath("//ns:det", namespaces=NAMESPACES)
            det_elem = dets[0] if dets else None

            found = False
            for nome, expr, escopo in self.fields:
                if escopo == "documento":
                    elem = root
                elif escopo == "item" and det_elem is not None:
                    elem = det_elem
                else:
                    continue

                if expr.startswith("@"):
                    val = elem.get(expr[1:])
                else:
                    elems = elem.xpath(expr, namespaces=NAMESPACES)
                    val = elems[0].text if elems else None
                if val:
                    found = True
                    break

            self.content_check_label.setText("Válido" if found else "Inválido")
            self.content_check_label.setStyleSheet(
                "color: #00cc00;" if found else "color: #cc0000;"
            )
        except Exception:
            self.content_check_label.setText("Erro")

    # Salvamento
    def select_save_location(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Salvar Excel", "", "Excel Files (*.xlsx)"
        )
        if path:
            self.save_location = path
            self.save_location_label.setText(path)

    # Extração
    def start_extraction(self):
        if not self.file_paths:
            QMessageBox.warning(self, "Erro", "Selecione arquivos XML.")
            return
        if not self.save_location:
            QMessageBox.warning(self, "Erro", "Selecione o local de salvamento.")
            return
        if not self.grouping_fields:
            QMessageBox.warning(
                self, "Erro", "Defina ao menos um campo de agrupamento."
            )
            return

        content_mode = self.content_mode_combo.currentText()
        if content_mode == "Tag Padrão":
            fields_to_use = get_default_fields_for_mode("Tag")
            extraction_mode = "Tag"
            aggregate = False
        elif content_mode == "Regex Padrão":
            fields_to_use = get_default_fields_for_mode("Regex")
            extraction_mode = "Regex"
            aggregate = False
        elif content_mode == "C190 (Agregado)":
            fields_to_use = get_default_fields_for_mode("C190_Tag")
            extraction_mode = "Tag"
            aggregate = True
        else:  # Personalizado
            real_mode = "Tag" if "Tag" in content_mode else "Regex"
            fields_to_use = self.fields
            extraction_mode = real_mode
            aggregate = False

        if not fields_to_use:
            QMessageBox.warning(self, "Erro", "Nenhum campo de conteúdo definido.")
            return

        self.extract_btn.setEnabled(False)
        self.statusBar().showMessage("Processando...")

        all_rows = []
        total = len(self.file_paths)
        for i, fp in enumerate(self.file_paths):
            self.statusBar().showMessage(
                f"Processando {i+1}/{total}: {os.path.basename(fp)}"
            )
            QApplication.processEvents()
            proc = XMLProcessor(
                fp, fields_to_use, self.grouping_fields, extraction_mode
            )
            proc.run()
            all_rows.extend(proc.result)

        self.statusBar().showMessage("Gerando Excel...")
        QApplication.processEvents()

        try:
            df = pd.DataFrame(all_rows)
            if df.empty:
                QMessageBox.warning(self, "Aviso", "Nenhum dado extraído.")
                self.extract_btn.setEnabled(True)
                self.statusBar().clearMessage()
                return

            group_cols = [g[0] for g in self.grouping_fields]
            missing = [c for c in group_cols if c not in df.columns]
            if missing:
                QMessageBox.critical(
                    self, "Erro", f"Colunas de agrupamento não encontradas: {missing}"
                )
                self.extract_btn.setEnabled(True)
                self.statusBar().clearMessage()
                return

            if aggregate:
                value_cols = [col for col in df.columns if col not in group_cols]
                for vc in value_cols:
                    df[vc] = pd.to_numeric(df[vc], errors="coerce").fillna(0)
                df_agg = df.groupby(group_cols, as_index=False)[value_cols].sum()
                df_out = df_agg

                with pd.ExcelWriter(self.save_location, engine="xlsxwriter") as writer:
                    df_out.to_excel(writer, sheet_name="C190", index=False)
                    workbook = writer.book
                    worksheet = writer.sheets["C190"]
                    max_row, max_col = df_out.shape
                    colunas = [{"header": col} for col in df_out.columns]
                    worksheet.add_table(
                        0,
                        0,
                        max_row,
                        max_col - 1,
                        {"columns": colunas, "style": "Table Style Medium 9"},
                    )
            else:
                with pd.ExcelWriter(self.save_location, engine="xlsxwriter") as writer:
                    df.to_excel(writer, sheet_name="Relatório", index=False)
                    workbook = writer.book
                    worksheet = writer.sheets["Relatório"]
                    max_row, max_col = df.shape
                    colunas = [{"header": col} for col in df.columns]
                    worksheet.add_table(
                        0,
                        0,
                        max_row,
                        max_col - 1,
                        {"columns": colunas, "style": "Table Style Medium 9"},
                    )

            QMessageBox.information(
                self, "Concluído", f"Arquivo salvo em:\n{self.save_location}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao salvar: {str(e)}")
        finally:
            self.extract_btn.setEnabled(True)
            self.statusBar().clearMessage()

    def show_help(self):
        QMessageBox.information(
            self,
            "Ajuda",
            "Agrupamento: defina os campos que identificam cada registro.\n"
            "• Campos de 'documento' são extraídos da raiz do XML.\n"
            "• Campos de 'item' (ex: CST, CFOP) são extraídos de cada item.\n"
            "Conteúdo: escolha o que extrair (tags padrão, regex ou C190).\n"
            "Use os botões '...' para configurações detalhadas.",
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = XMLExtractorApp()
    window.show()
    sys.exit(app.exec())
