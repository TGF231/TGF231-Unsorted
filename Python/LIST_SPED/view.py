import os
from PyQt6 import uic
from PyQt6.QtWidgets import QMainWindow, QFileDialog, QMessageBox


class SpedView(QMainWindow):
    def __init__(self):
        super().__init__()
        base_dir = os.path.dirname(os.path.abspath(__file__))
        uic.loadUi(os.path.join(base_dir, "SPED_report.ui"), self)

    def get_arquivo_sped(self):
        return self.editArquivo.text()

    def set_arquivo_sped(self, text):
        self.editArquivo.setText(text)

    def get_filtro(self):
        if self.radioEntrada.isChecked():
            return "entrada"
        elif self.radioSaida.isChecked():
            return "saida"
        return "todas"

    def set_status(self, mensagem):
        self.statusbar.showMessage(mensagem)

    def log(self, mensagem):
        self.textResultado.append(mensagem)

    def limpar_resultado(self):
        self.textResultado.clear()

    def enable_botoes(self, habilitar=True):
        self.btnContar.setEnabled(habilitar)
        self.btnExportarC170.setEnabled(habilitar)
        self.btnExportarC190.setEnabled(habilitar)

    def selecionar_arquivo(self):
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Selecione o arquivo SPED Fiscal",
            "",
            "Arquivos de texto (*.txt);;Todos os arquivos (*.*)",
        )
        if filename:
            self.editArquivo.setText(filename)

    def salvar_arquivo(self, titulo="Salvar arquivo"):
        filename, _ = QFileDialog.getSaveFileName(
            self, titulo, "", "Planilha Excel (*.xlsx);;Todos os arquivos (*.*)"
        )
        return filename

    def exibir_mensagem(self, tipo, titulo, mensagem):
        if tipo == "info":
            QMessageBox.information(self, titulo, mensagem)
        elif tipo == "warning":
            QMessageBox.warning(self, titulo, mensagem)
        elif tipo == "error":
            QMessageBox.critical(self, titulo, mensagem)
