import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog, QMessageBox,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Substituição de CST - IPI (Registro C170)")
        self.setMinimumSize(800, 600)

        # Estruturas para armazenar mapeamentos por tipo de movimento
        self.ipi_mappings = {
            "Entrada": {"00": "49", "01": "49", "02": "49", "03": "49", "04": "49", "49": "49", "99": "99"},
            "Saída":   {"00": "49", "01": "49", "02": "49", "03": "49", "04": "49", "49": "49", "99": "99"}
        }

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # ---- Arquivos ----
        lbl_entrada = QLabel("Arquivo de entrada:")
        self.edit_entrada = QLineEdit()
        btn_entrada = QPushButton("Selecionar...")
        btn_entrada.clicked.connect(self.selecionar_entrada)
        hbox_entrada = QHBoxLayout()
        hbox_entrada.addWidget(self.edit_entrada)
        hbox_entrada.addWidget(btn_entrada)
        layout.addWidget(lbl_entrada)
        layout.addLayout(hbox_entrada)

        lbl_saida = QLabel("Arquivo de saída:")
        self.edit_saida = QLineEdit()
        btn_saida = QPushButton("Selecionar...")
        btn_saida.clicked.connect(self.selecionar_saida)
        hbox_saida = QHBoxLayout()
        hbox_saida.addWidget(self.edit_saida)
        hbox_saida.addWidget(btn_saida)
        layout.addWidget(lbl_saida)
        layout.addLayout(hbox_saida)

        # ---- Seletor de tipo de movimento ----
        tipo_layout = QHBoxLayout()
        tipo_layout.addWidget(QLabel("Tipo de Movimento:"))
        self.cmb_tipo = QComboBox()
        self.cmb_tipo.addItems(["Entrada", "Saída"])
        self.cmb_tipo.currentTextChanged.connect(self.atualizar_tabela)
        tipo_layout.addWidget(self.cmb_tipo)
        tipo_layout.addStretch()
        layout.addLayout(tipo_layout)

        # ---- Tabela de mapeamento IPI (única) ----
        lbl_ipi = QLabel("Mapeamento CST IPI (origem -> destino):")
        layout.addWidget(lbl_ipi)
        self.table_ipi = QTableWidget(0, 2)
        self.table_ipi.setHorizontalHeaderLabels(["CST Origem", "CST Destino"])
        self.table_ipi.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table_ipi)

        btn_ipi_layout = QHBoxLayout()
        btn_add_ipi = QPushButton("+")
        btn_add_ipi.clicked.connect(lambda: self.adicionar_linha(self.table_ipi))
        btn_rem_ipi = QPushButton("-")
        btn_rem_ipi.clicked.connect(lambda: self.remover_linha(self.table_ipi))
        btn_ipi_layout.addWidget(btn_add_ipi)
        btn_ipi_layout.addWidget(btn_rem_ipi)
        btn_ipi_layout.addStretch()
        layout.addLayout(btn_ipi_layout)

        # ---- Botão processar ----
        btn_processar = QPushButton("Processar")
        btn_processar.clicked.connect(self.processar)
        layout.addWidget(btn_processar, alignment=Qt.AlignmentFlag.AlignCenter)

        # ---- Log ----
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        # Inicializa a tabela com o tipo padrão (Entrada)
        self.atualizar_tabela("Entrada")

    def selecionar_entrada(self):
        caminho, _ = QFileDialog.getOpenFileName(
            self, "Selecionar arquivo de entrada", "",
            "Arquivos de texto (*.txt);;Todos os arquivos (*.*)"
        )
        if caminho:
            self.edit_entrada.setText(caminho)
            base, ext = os.path.splitext(caminho)
            self.edit_saida.setText(f"{base}_alterado{ext}")

    def selecionar_saida(self):
        caminho, _ = QFileDialog.getSaveFileName(
            self, "Salvar arquivo como", "",
            "Arquivos de texto (*.txt);;Todos os arquivos (*.*)"
        )
        if caminho:
            self.edit_saida.setText(caminho)

    def atualizar_tabela(self, tipo):
        """Preenche a tabela com os mapeamentos do tipo selecionado."""
        self.salvar_mapeamentos_da_tabela()  # salva edições anteriores

        self.table_ipi.setRowCount(0)
        for origem, destino in self.ipi_mappings[tipo].items():
            row = self.table_ipi.rowCount()
            self.table_ipi.insertRow(row)
            self.table_ipi.setItem(row, 0, QTableWidgetItem(origem))
            self.table_ipi.setItem(row, 1, QTableWidgetItem(destino))

    def salvar_mapeamentos_da_tabela(self):
        """Lê a tabela atual e atualiza o dicionário do tipo corrente."""
        tipo = self.cmb_tipo.currentText()
        novo_ipi = {}
        for row in range(self.table_ipi.rowCount()):
            origem = self.table_ipi.item(row, 0)
            destino = self.table_ipi.item(row, 1)
            if origem and origem.text().strip() and destino and destino.text().strip():
                novo_ipi[origem.text().strip()] = destino.text().strip()
        if novo_ipi:  # evita apagar se a tabela estiver vazia
            self.ipi_mappings[tipo] = novo_ipi

    def adicionar_linha(self, tabela):
        """Adiciona uma linha vazia ao final da tabela."""
        row = tabela.rowCount()
        tabela.insertRow(row)
        tabela.setItem(row, 0, QTableWidgetItem(""))
        tabela.setItem(row, 1, QTableWidgetItem(""))

    def remover_linha(self, tabela):
        """Remove linhas selecionadas da tabela."""
        selected = tabela.selectionModel().selectedRows()
        for index in sorted(selected, reverse=True):
            tabela.removeRow(index.row())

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

        # Salva edições atuais antes de processar
        self.salvar_mapeamentos_da_tabela()
        tipo = self.cmb_tipo.currentText()
        ipi_map = self.ipi_mappings[tipo]

        self.log.clear()
        self.log.append(f"Iniciando processamento (tipo: {tipo})...")

        try:
            with open(entrada, 'r', encoding='latin-1') as fin, \
                 open(saida, 'w', encoding='latin-1') as fout:

                total_linhas = 0
                total_alteradas = 0
                ipi_alt = 0

                for linha in fin:
                    original = linha.rstrip('\n')
                    if not original.startswith('|C170|'):
                        fout.write(linha)
                        continue

                    total_linhas += 1
                    campos = original.split('|')
                    if len(campos) < 21:  # precisa ter pelo menos até o índice 20 (CST_IPI)
                        fout.write(linha)
                        continue

                    idx_ipi = 20   # CST_IPI
                    cst_ipi_orig = campos[idx_ipi]

                    novo_ipi = ipi_map.get(cst_ipi_orig, cst_ipi_orig)  # se não mapeado, mantém

                    alterou = False
                    if novo_ipi != cst_ipi_orig:
                        campos[idx_ipi] = novo_ipi
                        ipi_alt += 1
                        alterou = True

                    if alterou:
                        total_alteradas += 1
                        nova_linha = '|'.join(campos)
                        fout.write(nova_linha + '\n')
                    else:
                        fout.write(linha)

                self.log.append("Processamento concluído!")
                self.log.append(f"Total de linhas C170 lidas: {total_linhas}")
                self.log.append(f"Linhas alteradas: {total_alteradas}")
                self.log.append(f"CST_IPI substituídos: {ipi_alt}")
                self.log.append(f"Arquivo salvo em: {saida}")

        except Exception as e:
            self.log.append(f"ERRO: {str(e)}")
            QMessageBox.critical(self, "Erro", f"Ocorreu um erro:\n{e}")

    def closeEvent(self, event):
        """Salva os mapeamentos ao fechar a janela."""
        self.salvar_mapeamentos_da_tabela()
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())