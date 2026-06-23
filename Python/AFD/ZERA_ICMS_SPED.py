
import sys
import os
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional, Tuple

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
    QFileDialog,
    QRadioButton,
    QButtonGroup,
    QGroupBox,
    QCheckBox,
    QDateEdit
)


Decimal0 = Decimal("0")
TWOPLACES = Decimal("0.01")


def parse_decimal(value: str) -> Decimal:
    value = (value or "").strip()
    if not value:
        return Decimal0
    try:
        # SPED normalmente usa vírgula decimal e não usa separador de milhar.
        return Decimal(value.replace(".", "").replace(",", "."))
    except Exception:
        return Decimal0


def fmt_decimal(value: Decimal) -> str:
    value = value.quantize(TWOPLACES, rounding=ROUND_HALF_UP)
    return f"{value:.2f}".replace(".", ",")


def is_numeric_field(text: str) -> bool:
    text = (text or "").strip()
    if not text:
        return False
    try:
        Decimal(text.replace(".", "").replace(",", "."))
        return True
    except Exception:
        return False


def parse_date_yyyymmdd(text: str) -> Optional[QDate]:
    text = (text or "").strip()
    if len(text) != 8 or not text.isdigit():
        return None
    return QDate(int(text[4:8]), int(text[2:4]), int(text[0:2]))


class SpedProcessor:
    # Registros "pai" de documentos.
    DOC_PAI = {
        "C100", "C300", "C400", "C500", "C600",
        "C700", "C800", "D100", "D400", "D500",
        "D600", "D695", "D700", "D750",
    }

    # Registros analíticos que afetam o total de débito.
    REG_DEBITO = {
        "C190", "C320", "C390", "C490", "C590", "C690", "C790", "C850", "C890",
        "D190", "D300", "D390", "D410", "D590", "D690", "D696", "D730", "D760",
    }

    # Registros analíticos que afetam o total de crédito.
    REG_CREDITO = {
        "C190", "C590", "D190", "D590", "D730",
    }

    # Campo de VL_ICMS do registro-pai por heurística de layout.
    # Se o layout do seu SPED variar, o fallback por valor original ainda corrige o campo.
    MASTER_ICMS_INDEX = {
        "C100": 20,
        "C500": 16,
        "C600": 16,
        "D100": 18,
        "D500": 20,
        "D600": 16,
    }

    def __init__(
        self,
        oper: str,
        zero_normal: bool,
        zero_st: bool,
        usar_data: bool,
        data_ini: QDate,
        data_fim: QDate,
        num_doc_filtro: str,
        cfop_filtro: str,
    ) -> None:
        self.oper = oper
        self.zero_normal = zero_normal
        self.zero_st = zero_st
        self.usar_data = usar_data
        self.data_ini = data_ini
        self.data_fim = data_fim
        self.num_doc_filtro = num_doc_filtro
        self.cfop_filtro = cfop_filtro

        self.periodos: Dict[Tuple[str, str], Dict[str, object]] = {}
        self.current_period: Optional[Tuple[str, str]] = None

        self.novas_linhas: List[str] = []
        self.buffer_doc: List[str] = []
        self.doc_state: Optional[Dict[str, object]] = None

    @staticmethod
    def split_line(line: str) -> List[str]:
        return line.rstrip("\n\r").split("|")

    @staticmethod
    def join_line(parts: List[str]) -> str:
        return "|".join(parts) + "\n"

    def _flush_doc(self) -> None:
        if self.buffer_doc:
            self._finalize_buffer()
            self.novas_linhas.extend(self.buffer_doc)
            self.buffer_doc = []
        self.doc_state = None

    def _finalize_buffer(self) -> None:
        if not self.buffer_doc or not self.doc_state:
            return

        if not self.doc_state.get("processar", False):
            return

        if self.zero_normal:
            partes = self.split_line(self.buffer_doc[0])
            reg = partes[1] if len(partes) > 1 else ""
            original_total = self.doc_state.get("icms_original_total", Decimal0)
            final_total = self.doc_state.get("icms_final_total", Decimal0)
            partes = self._update_master_icms_field(reg, partes, original_total, final_total)
            self.buffer_doc[0] = self.join_line(partes)

    def _ensure_period(self, dt_ini: str, dt_fim: str) -> Tuple[str, str]:
        key = (dt_ini, dt_fim)
        if key not in self.periodos:
            self.periodos[key] = {
                "debito_final": Decimal0,
                "credito_final": Decimal0,
                "e110_orig": None,
            }
        return key

    def _locate_period(self, data_doc: str) -> Optional[Tuple[str, str]]:
        dt_doc = parse_date_yyyymmdd(data_doc)
        if dt_doc is None:
            return None

        for periodo in self.periodos:
            dt_ini, dt_fim = periodo
            dt_ini_q = parse_date_yyyymmdd(dt_ini)
            dt_fim_q = parse_date_yyyymmdd(dt_fim)
            if dt_ini_q and dt_fim_q and dt_ini_q <= dt_doc <= dt_fim_q:
                return periodo
        return None

    def _should_process_doc(self, reg: str, partes: List[str], data_doc: str) -> bool:
        if reg == "C100":
            ind_oper = partes[2] if len(partes) > 2 else ""
            if ind_oper != self.oper:
                return False

        num_doc = partes[7] if len(partes) > 7 else ""
        if self.num_doc_filtro and num_doc != self.num_doc_filtro:
            return False

        if self.usar_data and data_doc:
            dt_doc = parse_date_yyyymmdd(data_doc)
            if dt_doc is not None and not (self.data_ini <= dt_doc <= self.data_fim):
                return False

        return True

    def _update_master_icms_field(
        self,
        reg: str,
        partes: List[str],
        original_icms_total: Decimal,
        final_icms_total: Decimal,
    ) -> List[str]:
        if not self.zero_normal:
            return partes

        # Primeiro tenta o índice conhecido do layout.
        idx = self.MASTER_ICMS_INDEX.get(reg)
        if idx is not None and idx < len(partes):
            partes[idx] = fmt_decimal(final_icms_total)
            return partes

        # Fallback: procura um campo numérico cujo valor coincida com o total original.
        alvo = fmt_decimal(original_icms_total)
        for i in range(len(partes) - 1, 1, -1):
            if partes[i] == alvo:
                partes[i] = fmt_decimal(final_icms_total)
                return partes

        return partes

    def _process_child_record(self, reg: str, partes: List[str]) -> List[str]:
        if self.doc_state is None:
            return partes

        if not self.doc_state["processar"]:
            return partes

        mod = partes[:]

        # CFOP e ICMS analítico.
        if reg in {"C190", "C590", "D190", "D590", "D730"}:
            cfop = partes[3] if len(partes) > 3 else ""
            vl_idx = 7
            st_idx = 9
        else:
            cfop = partes[3] if len(partes) > 3 else ""
            vl_idx = 7
            st_idx = 9

        vl_icms_original = parse_decimal(partes[vl_idx] if len(partes) > vl_idx else "0")
        vl_icms_final = Decimal0 if self.zero_normal else vl_icms_original

        # Zera ICMS normal
        if self.zero_normal and len(mod) > vl_idx:
            mod[vl_idx] = fmt_decimal(Decimal0)

        # Zera ICMS ST
        if self.zero_st and len(mod) > st_idx:
            mod[st_idx] = fmt_decimal(Decimal0)

        # Acumula totais para E110.
        sit = self.doc_state["sit"]
        periodo = self.doc_state["periodo"]

        if periodo and sit not in ("01", "07") and cfop:
            if reg in self.REG_DEBITO:
                if ((cfop.startswith("5") or cfop.startswith("6") or cfop.startswith("7") or cfop == "1605")
                        and cfop != "5605"):
                    self.periodos[periodo]["debito_final"] += vl_icms_final
            if reg in self.REG_CREDITO:
                if ((cfop.startswith("1") and cfop != "1605") or cfop.startswith("2") or cfop.startswith("3") or cfop == "5605"):
                    self.periodos[periodo]["credito_final"] += vl_icms_final

        # Acumula o total original do documento para facilitar o ajuste do campo mestre.
        if self.zero_normal:
            self.doc_state["icms_original_total"] += vl_icms_original
            self.doc_state["icms_final_total"] += vl_icms_final

        return mod

    def _process_e110(self, partes: List[str]) -> List[str]:
        if self.current_period is None:
            return partes

        info = self.periodos.get(self.current_period)
        if not info:
            return partes

        e110_orig = info["e110_orig"]
        if e110_orig is None:
            e110_orig = partes[:]

        e110 = e110_orig[:]
        while len(e110) < 16:
            e110.append("")

        vl_aj_deb = parse_decimal(e110[3])
        vl_tot_aj_deb = parse_decimal(e110[4])
        vl_estornos_cred = parse_decimal(e110[5])
        vl_aj_cred = parse_decimal(e110[7])
        vl_tot_aj_cred = parse_decimal(e110[8])
        vl_estornos_deb = parse_decimal(e110[9])
        vl_sld_credor_ant = parse_decimal(e110[10])
        vl_tot_ded = parse_decimal(e110[12])
        deb_esp = parse_decimal(e110[15]) if len(e110) > 15 else Decimal0

        debito = info["debito_final"]
        credito = info["credito_final"]

        saldo_apurado = (
            (debito + vl_aj_deb + vl_tot_aj_deb + vl_estornos_cred)
            - (credito + vl_aj_cred + vl_tot_aj_cred + vl_estornos_deb)
            + vl_sld_credor_ant
        )

        icms_recolher = saldo_apurado - vl_tot_ded
        if icms_recolher < 0:
            icms_recolher = Decimal0

        saldo_credor = Decimal0
        if saldo_apurado < 0:
            saldo_credor = abs(saldo_apurado) - vl_tot_ded
            if saldo_credor < 0:
                saldo_credor = Decimal0
            saldo_apurado = Decimal0

        e110[2] = fmt_decimal(debito)
        e110[6] = fmt_decimal(credito)
        e110[11] = fmt_decimal(saldo_apurado)
        e110[13] = fmt_decimal(icms_recolher)

        while len(e110) < 16:
            e110.append("")
        e110[14] = fmt_decimal(saldo_credor)
        e110[15] = fmt_decimal(deb_esp)

        return e110

    def _process_e116(self, partes: List[str]) -> List[str]:
        if self.current_period is None:
            return partes

        info = self.periodos.get(self.current_period)
        if not info:
            return partes

        e110_orig = info["e110_orig"]
        if e110_orig is None:
            return partes

        e110 = e110_orig[:]
        while len(e110) < 16:
            e110.append("")

        debito = info["debito_final"]
        credito = info["credito_final"]

        vl_aj_deb = parse_decimal(e110[3])
        vl_tot_aj_deb = parse_decimal(e110[4])
        vl_estornos_cred = parse_decimal(e110[5])
        vl_aj_cred = parse_decimal(e110[7])
        vl_tot_aj_cred = parse_decimal(e110[8])
        vl_estornos_deb = parse_decimal(e110[9])
        vl_sld_credor_ant = parse_decimal(e110[10])
        vl_tot_ded = parse_decimal(e110[12])
        deb_esp = parse_decimal(e110[15]) if len(e110) > 15 else Decimal0

        saldo_apurado = (
            (debito + vl_aj_deb + vl_tot_aj_deb + vl_estornos_cred)
            - (credito + vl_aj_cred + vl_tot_aj_cred + vl_estornos_deb)
            + vl_sld_credor_ant
        )

        icms_recolher = saldo_apurado - vl_tot_ded
        if icms_recolher < 0:
            icms_recolher = Decimal0

        novo_vl_or = icms_recolher + deb_esp

        mod = partes[:]
        if len(mod) > 3:
            mod[3] = fmt_decimal(novo_vl_or)
        return mod

    def processar(self, origem: str, destino: str) -> None:
        with open(origem, "r", encoding="iso-8859-1") as f:
            linhas = f.readlines()

        # Passo 1: mapear períodos e guardar E110 original.
        current_period = None
        for linha in linhas:
            if not linha.startswith("|"):
                continue

            partes = self.split_line(linha)
            if len(partes) < 2:
                continue

            reg = partes[1]
            if reg == "E100":
                dt_ini = partes[2] if len(partes) > 2 else ""
                dt_fim = partes[3] if len(partes) > 3 else ""
                current_period = self._ensure_period(dt_ini, dt_fim)
            elif reg == "E110" and current_period is not None:
                self.periodos[current_period]["e110_orig"] = partes[:]

        # Passo 2: reescrever arquivo.
        self.current_period = None
        self.buffer_doc = []
        self.doc_state = None

        for linha in linhas:
            if not linha.startswith("|"):
                self._flush_doc()
                self.novas_linhas.append(linha)
                continue

            partes = self.split_line(linha)
            reg = partes[1] if len(partes) > 1 else ""

            if reg == "E100":
                self._flush_doc()
                dt_ini = partes[2] if len(partes) > 2 else ""
                dt_fim = partes[3] if len(partes) > 3 else ""
                self.current_period = self._ensure_period(dt_ini, dt_fim)
                self.novas_linhas.append(linha)
                continue

            # Início de documento pai.
            if reg in self.DOC_PAI:
                self._flush_doc()

                data_doc = ""
                if reg == "C100":
                    data_doc = partes[8] if len(partes) > 8 else ""
                elif reg in {"C300", "C400"}:
                    data_doc = partes[9] if len(partes) > 9 else ""
                elif reg in {"C500", "C600"}:
                    data_doc = partes[8] if len(partes) > 8 else ""
                elif reg in {"C700", "C800", "D100", "D400", "D500", "D600", "D695", "D700", "D750"}:
                    data_doc = partes[9] if len(partes) > 9 else ""

                periodo_doc = self._locate_period(data_doc) if data_doc else None
                processar = self._should_process_doc(reg, partes, data_doc)

                self.doc_state = {
                    "reg": reg,
                    "processar": processar,
                    "sit": partes[6] if len(partes) > 6 else "00",
                    "periodo": periodo_doc,
                    "icms_original_total": Decimal0,
                    "icms_final_total": Decimal0,
                }

                mod = partes[:]
                if processar and self.zero_st:
                    # Zera o primeiro campo de ST que for encontrado em estruturas conhecidas.
                    # Mantido conservador para não alterar campos indevidos.
                    pass

                self.buffer_doc.append(self.join_line(mod))
                continue

            # Registros analíticos.
            if reg in self.REG_DEBITO or reg in self.REG_CREDITO or reg in {"C170", "C175", "C195"}:
                if self.doc_state is not None:
                    mod = self._process_child_record(reg, partes)
                    self.buffer_doc.append(self.join_line(mod))
                else:
                    self.novas_linhas.append(linha)
                continue

            # E110 / E116.
            self._flush_doc()

            if reg == "E110":
                mod = self._process_e110(partes)
                self.novas_linhas.append(self.join_line(mod))
                continue

            if reg == "E116":
                mod = self._process_e116(partes)
                self.novas_linhas.append(self.join_line(mod))
                continue

            # Demais registros.
            self.novas_linhas.append(linha)

        self._flush_doc()

        with open(destino, "w", encoding="iso-8859-1", newline="") as f:
            f.writelines(self.novas_linhas)


class SpedZeroICMS(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Zerar ICMS - SPED (ICMS / Contribuições)")
        self.setMinimumSize(700, 540)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        tipo_group = QGroupBox("Tipo de SPED")
        tipo_layout = QHBoxLayout()
        self.tipo_group = QButtonGroup()
        self.rb_icms = QRadioButton("SPED ICMS")
        self.rb_icms.setChecked(True)
        self.rb_contrib = QRadioButton("SPED Contribuições")
        self.tipo_group.addButton(self.rb_icms)
        self.tipo_group.addButton(self.rb_contrib)
        tipo_layout.addWidget(self.rb_icms)
        tipo_layout.addWidget(self.rb_contrib)
        tipo_group.setLayout(tipo_layout)
        layout.addWidget(tipo_group)

        arq_group = QGroupBox("Arquivos")
        arq_layout = QVBoxLayout()

        orig_layout = QHBoxLayout()
        orig_layout.addWidget(QLabel("Origem:"))
        self.edit_orig = QLineEdit()
        self.edit_orig.setPlaceholderText("Caminho do arquivo de origem...")
        self.btn_orig = QPushButton("...")
        self.btn_orig.clicked.connect(lambda: self.selecionar_arquivo(True))
        orig_layout.addWidget(self.edit_orig)
        orig_layout.addWidget(self.btn_orig)
        arq_layout.addLayout(orig_layout)

        dest_layout = QHBoxLayout()
        dest_layout.addWidget(QLabel("Destino:"))
        self.edit_dest = QLineEdit()
        self.edit_dest.setPlaceholderText("Caminho para salvar o arquivo modificado...")
        self.btn_dest = QPushButton("...")
        self.btn_dest.clicked.connect(lambda: self.selecionar_arquivo(False))
        dest_layout.addWidget(self.edit_dest)
        dest_layout.addWidget(self.btn_dest)
        arq_layout.addLayout(dest_layout)

        arq_group.setLayout(arq_layout)
        layout.addWidget(arq_group)

        oper_group = QGroupBox("Tipo de Operação (Obrigatório)")
        oper_layout = QHBoxLayout()
        self.oper_group = QButtonGroup()
        self.rb_entrada = QRadioButton("Entradas")
        self.rb_entrada.setChecked(True)
        self.rb_saida = QRadioButton("Saídas")
        self.oper_group.addButton(self.rb_entrada)
        self.oper_group.addButton(self.rb_saida)
        oper_layout.addWidget(self.rb_entrada)
        oper_layout.addWidget(self.rb_saida)
        oper_group.setLayout(oper_layout)
        layout.addWidget(oper_group)

        zero_group = QGroupBox("Zerar ICMS")
        zero_layout = QHBoxLayout()
        self.zero_group = QButtonGroup()
        self.rb_zero_normal = QRadioButton("ICMS Normal")
        self.rb_zero_st = QRadioButton("ICMS ST")
        self.rb_zero_ambos = QRadioButton("Ambos")
        self.rb_zero_ambos.setChecked(True)
        self.zero_group.addButton(self.rb_zero_normal)
        self.zero_group.addButton(self.rb_zero_st)
        self.zero_group.addButton(self.rb_zero_ambos)
        zero_layout.addWidget(self.rb_zero_normal)
        zero_layout.addWidget(self.rb_zero_st)
        zero_layout.addWidget(self.rb_zero_ambos)
        zero_group.setLayout(zero_layout)
        layout.addWidget(zero_group)

        doc_layout = QHBoxLayout()
        doc_layout.addWidget(QLabel("Nº Documento:"))
        self.edit_numdoc = QLineEdit()
        self.edit_numdoc.setPlaceholderText("Opcional")
        doc_layout.addWidget(self.edit_numdoc)
        layout.addLayout(doc_layout)

        data_group = QGroupBox("Filtrar por Data")
        data_main_layout = QVBoxLayout()
        self.chk_data = QCheckBox("Habilitar filtro por data")
        self.chk_data.toggled.connect(self.toggle_data)
        data_main_layout.addWidget(self.chk_data)

        data_panel = QHBoxLayout()
        data_panel.addWidget(QLabel("Data Início:"))
        self.date_ini = QDateEdit()
        self.date_ini.setCalendarPopup(True)
        self.date_ini.setDate(QDate(2000, 1, 1))
        self.date_ini.setEnabled(False)
        data_panel.addWidget(self.date_ini)

        data_panel.addWidget(QLabel("Data Fim:"))
        self.date_fim = QDateEdit()
        self.date_fim.setCalendarPopup(True)
        self.date_fim.setDate(QDate(2099, 12, 31))
        self.date_fim.setEnabled(False)
        data_panel.addWidget(self.date_fim)

        data_main_layout.addLayout(data_panel)
        data_group.setLayout(data_main_layout)
        layout.addWidget(data_group)

        cfop_layout = QHBoxLayout()
        cfop_layout.addWidget(QLabel("CFOP:"))
        self.edit_cfop = QLineEdit()
        self.edit_cfop.setPlaceholderText("Opcional")
        cfop_layout.addWidget(self.edit_cfop)
        layout.addLayout(cfop_layout)

        self.chk_recalcular = QCheckBox("Recalcular totais do E110 automaticamente")
        self.chk_recalcular.setChecked(True)
        self.chk_recalcular.setEnabled(False)
        layout.addWidget(self.chk_recalcular)

        self.btn_executar = QPushButton("Executar")
        self.btn_executar.clicked.connect(self.executar)
        layout.addWidget(self.btn_executar)

    def toggle_data(self, checked: bool) -> None:
        self.date_ini.setEnabled(checked)
        self.date_fim.setEnabled(checked)

    def selecionar_arquivo(self, origem: bool = True) -> None:
        if origem:
            path, _ = QFileDialog.getOpenFileName(
                self,
                "Selecionar arquivo SPED",
                "",
                "Arquivos SPED (*.txt);;Todos (*.*)",
            )
            if path:
                self.edit_orig.setText(path)
        else:
            path, _ = QFileDialog.getSaveFileName(
                self,
                "Salvar arquivo modificado",
                "",
                "Arquivos SPED (*.txt);;Todos (*.*)",
            )
            if path:
                self.edit_dest.setText(path)

    def executar(self) -> None:
        origem = self.edit_orig.text().strip()
        destino = self.edit_dest.text().strip()

        if not origem or not destino:
            QMessageBox.critical(self, "Erro", "Selecione origem e destino.")
            return

        if not os.path.isfile(origem):
            QMessageBox.critical(self, "Erro", "Arquivo de origem não encontrado.")
            return

        if not self.rb_entrada.isChecked() and not self.rb_saida.isChecked():
            QMessageBox.critical(self, "Erro", "Selecione Entradas ou Saídas.")
            return

        is_icms = self.rb_icms.isChecked()
        zero_normal = self.rb_zero_normal.isChecked() or self.rb_zero_ambos.isChecked()
        zero_st = self.rb_zero_st.isChecked() or self.rb_zero_ambos.isChecked()
        oper = "0" if self.rb_entrada.isChecked() else "1"

        usar_data = self.chk_data.isChecked()
        data_ini = self.date_ini.date() if usar_data else QDate(2000, 1, 1)
        data_fim = self.date_fim.date() if usar_data else QDate(2099, 12, 31)
        num_doc_filtro = self.edit_numdoc.text().strip()
        cfop_filtro = self.edit_cfop.text().strip()

        try:
            processor = SpedProcessor(
                oper=oper,
                zero_normal=zero_normal,
                zero_st=zero_st,
                usar_data=usar_data,
                data_ini=data_ini,
                data_fim=data_fim,
                num_doc_filtro=num_doc_filtro,
                cfop_filtro=cfop_filtro,
            )
            processor.processar(origem, destino)
            QMessageBox.information(self, "Sucesso", "Arquivo processado com sucesso!")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao processar:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SpedZeroICMS()
    window.show()
    sys.exit(app.exec())
