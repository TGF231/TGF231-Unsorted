import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QFileDialog, QMessageBox,
    QComboBox
)
from PyQt6.QtCore import Qt

class FiltroSpedGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Filtro de Itens SPED - 0200 sem C170/H010 + Duplicados")
        self.resize(500, 200)

        layout = QVBoxLayout()

        # ---- Arquivo origem ----
        hbox_orig = QHBoxLayout()
        self.label_origem = QLabel("Arquivo SPED original:")
        self.edit_origem = QLineEdit()
        self.edit_origem.setReadOnly(True)
        self.btn_origem = QPushButton("Selecionar...")
        self.btn_origem.clicked.connect(self.selecionar_origem)
        hbox_orig.addWidget(self.label_origem)
        hbox_orig.addWidget(self.edit_origem, 1)
        hbox_orig.addWidget(self.btn_origem)
        layout.addLayout(hbox_orig)

        # ---- Arquivo destino (automático) ----
        hbox_dest = QHBoxLayout()
        self.label_destino = QLabel("Arquivo destino (gerado automaticamente):")
        self.edit_destino = QLineEdit()
        self.edit_destino.setReadOnly(True)
        hbox_dest.addWidget(self.label_destino)
        hbox_dest.addWidget(self.edit_destino, 1)
        layout.addLayout(hbox_dest)

        # ---- Encoding ----
        hbox_enc = QHBoxLayout()
        self.label_enc = QLabel("Codificação:")
        self.combo_enc = QComboBox()
        self.combo_enc.addItems(["latin-1", "utf-8", "cp1252"])
        self.combo_enc.setCurrentText("latin-1")
        hbox_enc.addWidget(self.label_enc)
        hbox_enc.addWidget(self.combo_enc)
        hbox_enc.addStretch()
        layout.addLayout(hbox_enc)

        # ---- Botão processar ----
        self.btn_processar = QPushButton("Processar Arquivo")
        self.btn_processar.clicked.connect(self.processar)
        layout.addWidget(self.btn_processar)

        self.setLayout(layout)

    def selecionar_origem(self):
        arquivo, _ = QFileDialog.getOpenFileName(
            self, "Selecionar arquivo SPED", "", "Arquivos texto (*.txt);;Todos (*.*)"
        )
        if arquivo:
            self.edit_origem.setText(arquivo)
            base, ext = os.path.splitext(arquivo)
            destino = base + "_alterado.txt"
            self.edit_destino.setText(destino)

    def processar(self):
        origem = self.edit_origem.text().strip()
        destino = self.edit_destino.text().strip()
        encoding = self.combo_enc.currentText()

        if not origem:
            QMessageBox.warning(self, "Aviso", "Selecione o arquivo de origem.")
            return
        if not destino:
            QMessageBox.warning(self, "Aviso", "Destino não definido. Selecione primeiro o arquivo de origem.")
            return
        if not os.path.exists(origem):
            QMessageBox.critical(self, "Erro", "Arquivo de origem não encontrado.")
            return

        try:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
            QApplication.processEvents()

            self.filtrar_sped(origem, destino, encoding)

            QApplication.restoreOverrideCursor()
            QMessageBox.information(self, "Concluído", f"Arquivo filtrado salvo em:\n{destino}")
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, "Erro", f"Falha ao processar:\n{str(e)}")

    def filtrar_sped(self, arquivo_entrada, arquivo_saida, encoding):
        """
        Remove registros 0200 (e 0206 subsequentes) que:
        - Não possuem COD_ITEM em C170 ou H010.
        - São duplicados (mantém apenas a primeira ocorrência de cada código).
        """
        # 1ª passada: coletar COD_ITEM de C170 e H010
        codigos_referenciados = set()

        with open(arquivo_entrada, 'r', encoding=encoding) as f:
            linhas = f.readlines()

        for linha in linhas:
            conteudo = linha.strip()
            if not conteudo:
                continue
            partes = conteudo.split('|')
            if len(partes) < 3:
                continue
            reg = partes[1].strip()
            if reg == 'C170' and len(partes) > 3:
                codigos_referenciados.add(partes[3].strip())
            elif reg == 'H010' and len(partes) > 2:
                codigos_referenciados.add(partes[2].strip())

        # 2ª passada: filtrar e escrever
        with open(arquivo_saida, 'w', encoding=encoding) as saida:
            pular_0206 = False
            codigos_ja_escritos = set()   # controla duplicatas

            for linha in linhas:
                conteudo = linha.strip()
                if not conteudo:
                    saida.write(linha)
                    continue

                partes = conteudo.split('|')
                if len(partes) < 3:
                    saida.write(linha)
                    continue

                reg = partes[1].strip()

                # Se estamos pulando 0206 vinculados a um 0200 removido
                if pular_0206 and reg == '0206':
                    continue

                if reg == '0200':
                    pular_0206 = False   # reinicia flag

                    if len(partes) > 2:
                        cod_item = partes[2].strip()
                        # Verifica se deve ser mantido
                        if cod_item not in codigos_referenciados:
                            # Não referenciado em C170/H010 → remover
                            pular_0206 = True
                            continue
                        if cod_item in codigos_ja_escritos:
                            # Duplicado → remover
                            pular_0206 = True
                            continue

                        # Válido e primeira ocorrência → manter
                        codigos_ja_escritos.add(cod_item)
                        saida.write(linha)
                    else:
                        # 0200 sem COD_ITEM? improvável, mas mantém
                        saida.write(linha)
                else:
                    # Qualquer outro registro que não seja 0206 desliga a supressão
                    if reg != '0206':
                        pular_0206 = False
                    saida.write(linha)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    janela = FiltroSpedGUI()
    janela.show()
    sys.exit(app.exec())