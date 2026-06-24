import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Recalculador C175 - SPED Contribuições")
        self.resize(1000, 600)

        self.file_lines = []          # todas as linhas do arquivo original
        self.c175_indices = []        # índices das linhas que são C175
        self.c175_fields = []         # listas de campos (split) de cada C175
        self.original_values = []     # tuplas (vl_pis_orig, vl_cofins_orig)

        # Layout principal
        main_layout = QVBoxLayout()
        central_widget = QWidget()
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

        # Botões superiores
        btn_layout = QHBoxLayout()
        self.btn_load = QPushButton("Carregar arquivo SPED")
        self.btn_load.clicked.connect(self.load_file)
        self.btn_recalc = QPushButton("Recalcular C175")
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

        # Tabela de visualização
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Linha", "PIS Original", "PIS Recalculado", "Dif. PIS",
            "COFINS Original", "COFINS Recalculado", "Dif. COFINS"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        main_layout.addWidget(self.table)

        # Status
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
        self.original_values = []

        for i, line in enumerate(self.file_lines):
            line_stripped = line.strip()
            if line_stripped.startswith("|C175|"):
                fields = line_stripped.split("|")
                # Um C175 válido tem 20 elementos no split: um vazio inicial, os 18 campos do layout e um vazio final.
                if len(fields) != 20:
                    QMessageBox.warning(self, "Aviso",
                                        f"Linha {i+1} ignorada: número incorreto de campos ({len(fields)}).")
                    continue

                self.c175_indices.append(i)
                self.c175_fields.append(fields)

                # Extrair valores originais
                try:
                    vl_pis = float(fields[10].replace(",", ".")) if fields[10] else 0.0
                except ValueError:
                    vl_pis = 0.0
                try:
                    vl_cofins = float(fields[16].replace(",", ".")) if fields[16] else 0.0
                except ValueError:
                    vl_cofins = 0.0
                self.original_values.append((vl_pis, vl_cofins))

        self.lbl_status.setText(f"Arquivo carregado: {len(self.file_lines)} linhas, "
                                f"{len(self.c175_indices)} registros C175 encontrados.")
        self.btn_recalc.setEnabled(bool(self.c175_indices))
        self.btn_export.setEnabled(False)

        # Preencher tabela com dados originais
        self.table.setRowCount(len(self.c175_indices))
        for row, fields in enumerate(self.c175_fields):
            vl_pis_orig = self.format_brazilian(self.original_values[row][0])
            vl_cofins_orig = self.format_brazilian(self.original_values[row][1])
            self.table.setItem(row, 0, QTableWidgetItem(str(self.c175_indices[row] + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(vl_pis_orig))
            self.table.setItem(row, 2, QTableWidgetItem(""))
            self.table.setItem(row, 3, QTableWidgetItem(""))
            self.table.setItem(row, 4, QTableWidgetItem(vl_cofins_orig))
            self.table.setItem(row, 5, QTableWidgetItem(""))
            self.table.setItem(row, 6, QTableWidgetItem(""))

        self.table.resizeColumnsToContents()

    def recalculate(self):
        if not self.c175_fields:
            return

        for row, fields in enumerate(self.c175_fields):
            # Extrair bases e alíquotas
            try:
                bc_pis = float(fields[6].replace(",", ".")) if fields[6] else 0.0
                aliq_pis = float(fields[7].replace(",", ".")) if fields[7] else 0.0
                bc_cofins = float(fields[12].replace(",", ".")) if fields[12] else 0.0
                aliq_cofins = float(fields[13].replace(",", ".")) if fields[13] else 0.0
            except ValueError as e:
                QMessageBox.warning(self, "Erro de conversão",
                                    f"Linha {self.c175_indices[row] + 1}: {e}")
                continue

            # Calcular novos valores
            novo_pis = round(bc_pis * (aliq_pis / 100.0), 2)
            novo_cofins = round(bc_cofins * (aliq_cofins / 100.0), 2)

            # Atualizar nos campos
            fields[10] = self.format_brazilian(novo_pis)
            fields[16] = self.format_brazilian(novo_cofins)

            # Reconstruir a linha: usar fields[1:-1] para ignorar o primeiro campo vazio e o último vazio.
            # Isso garante exatamente os 18 campos do layout, delimitados por pipes.
            self.file_lines[self.c175_indices[row]] = "|" + "|".join(fields[1:-1]) + "|\n"

            # Atualizar tabela
            vl_pis_orig = self.original_values[row][0]
            vl_cofins_orig = self.original_values[row][1]
            diff_pis = novo_pis - vl_pis_orig
            diff_cofins = novo_cofins - vl_cofins_orig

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
        """Formata um float para o padrão brasileiro com vírgula decimal e ponto de milhar."""
        formatted = f"{value:,.2f}"
        formatted = formatted.replace(",", "X").replace(".", ",").replace("X", ".")
        return formatted


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())