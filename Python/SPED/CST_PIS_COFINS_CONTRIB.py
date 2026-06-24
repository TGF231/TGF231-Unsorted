import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt

# ============================================
# Mapeamentos de CST (origem -> destino)
# ============================================
pis_mapping = {
    # Exemplo: substitui CST_PIS 01 por 02, 02 por 03
    "50": "70",
    "71": "70",
    # Adicione os seus pares aqui
}

cofins_mapping = {
    "71": "70",
    "50": "70",
    # Adicione os seus pares aqui
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Substituição CST - C170")
        self.setMinimumSize(700, 500)

        # Widget central
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Linha de entrada
        lbl_entrada = QLabel("Arquivo de entrada:")
        self.edit_entrada = QLineEdit()
        btn_entrada = QPushButton("Selecionar...")
        btn_entrada.clicked.connect(self.selecionar_entrada)

        hbox_entrada = QHBoxLayout()
        hbox_entrada.addWidget(self.edit_entrada)
        hbox_entrada.addWidget(btn_entrada)
        layout.addWidget(lbl_entrada)
        layout.addLayout(hbox_entrada)

        # Linha de saída
        lbl_saida = QLabel("Arquivo de saída:")
        self.edit_saida = QLineEdit()
        btn_saida = QPushButton("Selecionar...")
        btn_saida.clicked.connect(self.selecionar_saida)

        hbox_saida = QHBoxLayout()
        hbox_saida.addWidget(self.edit_saida)
        hbox_saida.addWidget(btn_saida)
        layout.addWidget(lbl_saida)
        layout.addLayout(hbox_saida)

        # Botão processar
        btn_processar = QPushButton("Processar")
        btn_processar.clicked.connect(self.processar)
        layout.addWidget(btn_processar, alignment=Qt.AlignmentFlag.AlignCenter)

        # Área de log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

    def selecionar_entrada(self):
        caminho, _ = QFileDialog.getOpenFileName(
            self, "Selecionar arquivo de entrada", "",
            "Arquivos de texto (*.txt);;Todos os arquivos (*.*)"
        )
        if caminho:
            self.edit_entrada.setText(caminho)
            # Sugere nome de saída automaticamente
            base, ext = os.path.splitext(caminho)
            self.edit_saida.setText(f"{base}_alterado{ext}")

    def selecionar_saida(self):
        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar arquivo como", "",
            "Arquivos de texto (*.txt);;Todos os arquivos (*.*)"
        )
        if caminho:
            self.edit_saida.setText(caminho)

    def log_msg(self, msg):
        self.log.append(msg)
        self.log.ensureCursorVisible()

    def processar(self):
        entrada = self.edit_entrada.text().strip()
        saida = self.edit_saida.text().strip()

        if not entrada:
            QMessageBox.warning(self, "Aviso", "Selecione um arquivo de entrada.")
            return
        if not saida:
            QMessageBox.warning(self, "Aviso", "Defina um arquivo de saída.")
            return
        if not os.path.exists(entrada):
            QMessageBox.warning(self, "Erro", "Arquivo de entrada não encontrado.")
            return

        self.log.clear()
        self.log_msg("Iniciando processamento...")

        try:
            with open(entrada, 'r', encoding='latin-1') as fin, \
                 open(saida, 'w', encoding='latin-1') as fout:

                total_linhas = 0
                total_alteradas = 0
                pis_alterados = 0
                cofins_alterados = 0

                for linha in fin:
                    linha_original = linha.rstrip('\n')
                    # Mantém a linha se não for C170
                    if not linha_original.startswith('|C170|'):
                        fout.write(linha)
                        continue

                    total_linhas += 1
                    # Divide pelos pipes (inclui vazio no início e no fim)
                    campos = linha_original.split('|')
                    # Verifica se tem número suficiente de campos
                    if len(campos) < 32:  # índice 31 é o último necessário
                        fout.write(linha)
                        continue

                    # Índices (0=vazio, 1=REG, ... 25=CST_PIS, 31=CST_COFINS)
                    idx_pis = 25
                    idx_cofins = 31

                    cst_pis_orig = campos[idx_pis]
                    cst_cofins_orig = campos[idx_cofins]

                    cst_pis_dest = pis_mapping.get(cst_pis_orig)
                    cst_cofins_dest = cofins_mapping.get(cst_cofins_orig)

                    alterada = False
                    if cst_pis_dest is not None and cst_pis_dest != cst_pis_orig:
                        campos[idx_pis] = cst_pis_dest
                        pis_alterados += 1
                        alterada = True
                    if cst_cofins_dest is not None and cst_cofins_dest != cst_cofins_orig:
                        campos[idx_cofins] = cst_cofins_dest
                        cofins_alterados += 1
                        alterada = True

                    if alterada:
                        total_alteradas += 1
                        # Reconstrói a linha com o mesmo separador
                        nova_linha = '|'.join(campos)
                        fout.write(nova_linha + '\n')
                    else:
                        fout.write(linha)

                self.log_msg(f"Processamento concluído!")
                self.log_msg(f"Total de linhas C170 lidas: {total_linhas}")
                self.log_msg(f"Linhas alteradas: {total_alteradas}")
                self.log_msg(f"CST_PIS substituídos: {pis_alterados}")
                self.log_msg(f"CST_COFINS substituídos: {cofins_alterados}")
                self.log_msg(f"Arquivo salvo em: {saida}")

        except Exception as e:
            self.log_msg(f"ERRO: {str(e)}")
            QMessageBox.critical(self, "Erro", f"Ocorreu um erro:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())