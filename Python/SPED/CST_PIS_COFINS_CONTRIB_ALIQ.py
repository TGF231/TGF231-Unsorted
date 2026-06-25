import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QMessageBox
)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Corretor CST C175 - SPED Contribuições")
        self.resize(1000, 600)

        self.file_lines = []
        self.c175_indices = []
        self.c175_fields = []
        self.original_cst_pis = []
        self.original_cst_cofins = []

        main_layout = QVBoxLayout()
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("Carregar arquivo SPED")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_process = QPushButton("Processar C175")
        self.btn_process.clicked.connect(self.process)
        self.btn_process.setEnabled(False)
        self.btn_export = QPushButton("Exportar arquivo corrigido")
        self.btn_export.clicked.connect(self.export_file)
        self.btn_export.setEnabled(False)

        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_process)
        btn_layout.addWidget(self.btn_export)
        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Linha", "CST PIS Original", "CST COFINS Original",
            "CST COFINS Novo", "Zerado (04/06)"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        main_layout.addWidget(self.table)

        self.lbl_status = QLabel("Pronto para carregar um arquivo.")
        main_layout.addWidget(self.lbl_status)

    def load_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Abrir arquivo SPED", "", "Arquivos texto (*.txt *.sped);;Todos (*.*)"
        )
        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="latin-1") as f:
                self.file_lines = f.readlines()
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível ler o arquivo:\n{e}")
            return

        self.c175_indices = []
        self.c175_fields = []
        self.original_cst_pis = []
        self.original_cst_cofins = []

        for i, line in enumerate(self.file_lines):
            stripped = line.strip()
            if stripped.startswith("|C175|"):
                fields = stripped.split("|")
                if len(fields) != 20:  # 18 campos + 2 vazios das pontas
                    QMessageBox.warning(self, "Aviso",
                                        f"Linha {i+1} ignorada: número incorreto de campos ({len(fields)}).")
                    continue

                self.c175_indices.append(i)
                self.c175_fields.append(fields)
                self.original_cst_pis.append(fields[5])   # CST_PIS
                self.original_cst_cofins.append(fields[11])  # CST_COFINS

        self.lbl_status.setText(f"Arquivo carregado: {len(self.file_lines)} linhas, "
                                f"{len(self.c175_indices)} registros C175.")
        self.btn_process.setEnabled(bool(self.c175_indices))
        self.btn_export.setEnabled(False)

        # Preencher tabela com dados originais
        self.table.setRowCount(len(self.c175_indices))
        for row in range(len(self.c175_indices)):
            self.table.setItem(row, 0, QTableWidgetItem(str(self.c175_indices[row] + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(self.original_cst_pis[row]))
            self.table.setItem(row, 2, QTableWidgetItem(self.original_cst_cofins[row]))
            self.table.setItem(row, 3, QTableWidgetItem(""))  # Novo CST COFINS
            self.table.setItem(row, 4, QTableWidgetItem(""))  # Zerado?
        self.table.resizeColumnsToContents()

    def process(self):
        if not self.c175_fields:
            return

        for row, fields in enumerate(self.c175_fields):
            cst_pis = fields[5]  # CST_PIS original
            cst_cofins_original = fields[11]

            # 1. Copiar CST_PIS para CST_COFINS
            fields[11] = cst_pis

            # 2. Se CST_PIS for 04 ou 06, zerar alíquotas e valores
            zerado = False
            if cst_pis in ("04", "06"):
                fields[7] = "0,00"   # ALIQ_PIS
                fields[9] = "0,00"   # ALIQ_PIS_QUANT
                fields[10] = "0,00"  # VL_PIS
                fields[13] = "0,00"  # ALIQ_COFINS
                fields[15] = "0,00"  # ALIQ_COFINS_QUANT
                fields[16] = "0,00"  # VL_COFINS
                zerado = True

            # Reconstruir a linha
            self.file_lines[self.c175_indices[row]] = "|" + "|".join(fields[1:-1]) + "|\n"

            # Atualizar tabela
            self.table.item(row, 3).setText(fields[11])  # CST COFINS novo
            self.table.item(row, 4).setText("Sim" if zerado else "Não")

        self.btn_export.setEnabled(True)
        self.lbl_status.setText("Processamento concluído. Verifique as alterações.")
        self.table.resizeColumnsToContents()

    def export_file(self):
        if not self.file_lines:
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Salvar arquivo corrigido", "", "Arquivos texto (*.txt *.sped);;Todos (*.*)"
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="latin-1") as f:
                f.writelines(self.file_lines)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Não foi possível salvar:\n{e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())