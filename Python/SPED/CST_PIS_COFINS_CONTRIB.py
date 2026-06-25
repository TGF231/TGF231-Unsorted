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
        self.setWindowTitle("Substituição de CST - C170 (com mapeamentos editáveis)")
        self.setMinimumSize(900, 700)

        # Estruturas para armazenar mapeamentos por tipo de movimento
        self.pis_mappings = {
            "Entrada": {"01": "70", "02": "70", "04": "73", "06": "73"},
            "Saída":   {"01": "70", "02": "70", "04": "73", "06": "73"}
        }
        self.cofins_mappings = {
            "Entrada": {"01": "70", "02": "70", "04": "73", "06": "73"},
            "Saída":   {"01": "70", "02": "70", "04": "73", "06": "73"}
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
        self.cmb_tipo.currentTextChanged.connect(self.atualizar_tabelas)
        tipo_layout.addWidget(self.cmb_tipo)
        tipo_layout.addStretch()
        layout.addLayout(tipo_layout)

        # ---- Tabela de mapeamento PIS ----
        lbl_pis = QLabel("Mapeamento CST PIS (origem -> destino):")
        layout.addWidget(lbl_pis)
        self.table_pis = QTableWidget(0, 2)
        self.table_pis.setHorizontalHeaderLabels(["CST Origem", "CST Destino"])
        self.table_pis.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table_pis)

        btn_pis_layout = QHBoxLayout()
        btn_add_pis = QPushButton("+")
        btn_add_pis.clicked.connect(lambda: self.adicionar_linha(self.table_pis))
        btn_rem_pis = QPushButton("-")
        btn_rem_pis.clicked.connect(lambda: self.remover_linha(self.table_pis))
        btn_pis_layout.addWidget(btn_add_pis)
        btn_pis_layout.addWidget(btn_rem_pis)
        btn_pis_layout.addStretch()
        layout.addLayout(btn_pis_layout)

        # ---- Tabela de mapeamento COFINS ----
        lbl_cofins = QLabel("Mapeamento CST COFINS (origem -> destino):")
        layout.addWidget(lbl_cofins)
        self.table_cofins = QTableWidget(0, 2)
        self.table_cofins.setHorizontalHeaderLabels(["CST Origem", "CST Destino"])
        self.table_cofins.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table_cofins)

        btn_cofins_layout = QHBoxLayout()
        btn_add_cofins = QPushButton("+")
        btn_add_cofins.clicked.connect(lambda: self.adicionar_linha(self.table_cofins))
        btn_rem_cofins = QPushButton("-")
        btn_rem_cofins.clicked.connect(lambda: self.remover_linha(self.table_cofins))
        btn_cofins_layout.addWidget(btn_add_cofins)
        btn_cofins_layout.addWidget(btn_rem_cofins)
        btn_cofins_layout.addStretch()
        layout.addLayout(btn_cofins_layout)

        # ---- Botão processar ----
        btn_processar = QPushButton("Processar")
        btn_processar.clicked.connect(self.processar)
        layout.addWidget(btn_processar, alignment=Qt.AlignmentFlag.AlignCenter)

        # ---- Log ----
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        # Inicializa as tabelas com o tipo padrão (Entrada)
        self.atualizar_tabelas("Entrada")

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

    def atualizar_tabelas(self, tipo):
        """Preenche as tabelas com os mapeamentos do tipo selecionado."""
        # Salva os mapeamentos atuais nas estruturas antes de trocar
        self.salvar_mapeamentos_das_tabelas()

        # Preenche tabela PIS
        self.table_pis.setRowCount(0)
        for origem, destino in self.pis_mappings[tipo].items():
            row = self.table_pis.rowCount()
            self.table_pis.insertRow(row)
            self.table_pis.setItem(row, 0, QTableWidgetItem(origem))
            self.table_pis.setItem(row, 1, QTableWidgetItem(destino))

        # Preenche tabela COFINS
        self.table_cofins.setRowCount(0)
        for origem, destino in self.cofins_mappings[tipo].items():
            row = self.table_cofins.rowCount()
            self.table_cofins.insertRow(row)
            self.table_cofins.setItem(row, 0, QTableWidgetItem(origem))
            self.table_cofins.setItem(row, 1, QTableWidgetItem(destino))

    def salvar_mapeamentos_das_tabelas(self):
        """Lê as tabelas atuais e atualiza os dicionários do tipo corrente."""
        tipo = self.cmb_tipo.currentText()
        novo_pis = {}
        for row in range(self.table_pis.rowCount()):
            origem = self.table_pis.item(row, 0)
            destino = self.table_pis.item(row, 1)
            if origem and origem.text().strip() and destino and destino.text().strip():
                novo_pis[origem.text().strip()] = destino.text().strip()
        self.pis_mappings[tipo] = novo_pis

        novo_cofins = {}
        for row in range(self.table_cofins.rowCount()):
            origem = self.table_cofins.item(row, 0)
            destino = self.table_cofins.item(row, 1)
            if origem and origem.text().strip() and destino and destino.text().strip():
                novo_cofins[origem.text().strip()] = destino.text().strip()
        self.cofins_mappings[tipo] = novo_cofins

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
        self.salvar_mapeamentos_das_tabelas()
        tipo = self.cmb_tipo.currentText()
        pis_map = self.pis_mappings[tipo]
        cofins_map = self.cofins_mappings[tipo]

        self.log.clear()
        self.log.append(f"Iniciando processamento (tipo: {tipo})...")

        try:
            with open(entrada, 'r', encoding='latin-1') as fin, \
                 open(saida, 'w', encoding='latin-1') as fout:

                total_linhas = 0
                total_alteradas = 0
                pis_alt = 0
                cofins_alt = 0

                for linha in fin:
                    original = linha.rstrip('\n')
                    if not original.startswith('|C170|'):
                        fout.write(linha)
                        continue

                    total_linhas += 1
                    campos = original.split('|')
                    if len(campos) < 32:
                        fout.write(linha)
                        continue

                    idx_pis = 25   # CST_PIS
                    idx_cofins = 31  # CST_COFINS

                    cst_pis_orig = campos[idx_pis]
                    cst_cofins_orig = campos[idx_cofins]

                    novo_pis = pis_map.get(cst_pis_orig, cst_pis_orig)
                    novo_cofins = cofins_map.get(cst_cofins_orig, cst_cofins_orig)

                    alterou = False
                    if novo_pis != cst_pis_orig:
                        campos[idx_pis] = novo_pis
                        pis_alt += 1
                        alterou = True
                    if novo_cofins != cst_cofins_orig:
                        campos[idx_cofins] = novo_cofins
                        cofins_alt += 1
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
                self.log.append(f"CST_PIS substituídos: {pis_alt}")
                self.log.append(f"CST_COFINS substituídos: {cofins_alt}")
                self.log.append(f"Arquivo salvo em: {saida}")

        except Exception as e:
            self.log.append(f"ERRO: {str(e)}")
            QMessageBox.critical(self, "Erro", f"Ocorreu um erro:\n{e}")

    def closeEvent(self, event):
        """Salva os mapeamentos ao fechar a janela."""
        self.salvar_mapeamentos_das_tabelas()
        super().closeEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())