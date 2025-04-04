# Interface/Interface.py
import sys
import os
import sqlite3
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QMenu, QMenuBar,
    QWidget, QHBoxLayout, QVBoxLayout,
    QTreeWidget, QTreeWidgetItem,
    QTableWidget, QTableWidgetItem,
    QPushButton, QToolButton,
    QFileDialog, QMessageBox, QProgressDialog, QLabel,
    QToolBar, QAction, QSizePolicy
)
from PySide6.QtGui import QIcon, QKeySequence
from PySide6.QtCore import Qt, QObject, Signal, Slot, QThread, QSize

class FileWorker(QObject):
    progress = Signal(int)
    finished = Signal(list)
    error = Signal(str)

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
        self._is_running = True

    @Slot()
    def process_file(self):
        try:
            registros = []
            with open(self.file_path, 'r', encoding='latin-1') as file:
                lines = file.readlines()
                total = len(lines)
                
                for i, line in enumerate(lines):
                    if not self._is_running:
                        return
                    
                    line = line.strip()
                    if line:
                        registros.append(line.split('|')[1:-1])
                        self.progress.emit(int((i/total)*100))
            
            self.finished.emit(registros)
        except Exception as e:
            self.error.emit(str(e))

    @Slot()
    def cancel(self):
        self._is_running = False

class SPEDInterface(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SPED Assistant")
        self.setGeometry(100, 100, 1200, 800)
        self.current_block = None
        self.breadcrumb_path = []
        self.file_worker = None
        self.worker_thread = QThread()
        self.edits = {}
        self._setup_ui()
        self._create_menu()
        self._init_database()

    def _setup_ui(self):
        # Layout principal
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # Sidebar
        self.sidebar = QTreeWidget()
        self.sidebar.setHeaderLabel("Blocos SPED")
        self.sidebar.itemClicked.connect(self.on_sidebar_item_clicked)
        self.sidebar.setMinimumWidth(300)
        main_layout.addWidget(self.sidebar)

        # Área de conteúdo
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(5, 5, 5, 5)

        # Breadcrumb
        self.breadcrumb_widget = QWidget()
        breadcrumb_layout = QHBoxLayout(self.breadcrumb_widget)
        breadcrumb_layout.setContentsMargins(0, 0, 0, 0)
        
        self.back_button = QToolButton()
        self.back_button.setIcon(QIcon("Interface/Icons/back.png"))
        self.back_button.setToolTip("Voltar")
        self.back_button.clicked.connect(self.on_back_button_clicked)
        self.back_button.setVisible(False)
        
        self.breadcrumb_label = QLabel("Início")
        breadcrumb_layout.addWidget(self.back_button)
        breadcrumb_layout.addWidget(self.breadcrumb_label)
        breadcrumb_layout.addStretch()
        content_layout.addWidget(self.breadcrumb_widget)

        # Tabela principal
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.DoubleClicked)
        self.table.cellChanged.connect(self.on_cell_changed)
        content_layout.addWidget(self.table)

        # Toolbar inferior
        self.toolbar = QToolBar()
        self.toolbar.setIconSize(QSize(24, 24))
        
        self.btn_open_sub = QAction(QIcon("Interface/Icons/open.png"), "Abrir Subregistros", self)
        self.btn_open_sub.triggered.connect(self.on_open_subrecords)
        
        self.btn_toggle_edit = QAction(QIcon("Interface/Icons/edit.png"), "Editar", self)
        self.btn_toggle_edit.setCheckable(True)
        self.btn_toggle_edit.toggled.connect(self.on_toggle_editing)
        
        self.btn_save = QAction(QIcon("Interface/Icons/save.png"), "Salvar", self)
        self.btn_save.triggered.connect(self.on_save_editing)
        
        self.btn_cancel = QAction(QIcon("Interface/Icons/cancel.png"), "Cancelar", self)
        self.btn_cancel.triggered.connect(self.on_cancel_editing)
        
        self.toolbar.addAction(self.btn_open_sub)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.btn_toggle_edit)
        self.toolbar.addAction(self.btn_save)
        self.toolbar.addAction(self.btn_cancel)
        
        content_layout.addWidget(self.toolbar)
        main_layout.addWidget(content_widget, 1)

    def _create_menu(self):
        menu_bar = self.menuBar()
        
        # Menu Arquivo
        file_menu = menu_bar.addMenu("&Arquivo")
        open_action = QAction(QIcon("Interface/Icons/open.png"), "Abrir", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self.abrir_arquivo)
        
        save_action = QAction(QIcon("Interface/Icons/save.png"), "Salvar", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self.salvar_arquivo)
        
        exit_action = QAction("Sair", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        
        file_menu.addAction(open_action)
        file_menu.addAction(save_action)
        file_menu.addSeparator()
        file_menu.addAction(exit_action)

        # Menu Edição
        edit_menu = menu_bar.addMenu("&Edição")
        edit_menu.addAction(self.btn_toggle_edit)
        edit_menu.addAction(self.btn_save)
        edit_menu.addAction(self.btn_cancel)

        # Menu Ajuda
        help_menu = menu_bar.addMenu("&Ajuda")
        about_action = QAction(QIcon("Interface/Icons/info.png"), "Sobre", self)
        about_action.triggered.connect(self.mostrar_sobre)
        help_menu.addAction(about_action)

    def _init_database(self):
        db_path = os.path.join("Database", "Temp.sqlite3")
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS edits (
                id INTEGER PRIMARY KEY,
                registro TEXT,
                campo TEXT,
                valor_anterior TEXT,
                valor_novo TEXT
            )
        """)
        self.conn.commit()

    def _show_progress_dialog(self):
        self.progress_dialog = QProgressDialog("Processando arquivo...", "Cancelar", 0, 100, self)
        self.progress_dialog.setWindowModality(Qt.WindowModal)
        self.progress_dialog.show()

    @Slot()
    def abrir_arquivo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Abrir arquivo SPED", "", "Arquivos SPED (*.txt)"
        )
        if file_path:
            self._start_file_processing(file_path)

    def _start_file_processing(self, file_path):
        self._show_progress_dialog()
        
        self.file_worker = FileWorker(file_path)
        self.file_worker.moveToThread(self.worker_thread)
        
        self.worker_thread.started.connect(self.file_worker.process_file)
        self.file_worker.finished.connect(self._on_file_processed)
        self.file_worker.progress.connect(self.progress_dialog.setValue)
        self.file_worker.error.connect(self._handle_error)
        self.progress_dialog.canceled.connect(self.file_worker.cancel)
        
        self.worker_thread.start()

    def _on_file_processed(self, registros):
        from Processors.MainProcessor import SPEDProcessor
        
        processor = SPEDProcessor()
        self.hierarchy = processor.process_hierarchy(registros)
        self.populate_sidebar(self.hierarchy)
        
        self.progress_dialog.close()
        self.worker_thread.quit()

    def populate_sidebar(self, hierarchy):
        self.sidebar.clear()
        for bloco in hierarchy:
            if bloco.level_type == "C100":
                item = QTreeWidgetItem(self.sidebar)
                item.setText(0, f"{bloco.level_type} - {bloco.data[2]}")
                item.setData(0, Qt.UserRole, bloco)
                for child in bloco.children:
                    child_item = QTreeWidgetItem(item)
                    child_item.setText(0, f"{child.level_type} - {child.data[1]}")
                    child_item.setData(0, Qt.UserRole, child)
        self.update_breadcrumb(["Início"])

    def update_breadcrumb(self, path_list):
        self.breadcrumb_path = path_list
        self.breadcrumb_label.setText(" ▸ ".join(path_list))
        self.back_button.setVisible(len(path_list) > 1)

    def on_sidebar_item_clicked(self, item):
        data = item.data(0, Qt.UserRole)
        if data:
            self.current_block = data
            self.update_breadcrumb(["Início", data.level_type])
            self.populate_table(data)

    def populate_table(self, bloco):
        self.table.blockSignals(True)
        try:
            headers = self._get_headers_for_block(bloco.level_type)
            self.table.setColumnCount(len(headers))
            self.table.setHorizontalHeaderLabels(headers)
            
            if bloco.level_type == "C100":
                self._populate_parent_table(bloco)
            else:
                self._populate_child_table(bloco.parent, bloco)
        finally:
            self.table.blockSignals(False)

    def _get_headers_for_block(self, block_type):
        headers = {
            "C100": ["Registro", "Ind. Oper.", "Ind. Emit.", "COD_PART"],
            "C170": ["Registro", "NUM_ITEM", "COD_ITEM", "DESCR_COMPL"],
            "C190": ["Registro", "COD_ITEM", "VL_ITEM", "VL_DESC"]
        }
        return headers.get(block_type, [f"Campo {i+1}" for i in range(10)])

    def _populate_parent_table(self, bloco):
        self.table.setRowCount(1)
        for col, value in enumerate(bloco.data):
            item = QTableWidgetItem(value)
            self.table.setItem(0, col, item)

    def _populate_child_table(self, parent, bloco):
        self.table.setRowCount(len(parent.children))
        for row, child in enumerate(parent.children):
            for col, value in enumerate(child.data):
                item = QTableWidgetItem(value)
                self.table.setItem(row, col, item)

    def on_open_subrecords(self):
        if self.current_block and self.current_block.children:
            self.update_breadcrumb(self.breadcrumb_path + ["Subregistros"])
            self.populate_table(self.current_block.children[0])

    def on_back_button_clicked(self):
        if len(self.breadcrumb_path) > 1:
            new_path = self.breadcrumb_path[:-1]
            self.update_breadcrumb(new_path)
            self.populate_table(self.current_block.parent)

    def on_toggle_editing(self, checked):
        self.table.setEditTriggers(QTableWidget.AllEditTriggers if checked else QTableWidget.NoEditTriggers)
        self.btn_toggle_edit.setIcon(QIcon("Interface/Icons/lock.png" if not checked else "Interface/Icons/edit.png"))

    def on_cell_changed(self, row, col):
        if self.current_block:
            new_value = self.table.item(row, col).text()
            old_value = self.current_block.data[col] if row == 0 else self.current_block.parent.children[row].data[col]
            
            self.edits[(row, col)] = (old_value, new_value)
            self._save_edit_to_db(row, col, old_value, new_value)

    def _save_edit_to_db(self, row, col, old_val, new_val):
        registro = self.current_block.data[0] if row == 0 else self.current_block.parent.children[row].data[0]
        self.cursor.execute("""
            INSERT INTO edits (registro, campo, valor_anterior, valor_novo)
            VALUES (?, ?, ?, ?)
        """, (registro, f"Campo_{col+1}", old_val, new_val))
        self.conn.commit()

    def on_save_editing(self):
        if self.edits:
            QMessageBox.information(self, "Sucesso", f"{len(self.edits)} alterações salvas!")
            self.edits.clear()

    def on_cancel_editing(self):
        self.edits.clear()
        self.populate_table(self.current_block)
        QMessageBox.information(self, "Info", "Edições canceladas")

    def _handle_error(self, error_msg):
        self.progress_dialog.close()
        QMessageBox.critical(self, "Erro", f"Erro no processamento:\n{error_msg}")
        self.worker_thread.quit()

    def mostrar_sobre(self):
        QMessageBox.about(self, "Sobre", 
            "SPED Assistant v2.0\n"
            "Sistema para edição de arquivos SPED ICMS\n"
            "Desenvolvido com PySide6\n\n"
            "© 2024 Todos os direitos reservados")

    def closeEvent(self, event):
        self.conn.close()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SPEDInterface()
    window.show()
    sys.exit(app.exec())