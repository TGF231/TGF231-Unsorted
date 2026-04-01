import sys
import pandas as pd
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QFileDialog, QLabel, QMessageBox
)


class JsonToXlsxConverter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Conversor JSON para XLSX")
        self.resize(235, 200)

        # Layout e widgets
        self.layout = QVBoxLayout()

        self.label = QLabel("Escolha um arquivo JSON para converter")
        self.layout.addWidget(self.label)

        self.btn_select_json = QPushButton("Selecionar JSON")
        self.btn_select_json.clicked.connect(self.select_json_file)
        self.layout.addWidget(self.btn_select_json)

        self.btn_convert = QPushButton("Converter para XLSX")
        self.btn_convert.clicked.connect(self.convert_to_xlsx)
        # Desabilitado até selecionar o JSON
        self.btn_convert.setEnabled(False)
        self.layout.addWidget(self.btn_convert)

        self.setLayout(self.layout)
        self.json_path = None

    def select_json_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Selecione o arquivo JSON", "", "JSON Files (*.json);;All Files (*)"
        )
        if file_path:
            self.json_path = file_path
            self.label.setText(f"Arquivo selecionado: {file_path}")
            self.btn_convert.setEnabled(True)  # Ativar botão de conversão

    def convert_to_xlsx(self):
        if not self.json_path:
            QMessageBox.warning(
                self, "Erro", "Nenhum arquivo JSON selecionado!")
            return

        # Abrir dialog para salvar o arquivo XLSX
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Salvar como", "", "Excel Files (*.xlsx);;All Files (*)"
        )
        if save_path:
            try:
                # Ler o JSON e salvar como XLSX
                df = pd.read_json(self.json_path)
                df.to_excel(save_path, index=False)
                QMessageBox.information(
                    self, "Sucesso", f"Arquivo salvo em: {save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Falha ao converter: {e}")


# Inicializar a aplicação
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = JsonToXlsxConverter()
    window.show()
    sys.exit(app.exec())
