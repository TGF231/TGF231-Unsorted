import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Recalculador C170 - SPED Contribuições")
        self.resize(1000, 600)

        self.file_lines = []
        self.c170_indices = []
        self.c170_fields = []
        self.original_values = []  # (vl_pis_orig, vl_cofins_orig)

        # Layout
        main_layout = QVBoxLayout()
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("Carregar arquivo SPED")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_recalc = QPushButton("Recalcular C170")
        self.btn_recalc.clicked.connect(self.recalculate)
        self.btn_recalc.setEnabled(False)
        self.btn_export = QPushButton("Exportar arquivo corrigido")
        self.btn_export.clicked.connect(self.export_file)
        self.btn_export.setEnabled(False)

        btn_layout.addWidget(self.btn_load)
        btn_layout.addWidget(self.btn_recalc)
        btn_layout.addWidget(self.btn_export)
        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Linha", "PIS Original", "PIS Recalculado", "Dif. PIS",
            "COFINS Original", "COFINS Recalculado", "Dif. COFINS"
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

        self.c170_indices = []
        self.c170_fields = []
        self.original_values = []

        for i, line in enumerate(self.file_lines):
            stripped = line.strip()
            if stripped.startswith("|C170|"):
                fields = stripped.split("|")
                # C170: 37 campos + 2 vazios das extremidades = 39 elementos
                if len(fields) != 39:
                    QMessageBox.warning(self, "Aviso",
                                        f"Linha {i+1} ignorada: número incorreto de campos ({len(fields)}).")
                    continue

                self.c170_indices.append(i)
                self.c170_fields.append(fields)

                # PIS original: índice 30 (campo VL_PIS)
                try:
                    vl_pis = float(fields[30].replace(",", ".")) if fields[30] else 0.0
                except ValueError:
                    vl_pis = 0.0
                # COFINS original: índice 36 (campo VL_COFINS)
                try:
                    vl_cofins = float(fields[36].replace(",", ".")) if fields[36] else 0.0
                except ValueError:
                    vl_cofins = 0.0
                self.original_values.append((vl_pis, vl_cofins))

        self.lbl_status.setText(f"Arquivo carregado: {len(self.file_lines)} linhas, "
                                f"{len(self.c170_indices)} registros C170 encontrados.")
        self.btn_recalc.setEnabled(bool(self.c170_indices))
        self.btn_export.setEnabled(False)

        self.table.setRowCount(len(self.c170_indices))
        for row, _ in enumerate(self.c170_fields):
            vl_pis_orig = self.format_brazilian(self.original_values[row][0])
            vl_cofins_orig = self.format_brazilian(self.original_values[row][1])
            self.table.setItem(row, 0, QTableWidgetItem(str(self.c170_indices[row] + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(vl_pis_orig))
            self.table.setItem(row, 2, QTableWidgetItem(""))
            self.table.setItem(row, 3, QTableWidgetItem(""))
            self.table.setItem(row, 4, QTableWidgetItem(vl_cofins_orig))
            self.table.setItem(row, 5, QTableWidgetItem(""))
            self.table.setItem(row, 6, QTableWidgetItem(""))

        self.table.resizeColumnsToContents()

    def recalculate(self):
        if not self.c170_fields:
            return

        for row, fields in enumerate(self.c170_fields):
            try:
                bc_pis = float(fields[26].replace(",", ".")) if fields[26] else 0.0        # VL_BC_PIS
                aliq_pis = float(fields[27].replace(",", ".")) if fields[27] else 0.0      # ALIQ_PIS
                bc_cofins = float(fields[32].replace(",", ".")) if fields[32] else 0.0     # VL_BC_COFINS
                aliq_cofins = float(fields[33].replace(",", ".")) if fields[33] else 0.0   # ALIQ_COFINS
            except ValueError as e:
                QMessageBox.warning(self, "Erro de conversão",
                                    f"Linha {self.c170_indices[row] + 1}: {e}")
                continue

            novo_pis = round(bc_pis * (aliq_pis / 100.0), 2)
            novo_cofins = round(bc_cofins * (aliq_cofins / 100.0), 2)

            fields[30] = self.format_brazilian(novo_pis)   # VL_PIS
            fields[36] = self.format_brazilian(novo_cofins) # VL_COFINS

            # Reconstrução: usar fields[1:-1] para pegar os 37 campos exatos
            self.file_lines[self.c170_indices[row]] = "|" + "|".join(fields[1:-1]) + "|\n"

            diff_pis = novo_pis - self.original_values[row][0]
            diff_cofins = novo_cofins - self.original_values[row][1]

            self.table.setItem(row, 2, QTableWidgetItem(self.format_brazilian(novo_pis)))
            self.table.setItem(row, 3, QTableWidgetItem(self.format_brazilian(diff_pis)))
            self.table.setItem(row, 5, QTableWidgetItem(self.format_brazilian(novo_cofins)))
            self.table.setItem(row, 6, QTableWidgetItem(self.format_brazilian(diff_cofins)))

        self.btn_export.setEnabled(True)
        self.lbl_status.setText("Recálculo concluído. Verifique as diferenças na tabela.")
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
            QMessageBox.critical(self, "Erro", f"Não foi possível salvar o arquivo:\n{e}")

    @staticmethod
    def format_brazilian(value):
        formatted = f"{value:,.2f}"
        formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
        return formatted


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())