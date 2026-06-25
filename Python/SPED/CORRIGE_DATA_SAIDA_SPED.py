import sys
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog, QMessageBox,
    QComboBox, QGroupBox, QRadioButton, QButtonGroup, QCheckBox,
    QProgressBar, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal


class ProcessWorker(QThread):
    """Thread para processamento do arquivo sem travar a interface."""
    finished = pyqtSignal(int, int, int, int, str)   # total, modificadas, erros, filtradas, msg extra
    error = pyqtSignal(str)

    def __init__(self, source_path, dest_path, input_start, input_end,
                 dest_is_specific, dest_value, selected_models, movimento, date_target):
        super().__init__()
        self.source_path = source_path
        self.dest_path = dest_path
        self.input_start = input_start
        self.input_end = input_end
        self.dest_is_specific = dest_is_specific
        self.dest_value = dest_value
        self.selected_models = selected_models
        self.movimento = movimento      # None, '0' ou '1'
        self.date_target = date_target  # 'dt_doc', 'dt_e_s', 'both'

    def run(self):
        try:
            total = modif = err = filtradas = 0

            # Tentar codificação latin-1
            with open(self.source_path, 'r', encoding='latin-1') as fin, \
                 open(self.dest_path, 'w', encoding='latin-1') as fout:

                for line in fin:
                    if line.startswith("|C100|"):
                        total += 1
                        fields = line.strip().split("|")
                        if len(fields) < 12:
                            fout.write(line)
                            continue

                        # Campos relevantes
                        ind_oper = fields[2] if len(fields) > 2 else ""
                        mod = fields[5] if len(fields) > 5 else ""
                        dt_doc_str = fields[10] if len(fields) > 10 else ""
                        dt_e_s_str = fields[11] if len(fields) > 11 else ""

                        # Filtro de modelo
                        if self.selected_models and mod not in self.selected_models:
                            fout.write(line)
                            continue

                        # Filtro de tipo de movimento (IND_OPER)
                        if self.movimento is not None:
                            if ind_oper != self.movimento:
                                fout.write(line)
                                continue

                        # Determinar a data de referência para o filtro
                        # (sempre verificamos DT_E_S, conforme lógica original)
                        if dt_e_s_str:
                            try:
                                dt_e_s = datetime.strptime(dt_e_s_str, "%d%m%Y").date()
                            except ValueError:
                                fout.write(line)
                                err += 1
                                continue

                            if self.input_start <= dt_e_s <= self.input_end:
                                # Aplica correção nas datas selecionadas
                                alterou = False

                                # Data de emissão (DT_DOC)
                                if self.date_target in ('dt_doc', 'both') and dt_doc_str:
                                    try:
                                        dt_doc = datetime.strptime(dt_doc_str, "%d%m%Y").date()
                                    except ValueError:
                                        dt_doc = dt_e_s   # fallback, mas não altera
                                    if self.dest_is_specific:
                                        new_dt = self.dest_value
                                    else:
                                        new_dt = dt_doc + timedelta(days=self.dest_value)
                                    fields[10] = new_dt.strftime("%d%m%Y")
                                    alterou = True

                                # Data de saída (DT_E_S)
                                if self.date_target in ('dt_e_s', 'both'):
                                    if self.dest_is_specific:
                                        new_dt = self.dest_value
                                    else:
                                        new_dt = dt_e_s + timedelta(days=self.dest_value)
                                    fields[11] = new_dt.strftime("%d%m%Y")
                                    alterou = True

                                if alterou:
                                    modif += 1
                                    line = "|".join(fields) + "\n"
                            # else: fora do período, mantém
                        # else: sem data de saída, mantém

                    fout.write(line)

            self.finished.emit(total, modif, err, filtradas, "Processamento concluído.")
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Corretor de Datas - SPED C100 (com tipo de movimento)")
        self.setMinimumSize(700, 650)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # ---- Arquivo origem/destino ----
        group_arquivo = QGroupBox("Arquivos")
        grid_arq = QVBoxLayout(group_arquivo)
        # Origem
        h1 = QHBoxLayout()
        h1.addWidget(QLabel("Origem:"))
        self.edit_orig = QLineEdit()
        h1.addWidget(self.edit_orig)
        btn_orig = QPushButton("Procurar...")
        btn_orig.clicked.connect(self.selecionar_origem)
        h1.addWidget(btn_orig)
        grid_arq.addLayout(h1)
        # Destino
        h2 = QHBoxLayout()
        h2.addWidget(QLabel("Destino:"))
        self.edit_dest = QLineEdit()
        h2.addWidget(self.edit_dest)
        btn_dest = QPushButton("Procurar...")
        btn_dest.clicked.connect(self.selecionar_destino)
        h2.addWidget(btn_dest)
        grid_arq.addLayout(h2)
        layout.addWidget(group_arquivo)

        # ---- Filtro de data de entrada (DT_E_S) ----
        group_filtro = QGroupBox("Filtro: registros com data de saída (DT_E_S)")
        vf = QVBoxLayout(group_filtro)

        self.btn_especifico = QRadioButton("Dia específico")
        self.btn_periodo = QRadioButton("Período (início a fim)")
        self.btn_especifico.setChecked(True)
        self.grupo_filtro = QButtonGroup()
        self.grupo_filtro.addButton(self.btn_especifico, 1)
        self.grupo_filtro.addButton(self.btn_periodo, 2)
        self.grupo_filtro.idClicked.connect(self.toggle_filtro)
        vf.addWidget(self.btn_especifico)
        vf.addWidget(self.btn_periodo)

        # Container dia específico
        self.frame_especifico = QFrame()
        fe = QHBoxLayout(self.frame_especifico)
        fe.addWidget(QLabel("Data (DDMMAAAA):"))
        self.edit_data_especifica = QLineEdit()
        self.edit_data_especifica.setMaximumWidth(120)
        fe.addWidget(self.edit_data_especifica)
        fe.addStretch()
        vf.addWidget(self.frame_especifico)

        # Container período
        self.frame_periodo = QFrame()
        fp = QHBoxLayout(self.frame_periodo)
        fp.addWidget(QLabel("Início (DDMMAAAA):"))
        self.edit_inicio = QLineEdit()
        self.edit_inicio.setMaximumWidth(120)
        fp.addWidget(self.edit_inicio)
        fp.addWidget(QLabel("Fim (DDMMAAAA):"))
        self.edit_fim = QLineEdit()
        self.edit_fim.setMaximumWidth(120)
        fp.addWidget(self.edit_fim)
        fp.addStretch()
        vf.addWidget(self.frame_periodo)
        self.frame_periodo.setVisible(False)

        layout.addWidget(group_filtro)

        # ---- Filtro de modelo de documento ----
        group_mod = QGroupBox("Ignorar registros por modelo (opcional)")
        hmod = QHBoxLayout(group_mod)
        self.chk_55 = QCheckBox("55 - NF-e")
        self.chk_57 = QCheckBox("57 - CT-e")
        self.chk_65 = QCheckBox("65 - NFC-e")
        hmod.addWidget(self.chk_55)
        hmod.addWidget(self.chk_57)
        hmod.addWidget(self.chk_65)
        hmod.addStretch()
        layout.addWidget(group_mod)

        # ---- Filtro de tipo de movimento (novo) ----
        group_mov = QGroupBox("Tipo de Movimento (IND_OPER)")
        hm = QHBoxLayout(group_mov)
        hm.addWidget(QLabel("Filtrar por:"))
        self.cmb_movimento = QComboBox()
        self.cmb_movimento.addItems(["Todos", "Entrada (0)", "Saída (1)"])
        hm.addWidget(self.cmb_movimento)
        hm.addStretch()
        layout.addWidget(group_mov)

        # ---- Seleção de data(s) a alterar (novo) ----
        group_datas = QGroupBox("Data(s) a alterar")
        vdat = QVBoxLayout(group_datas)
        self.btn_dt_emissao = QRadioButton("Data de Emissão (DT_DOC)")
        self.btn_dt_saida = QRadioButton("Data de Saída (DT_E_S)")
        self.btn_ambas = QRadioButton("Ambas (DT_DOC e DT_E_S)")
        self.btn_dt_saida.setChecked(True)   # padrão: data de saída
        self.grupo_datas = QButtonGroup()
        self.grupo_datas.addButton(self.btn_dt_emissao, 1)
        self.grupo_datas.addButton(self.btn_dt_saida, 2)
        self.grupo_datas.addButton(self.btn_ambas, 3)
        vdat.addWidget(self.btn_dt_emissao)
        vdat.addWidget(self.btn_dt_saida)
        vdat.addWidget(self.btn_ambas)
        layout.addWidget(group_datas)

        # ---- Correção: nova data ----
        group_corr = QGroupBox("Correção: alterar para")
        vc = QVBoxLayout(group_corr)

        self.btn_dest_especifico = QRadioButton("Data específica")
        self.btn_dest_dias = QRadioButton("Adicionar dias")
        self.btn_dest_especifico.setChecked(True)
        self.grupo_dest = QButtonGroup()
        self.grupo_dest.addButton(self.btn_dest_especifico, 1)
        self.grupo_dest.addButton(self.btn_dest_dias, 2)
        self.grupo_dest.idClicked.connect(self.toggle_dest)
        vc.addWidget(self.btn_dest_especifico)
        vc.addWidget(self.btn_dest_dias)

        # Container data específica
        self.frame_dest_especifico = QFrame()
        fde = QHBoxLayout(self.frame_dest_especifico)
        fde.addWidget(QLabel("Nova data (DDMMAAAA):"))
        self.edit_dest_data = QLineEdit()
        self.edit_dest_data.setMaximumWidth(120)
        fde.addWidget(self.edit_dest_data)
        fde.addStretch()
        vc.addWidget(self.frame_dest_especifico)

        # Container adicionar dias
        self.frame_dest_dias = QFrame()
        fdd = QHBoxLayout(self.frame_dest_dias)
        fdd.addWidget(QLabel("Dias a adicionar:"))
        self.edit_dias = QLineEdit()
        self.edit_dias.setMaximumWidth(80)
        fdd.addWidget(self.edit_dias)
        fdd.addStretch()
        vc.addWidget(self.frame_dest_dias)
        self.frame_dest_dias.setVisible(False)

        layout.addWidget(group_corr)

        # ---- Botão processar e progresso ----
        self.btn_processar = QPushButton("Processar Arquivo")
        self.btn_processar.clicked.connect(self.iniciar_processamento)
        layout.addWidget(self.btn_processar, alignment=Qt.AlignmentFlag.AlignCenter)

        self.progresso = QProgressBar()
        self.progresso.setRange(0, 0)  # modo indeterminado
        self.progresso.setVisible(False)
        layout.addWidget(self.progresso)

        # Log
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(120)
        layout.addWidget(self.log)

    def toggle_filtro(self, id_):
        if id_ == 1:  # específico
            self.frame_especifico.setVisible(True)
            self.frame_periodo.setVisible(False)
        else:  # período
            self.frame_especifico.setVisible(False)
            self.frame_periodo.setVisible(True)

    def toggle_dest(self, id_):
        if id_ == 1:
            self.frame_dest_especifico.setVisible(True)
            self.frame_dest_dias.setVisible(False)
        else:
            self.frame_dest_especifico.setVisible(False)
            self.frame_dest_dias.setVisible(True)

    def selecionar_origem(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Selecionar arquivo SPED", "",
                                               "Arquivos texto (*.txt);;Todos (*.*)")
        if fname:
            self.edit_orig.setText(fname)

    def selecionar_destino(self):
        fname, _ = QFileDialog.getSaveFileName(self, "Salvar arquivo", "",
                                               "Arquivos texto (*.txt);;Todos (*.*)")
        if fname:
            self.edit_dest.setText(fname)

    def validate_date(self, date_str, field_name):
        try:
            return datetime.strptime(date_str.strip(), "%d%m%Y").date()
        except ValueError:
            QMessageBox.critical(self, "Erro",
                                 f"{field_name} deve estar no formato DDMMAAAA (ex: 31122024).")
            return None

    def iniciar_processamento(self):
        # Validações dos campos
        orig = self.edit_orig.text().strip()
        dest = self.edit_dest.text().strip()
        if not orig or not dest:
            QMessageBox.warning(self, "Aviso", "Selecione os arquivos de origem e destino.")
            return

        # Filtro de data de entrada
        if self.btn_especifico.isChecked():
            data_str = self.edit_data_especifica.text()
            if not data_str:
                QMessageBox.warning(self, "Aviso", "Informe a data específica para o filtro.")
                return
            data = self.validate_date(data_str, "Data do filtro")
            if data is None:
                return
            inicio = fim = data
        else:
            ini_str = self.edit_inicio.text()
            fim_str = self.edit_fim.text()
            if not ini_str or not fim_str:
                QMessageBox.warning(self, "Aviso", "Informe as datas inicial e final.")
                return
            inicio = self.validate_date(ini_str, "Data inicial")
            fim = self.validate_date(fim_str, "Data final")
            if inicio is None or fim is None:
                return
            if inicio > fim:
                QMessageBox.critical(self, "Erro", "Data inicial maior que a final.")
                return

        # Tipo de destino
        dest_is_specific = self.btn_dest_especifico.isChecked()
        if dest_is_specific:
            new_data_str = self.edit_dest_data.text()
            if not new_data_str:
                QMessageBox.warning(self, "Aviso", "Informe a nova data.")
                return
            new_data = self.validate_date(new_data_str, "Nova data")
            if new_data is None:
                return
            dest_value = new_data
        else:
            dias_str = self.edit_dias.text()
            if not dias_str:
                QMessageBox.warning(self, "Aviso", "Informe a quantidade de dias.")
                return
            try:
                dias = int(dias_str)
            except ValueError:
                QMessageBox.critical(self, "Erro", "A quantidade de dias deve ser um número inteiro.")
                return
            dest_value = dias

        # Modelos selecionados
        modelos = []
        if self.chk_55.isChecked():
            modelos.append("55")
        if self.chk_57.isChecked():
            modelos.append("57")
        if self.chk_65.isChecked():
            modelos.append("65")

        # Tipo de movimento
        mov_texto = self.cmb_movimento.currentText()
        if mov_texto == "Entrada (0)":
            movimento = "0"
        elif mov_texto == "Saída (1)":
            movimento = "1"
        else:
            movimento = None

        # Data(s) a alterar
        if self.btn_dt_emissao.isChecked():
            date_target = 'dt_doc'
        elif self.btn_dt_saida.isChecked():
            date_target = 'dt_e_s'
        else:
            date_target = 'both'

        # Configura e inicia thread
        self.worker = ProcessWorker(orig, dest, inicio, fim,
                                    dest_is_specific, dest_value,
                                    modelos, movimento, date_target)
        self.worker.finished.connect(self.processamento_finalizado)
        self.worker.error.connect(self.erro_processamento)
        self.worker.started.connect(self.antes_processar)
        self.worker.start()

    def antes_processar(self):
        self.progresso.setVisible(True)
        self.btn_processar.setEnabled(False)
        self.log.append("Processando...")

    def processamento_finalizado(self, total, modif, err, filtradas, msg):
        self.progresso.setVisible(False)
        self.btn_processar.setEnabled(True)
        self.log.append(f"Total C100: {total}")
        self.log.append(f"Modificados: {modif}")
        self.log.append(f"Erros de data: {err}")
        self.log.append(msg)
        QMessageBox.information(self, "Sucesso",
                                f"Processamento concluído!\n\n"
                                f"Total de registros C100: {total}\n"
                                f"Registros modificados: {modif}\n"
                                f"Erros de data: {err}")

    def erro_processamento(self, erro):
        self.progresso.setVisible(False)
        self.btn_processar.setEnabled(True)
        self.log.append(f"ERRO: {erro}")
        QMessageBox.critical(self, "Erro", erro)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())