import sys
from collections import defaultdict
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog, QMessageBox,
    QComboBox, QGroupBox, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal


class ProcessWorker(QThread):
    finished = pyqtSignal(int, int, int, str)
    error = pyqtSignal(str)

    def __init__(self, src, dst, tipo_mov, novo_cfop,
                 filtro_cst, filtro_numdoc, filtro_coditem):
        super().__init__()
        self.src = src
        self.dst = dst
        self.tipo_mov = tipo_mov  # None, '0' ou '1'
        self.novo_cfop = novo_cfop
        self.filtro_cst = filtro_cst.strip() if filtro_cst else None
        self.filtro_numdoc = filtro_numdoc.strip() if filtro_numdoc else None
        self.filtro_coditem = filtro_coditem.strip() if filtro_coditem else None

    @staticmethod
    def fmt(val):
        """Formata float para string com vírgula e duas casas."""
        return f"{val:.2f}".replace('.', ',')

    def parse_val(self, s):
        """Converte string com vírgula para float."""
        if not s:
            return 0.0
        return float(s.replace(',', '.'))

    def run(self):
        try:
            with open(self.src, 'r', encoding='latin-1') as fin, \
                 open(self.dst, 'w', encoding='latin-1') as fout:

                linhas = fin.readlines()
                blocos = []          # lista de blocos (c100, c170_list, c190_list, line_numbers)
                bloco_atual = None
                outras_linhas = []   # linhas antes do primeiro C100 ou entre blocos

                # 1. Parse em blocos
                for num, linha in enumerate(linhas):
                    stripped = linha.strip()
                    if stripped.startswith("|C100|"):
                        if bloco_atual is not None:
                            blocos.append(bloco_atual)
                        c100 = stripped.split("|")
                        bloco_atual = {
                            'c100': c100,
                            'c170': [],
                            'c190': [],
                            'start_line': num
                        }
                    elif stripped.startswith("|C170|") and bloco_atual is not None:
                        c170 = stripped.split("|")
                        bloco_atual['c170'].append(c170)
                    elif stripped.startswith("|C190|") and bloco_atual is not None:
                        c190 = stripped.split("|")
                        bloco_atual['c190'].append(c190)
                    else:
                        if bloco_atual is None:
                            outras_linhas.append((num, linha))
                        else:
                            # Guarda outras linhas (ex: C105, etc.) dentro do bloco? 
                            # Vamos manter no fluxo de saída apenas os registros que não são C100/C170/C190.
                            # Neste script, ignoramos registros intermediários (C120, etc.) para simplificar,
                            # pois o foco é apenas C170/C190. Mas podemos mantê-los na saída sem alteração.
                            outras_linhas.append((num, linha))
                if bloco_atual is not None:
                    blocos.append(bloco_atual)

                # 2. Processar blocos
                total_docs = len(blocos)
                docs_modificados = 0
                itens_alterados = 0
                erros = 0

                # Mapear número da linha para a saída: precisamos manter outras linhas
                # Vamos percorrer todas as linhas originais e substituir quando processarmos blocos.
                # Abordagem mais segura: criar uma lista de linhas de saída igual ao original,
                # depois substituir as linhas dos C170/C190 nos intervalos dos blocos.
                saida = list(linhas)  # cópia

                for bloco in blocos:
                    c100 = bloco['c100']
                    ind_oper = c100[2] if len(c100) > 2 else ""
                    num_doc = c100[8] if len(c100) > 8 else ""   # campo NUM_DOC (índice 8)

                    # Verifica tipo de movimento
                    if self.tipo_mov is not None and ind_oper != self.tipo_mov:
                        continue  # não altera nada, mantém C170/C190 originais

                    # Verifica filtro de número de documento (se aplicável)
                    doc_ok = True
                    if self.filtro_numdoc is not None:
                        if num_doc != self.filtro_numdoc:
                            doc_ok = False

                    # Se doc não atende ao filtro de numdoc, não altera itens
                    if not doc_ok:
                        continue

                    # Processa cada C170 do bloco
                    alterou_algum = False
                    for c170 in bloco['c170']:
                        # Filtros adicionais (CST e código item)
                        cst_item = c170[10] if len(c170) > 10 else ""
                        cod_item = c170[3] if len(c170) > 3 else ""

                        atende = True
                        if self.filtro_cst is not None and cst_item != self.filtro_cst:
                            atende = False
                        if self.filtro_coditem is not None and cod_item != self.filtro_coditem:
                            atende = False

                        if atende:
                            # Altera CFOP
                            c170[11] = self.novo_cfop   # campo CFOP
                            alterou_algum = True
                            itens_alterados += 1

                    # Se houve alteração, recalcula C190 do bloco
                    if alterou_algum:
                        docs_modificados += 1
                        # Agrupar todos os C170 do bloco (já com CFOPs novos)
                        grupos = defaultdict(lambda: [0.0]*6)  # vl_opr, bc_icms, vl_icms, bc_st, vl_st, vl_ipi
                        for c170 in bloco['c170']:
                            try:
                                cst = c170[10] if len(c170) > 10 else ""
                                cfop = c170[11] if len(c170) > 11 else ""
                                aliq = c170[14] if len(c170) > 14 else "0,00"
                                chave = (cst, cfop, aliq)

                                vl_opr = self.parse_val(c170[7] if len(c170) > 7 else "0")
                                bc_icms = self.parse_val(c170[13] if len(c170) > 13 else "0")
                                vl_icms = self.parse_val(c170[15] if len(c170) > 15 else "0")
                                bc_st = self.parse_val(c170[16] if len(c170) > 16 else "0")
                                vl_st = self.parse_val(c170[18] if len(c170) > 18 else "0")
                                vl_ipi = self.parse_val(c170[24] if len(c170) > 24 else "0")

                                grupos[chave][0] += vl_opr
                                grupos[chave][1] += bc_icms
                                grupos[chave][2] += vl_icms
                                grupos[chave][3] += bc_st
                                grupos[chave][4] += vl_st
                                grupos[chave][5] += vl_ipi
                            except (IndexError, ValueError):
                                erros += 1

                        # Gerar novas linhas C190
                        novas_c190 = []
                        for (cst, cfop, aliq), vals in grupos.items():
                            # Campos: CST_ICMS, CFOP, ALIQ_ICMS, VL_OPR, VL_BC_ICMS, VL_ICMS,
                            #          VL_BC_ICMS_ST, VL_ICMS_ST, VL_RED_BC, VL_IPI, COD_OBS
                            linha_c190 = (
                                f"|C190|{cst}|{cfop}|{aliq}|"
                                f"{self.fmt(vals[0])}|{self.fmt(vals[1])}|{self.fmt(vals[2])}|"
                                f"{self.fmt(vals[3])}|{self.fmt(vals[4])}|0,00|{self.fmt(vals[5])}||\n"
                            )
                            novas_c190.append(linha_c190)

                        # Substituir as linhas do bloco na saída
                        # Primeiro, escrevemos o C100 (já está na lista 'saida')
                        # Substituir os C170: vamos pegar as linhas originais dos C170 e substituir
                        # pelos novos C170 (alterados) linha a linha.
                        # Como a quantidade de linhas C170 não muda, podemos apenas substituir
                        # o conteúdo de cada linha C170 pela versão alterada.
                        # Para isso, precisamos saber os índices das linhas originais.
                        # Vamos percorrer as linhas de saída usando um contador de C170.
                        idx_linha = bloco['start_line'] + 1  # a linha seguinte ao C100 (pode ter outras coisas)
                        # Precisamos localizar as linhas C170 e C190 originais.
                        # Como armazenamos outras_linhas, fica complexo. Vamos adotar abordagem mais
                        # simples: reescrever as linhas do bloco a partir do C100.
                        # Vamos substituir todo o bloco na lista 'saida' pelas novas linhas.
                        # Para isso, marcamos o início do bloco e o final (último C190 + 1).
                        # Encontra o índice da linha do C100 (bloco['start_line']).
                        # Depois, o final do bloco será a linha após o último C190.
                        fim_bloco = bloco['start_line'] + 1
                        while fim_bloco < len(linhas) and not linhas[fim_bloco].strip().startswith("|C100|"):
                            fim_bloco += 1

                        # Construir novas linhas do bloco
                        novas_linhas = []
                        # C100 mantido
                        novas_linhas.append("|" + "|".join(c100[1:-1]) + "|\n")
                        # C170 alterados
                        for c170 in bloco['c170']:
                            novas_linhas.append("|" + "|".join(c170[1:-1]) + "|\n")
                        # Novos C190
                        novas_linhas.extend(novas_c190)

                        # Substituir no array 'saida' do índice start_line até fim_bloco-1
                        saida[bloco['start_line']:fim_bloco] = novas_linhas

                # Escrever saída final
                for lin in saida:
                    fout.write(lin)

            self.finished.emit(total_docs, docs_modificados, itens_alterados,
                               f"Concluído. Erros: {erros}")
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Substituição CFOP C170/C190 - SPED ICMS")
        self.setMinimumSize(700, 550)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Arquivos
        gb_arq = QGroupBox("Arquivos")
        v_arq = QVBoxLayout(gb_arq)
        h1 = QHBoxLayout()
        h1.addWidget(QLabel("Origem:"))
        self.edit_origem = QLineEdit()
        h1.addWidget(self.edit_origem)
        btn_origem = QPushButton("...")
        btn_origem.clicked.connect(self.sel_origem)
        h1.addWidget(btn_origem)
        v_arq.addLayout(h1)

        h2 = QHBoxLayout()
        h2.addWidget(QLabel("Destino:"))
        self.edit_destino = QLineEdit()
        h2.addWidget(self.edit_destino)
        btn_destino = QPushButton("...")
        btn_destino.clicked.connect(self.sel_destino)
        h2.addWidget(btn_destino)
        v_arq.addLayout(h2)
        layout.addWidget(gb_arq)

        # Tipo de movimento
        gb_mov = QGroupBox("Tipo de Movimento")
        h_mov = QHBoxLayout(gb_mov)
        h_mov.addWidget(QLabel("Filtrar por:"))
        self.cmb_mov = QComboBox()
        self.cmb_mov.addItems(["Todos", "Entrada (0)", "Saída (1)"])
        h_mov.addWidget(self.cmb_mov)
        h_mov.addStretch()
        layout.addWidget(gb_mov)

        # Filtros
        gb_filtros = QGroupBox("Filtros (opcionais, combine)")
        grid = QVBoxLayout(gb_filtros)
        row1 = QHBoxLayout()
        row1.addWidget(QLabel("CST_ICMS:"))
        self.edit_cst = QLineEdit()
        self.edit_cst.setMaximumWidth(80)
        row1.addWidget(self.edit_cst)
        row1.addWidget(QLabel("Nº Documento:"))
        self.edit_numdoc = QLineEdit()
        self.edit_numdoc.setMaximumWidth(100)
        row1.addWidget(self.edit_numdoc)
        row1.addWidget(QLabel("Cód. Item:"))
        self.edit_coditem = QLineEdit()
        self.edit_coditem.setMaximumWidth(100)
        row1.addWidget(self.edit_coditem)
        row1.addStretch()
        grid.addLayout(row1)
        layout.addWidget(gb_filtros)

        # Novo CFOP
        gb_cfop = QGroupBox("Novo CFOP")
        h_cfop = QHBoxLayout(gb_cfop)
        h_cfop.addWidget(QLabel("CFOP:"))
        self.edit_novo_cfop = QLineEdit()
        self.edit_novo_cfop.setMaximumWidth(80)
        h_cfop.addWidget(self.edit_novo_cfop)
        h_cfop.addStretch()
        layout.addWidget(gb_cfop)

        # Processar
        self.btn_processar = QPushButton("Processar")
        self.btn_processar.clicked.connect(self.iniciar)
        layout.addWidget(self.btn_processar, alignment=Qt.AlignmentFlag.AlignCenter)

        # Progresso e Log
        self.progresso = QProgressBar()
        self.progresso.setRange(0, 0)
        self.progresso.setVisible(False)
        layout.addWidget(self.progresso)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

    def sel_origem(self):
        f, _ = QFileDialog.getOpenFileName(self, "Arquivo SPED", "", "Texto (*.txt);;Todos (*.*)")
        if f:
            self.edit_origem.setText(f)

    def sel_destino(self):
        f, _ = QFileDialog.getSaveFileName(self, "Salvar como", "", "Texto (*.txt);;Todos (*.*)")
        if f:
            self.edit_destino.setText(f)

    def iniciar(self):
        orig = self.edit_origem.text().strip()
        dest = self.edit_destino.text().strip()
        if not orig or not dest:
            QMessageBox.warning(self, "Aviso", "Selecione origem e destino.")
            return
        novo_cfop = self.edit_novo_cfop.text().strip()
        if not novo_cfop:
            QMessageBox.warning(self, "Aviso", "Informe o novo CFOP.")
            return

        mov = self.cmb_mov.currentText()
        if mov.startswith("Entrada"):
            tipo = "0"
        elif mov.startswith("Saída"):
            tipo = "1"
        else:
            tipo = None

        self.worker = ProcessWorker(
            orig, dest, tipo, novo_cfop,
            self.edit_cst.text(),
            self.edit_numdoc.text(),
            self.edit_coditem.text()
        )
        self.worker.finished.connect(self.finalizado)
        self.worker.error.connect(self.erro)
        self.worker.started.connect(self.inicio)
        self.worker.start()

    def inicio(self):
        self.progresso.setVisible(True)
        self.btn_processar.setEnabled(False)
        self.log.append("Processando...")

    def finalizado(self, tot_docs, mod_docs, itens, msg):
        self.progresso.setVisible(False)
        self.btn_processar.setEnabled(True)
        self.log.append(f"Documentos encontrados: {tot_docs}")
        self.log.append(f"Documentos modificados: {mod_docs}")
        self.log.append(f"Itens alterados: {itens}")
        self.log.append(msg)
        QMessageBox.information(self, "Sucesso", msg)

    def erro(self, msg):
        self.progresso.setVisible(False)
        self.btn_processar.setEnabled(True)
        self.log.append(f"ERRO: {msg}")
        QMessageBox.critical(self, "Erro", msg)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())