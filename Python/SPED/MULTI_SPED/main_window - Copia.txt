import os
import sys
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QFileDialog,
    QMessageBox,
    QPushButton,
    QLabel
)
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QIODevice, QDate

from sped_model import SpedFile
from sped_processor import SpedProcessor


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loader = QUiLoader()
        base_dir = os.path.dirname(os.path.abspath(__file__))
        ui_file_path = os.path.join(base_dir, "main_window.ui")

        ui_file = QFile(ui_file_path)
        if not ui_file.open(QIODevice.ReadOnly):
            raise FileNotFoundError(f"Não foi possível encontrar o arquivo de UI em: {ui_file_path}")
        self.ui = loader.load(ui_file, self)
        ui_file.close()
        self.setCentralWidget(self.ui)

        # Atributos do modelo e processador
        self.sped = None
        self.processor = SpedProcessor()

        # Conectar sinais
        self.connect_signals()

        # Conectar checkboxes de data para habilitar/desabilitar os DateEdit
        self.ui.checkFiltrarDataEsp.toggled.connect(self.ui.dataEspecificaEdit.setEnabled)
        self.ui.checkFiltrarPeriodo.toggled.connect(
            lambda checked: (self.ui.dataInicioEdit.setEnabled(checked),
                            self.ui.dataFimEdit.setEnabled(checked))
        )

        # Configurar visibilidade inicial dos widgets de data
        self.toggle_date_mode()
        self.ui.radioDataEspecifica.toggled.connect(self.toggle_date_mode)
        self.ui.radioPeriodo.toggled.connect(self.toggle_date_mode)

        # Conectar sinais de atualização dos indicadores de filtro
        for widget_name in ["numDocEdit", "serieEdit", "cfopEdit", "codProdEdit", "ncmEdit"]:
            widget = getattr(self.ui, widget_name, None)
            if widget:
                widget.textChanged.connect(self.update_filter_indicators)

        # Conectar sinais de data (QDateEdit)
        self.ui.checkFiltrarDataEsp.toggled.connect(self.update_filter_indicators)
        self.ui.checkFiltrarPeriodo.toggled.connect(self.update_filter_indicators)
        self.ui.dataEspecificaEdit.dateChanged.connect(self.update_filter_indicators)
        self.ui.dataInicioEdit.dateChanged.connect(self.update_filter_indicators)
        self.ui.dataFimEdit.dateChanged.connect(self.update_filter_indicators)

        # Conectar outros widgets
        self.ui.checkModelo55.stateChanged.connect(self.update_filter_indicators)
        self.ui.checkModelo65.stateChanged.connect(self.update_filter_indicators)
        self.ui.radioEntrada.toggled.connect(self.update_filter_indicators)
        self.ui.radioSaida.toggled.connect(self.update_filter_indicators)
        self.ui.radioAmbos.toggled.connect(self.update_filter_indicators)
        self.ui.radioEmissao.toggled.connect(self.update_filter_indicators)
        self.ui.radioEntradaSaida.toggled.connect(self.update_filter_indicators)

        # Inicializar indicadores
        self.update_filter_indicators()

    def connect_signals(self):
        self.ui.browseButton.clicked.connect(self.browse_origin)
        self.ui.loadButton.clicked.connect(self.load_file)
        self.ui.saveButton.clicked.connect(self.save_file)
        self.ui.adjustBaseButton.clicked.connect(self.adjust_base)
        self.ui.executeCorrectionsButton.clicked.connect(self.execute_corrections)
        self.ui.recalcC190Button.clicked.connect(self.recalc_c190_manual)

    def toggle_date_mode(self):
        """Mostra/esconde campos de data específica ou período"""
        is_especifica = self.ui.radioDataEspecifica.isChecked()
        self.ui.widgetDataEspecifica.setVisible(is_especifica)
        self.ui.widgetPeriodoRange.setVisible(not is_especifica)

    def browse_origin(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar arquivo SPED",
            "",
            "Arquivos SPED (*.txt *.sped);;Todos (*.*)",
        )
        if path:
            self.ui.originEdit.setText(path)
            self.load_file()  # Carrega automaticamente

    def load_file(self):
        path = self.ui.originEdit.text().strip()
        if not path:
            QMessageBox.warning(self, "Aviso", "Selecione um arquivo de origem.")
            return
        try:
            self.sped = SpedFile(path)
            for rec in self.sped.records:
                if rec.fields[0] == "0000":
                    print("Campos do registro 0000:", rec.fields[:10])
                    break
            self.update_info_label()
            QMessageBox.information(
                self,
                "Sucesso",
                f"Arquivo carregado: {len(self.sped.records)} registros.\nTipo: {self.sped.sped_type}",
            )
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao carregar:\n{str(e)}")

    def update_info_label(self):
        if not self.sped:
            self.ui.infoLabel.setText("Nenhum arquivo carregado.")
            return
        mod_date = self.sped.get_file_mod_date().strftime("%d/%m/%Y %H:%M:%S")
        period = f"{self.sped.start_date.strftime('%d/%m/%Y') if self.sped.start_date else '?'} a {self.sped.end_date.strftime('%d/%m/%Y') if self.sped.end_date else '?'}"
        text = (
            f"<b>Tipo:</b> {self.sped.sped_type} &nbsp;|&nbsp; "
            f"<b>Empresa:</b> {self.sped.company_name} &nbsp;|&nbsp; "
            f"<b>Período:</b> {period} &nbsp;|&nbsp; "
            f"<b>Modificação:</b> {mod_date}"
        )
        self.ui.infoLabel.setText(text)

    def update_filter_indicators(self):
        """Atualiza os chips mostrando quais filtros estão ativos"""
        # Limpar layout existente (groupBox_FiltrosAtivos tem layout horizontal)
        layout = self.ui.horizontalLayout_FiltrosAtivos
        for i in reversed(range(layout.count())):
            widget = layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        active_list = []
        # Tipo movimento
        if self.ui.radioEntrada.isChecked():
            active_list.append("Mov: Entrada")
        elif self.ui.radioSaida.isChecked():
            active_list.append("Mov: Saída")
        # Data
        if self.ui.radioDataEspecifica.isChecked():
            if self.ui.checkFiltrarDataEsp.isChecked():
                data_text = self.ui.dataEspecificaEdit.text().strip()
                if data_text:
                    active_list.append(f"Data: {data_text}")
        else:  # Período
            if self.ui.checkFiltrarPeriodo.isChecked():
                start = self.ui.dataInicioEdit.text().strip()
                end = self.ui.dataFimEdit.text().strip()
                if start or end:
                    active_list.append(f"Período: {start} → {end}") 
        # Nº Doc
        if self.ui.numDocEdit.text().strip():
            active_list.append(f"Nº Doc: {self.ui.numDocEdit.text()}")
        # Modelo
        mods = []
        if self.ui.checkModelo55.isChecked():
            mods.append("55")
        if self.ui.checkModelo65.isChecked():
            mods.append("65")
        if mods:
            active_list.append(f"Modelo: {','.join(mods)}")
        # Série
        if self.ui.serieEdit.text().strip():
            active_list.append(f"Série: {self.ui.serieEdit.text()}")
        # CFOP
        if self.ui.cfopEdit.text().strip():
            active_list.append(f"CFOP: {self.ui.cfopEdit.text()}")
        # Cód. Produto
        if self.ui.codProdEdit.text().strip():
            active_list.append(f"Cód.Prod: {self.ui.codProdEdit.text()}")
        # NCM
        if self.ui.ncmEdit.text().strip():
            active_list.append(f"NCM: {self.ui.ncmEdit.text()}")

        if active_list:
            for text in active_list:
                chip = QPushButton(text)
                chip.setCheckable(True)
                chip.setChecked(True)
                chip.setStyleSheet("""
                    QPushButton {
                        background-color: #4CAF50;
                        color: white;
                        border-radius: 10px;
                        padding: 2px 8px;
                        font-size: 10pt;
                    }
                    QPushButton:checked {
                        background-color: #f44336;
                    }
                """)
                chip.clicked.connect(lambda checked, t=text: self.remove_filter_chip(t))
                layout.addWidget(chip)
        else:
            label = QLabel(
                "Nenhum filtro ativo. Todos os documentos serão considerados."
            )
            layout.addWidget(label)


    def remove_filter_chip(self, filter_text):
        if filter_text.startswith("Mov:"):
            self.ui.radioAmbos.setChecked(True)
        elif filter_text.startswith("Data:"):
            self.ui.checkFiltrarDataEsp.setChecked(False)
        elif filter_text.startswith("Período:"):
            self.ui.checkFiltrarPeriodo.setChecked(False)
        elif filter_text.startswith("Nº Doc:"):
            self.ui.numDocEdit.clear()
        elif filter_text.startswith("Modelo:"):
            self.ui.checkModelo55.setChecked(False)
            self.ui.checkModelo65.setChecked(False)
        elif filter_text.startswith("Série:"):
            self.ui.serieEdit.clear()
        elif filter_text.startswith("CFOP:"):
            self.ui.cfopEdit.clear()
        elif filter_text.startswith("Cód.Prod:"):
            self.ui.codProdEdit.clear()
        elif filter_text.startswith("NCM:"):
            self.ui.ncmEdit.clear()
        self.update_filter_indicators()

    def get_filtered_docs(self):
        if not self.sped:
            return []
        docs = []
        for doc in self.sped.docs:
            if self.doc_passes_filters(doc):
                docs.append(doc)
        return docs

    def doc_passes_filters(self, doc):
        c100_fields = self.sped.records[doc["c100"][0]].fields
        # Tipo movimento
        if self.ui.radioEntrada.isChecked() and c100_fields[1] != "0":
            return False
        if self.ui.radioSaida.isChecked() and c100_fields[1] != "1":
            return False

        # Data (opcional)
        tipo_data = "Emissão" if self.ui.radioEmissao.isChecked() else "Entrada/Saída"
        dt_idx = 9 if tipo_data == "Emissão" else 10
        dt_str = c100_fields[dt_idx] if len(c100_fields) > dt_idx else ""
        dt_doc = None
        if dt_str:
            try:
                dt_doc = datetime.strptime(dt_str, "%d%m%Y").date()
            except:
                pass

        # Data específica
        if self.ui.radioDataEspecifica.isChecked():
            if self.ui.checkFiltrarDataEsp.isChecked():
                date = self.ui.dataEspecificaEdit.date()
                if date.isValid():
                    target = date.toPython().date()
                    if dt_doc and dt_doc != target:
                        return False
        else:  # Período
            if self.ui.checkFiltrarPeriodo.isChecked():
                start_date = self.ui.dataInicioEdit.date()
                end_date = self.ui.dataFimEdit.date()
                if start_date.isValid():
                    start = start_date.toPython().date()
                    if dt_doc and dt_doc < start:
                        return False
                if end_date.isValid():
                    end = end_date.toPython().date()
                    if dt_doc and dt_doc > end:
                        return False

        # Número documento
        num_pattern = self.ui.numDocEdit.text().strip()
        if num_pattern:
            nums = self.processor.parse_comma_set(num_pattern)  # set de strings
            if nums and c100_fields[7] not in nums:
                return False

        # Modelo
        mod_filters = []
        if self.ui.checkModelo55.isChecked():
            mod_filters.append("55")
        if self.ui.checkModelo65.isChecked():
            mod_filters.append("65")
        if mod_filters and c100_fields[4] not in mod_filters:
            return False

        # Série
        serie_pattern = self.ui.serieEdit.text().strip()
        if serie_pattern:
            series = self.processor.parse_comma_set(serie_pattern)
            if series and c100_fields[6] not in series:
                return False

        # CFOP, Cód. Produto
        cfop_filter = self.processor.parse_comma_set(self.ui.cfopEdit.text())
        cod_filter = self.processor.parse_comma_set(self.ui.codProdEdit.text())
        if cfop_filter or cod_filter:
            found = False
            for idx in doc["c170"]:
                f = self.sped.records[idx].fields
                if cfop_filter and f[4] in cfop_filter:
                    found = True
                if cod_filter and f[2] in cod_filter:
                    found = True
                if (not cfop_filter or f[4] in cfop_filter) and (
                    not cod_filter or f[2] in cod_filter
                ):
                    found = True
                    break
            if not found:
                return False
        # NCM ignorado por simplicidade
        return True

    def execute_corrections(self):
        if not self.sped:
            QMessageBox.warning(self, "Aviso", "Carregue um arquivo primeiro.")
            return

        cst_filtro = self.processor.parse_comma_set(self.ui.cstFiltroEdit.text())
        cst_dest = self.ui.cstDestinoEdit.text().strip()
        pis_filtro = self.processor.parse_float_set(self.ui.pisFiltroEdit.text())
        pis_dest = (
            self.processor.to_float(self.ui.pisDestinoEdit.text())
            if self.ui.pisDestinoEdit.text()
            else None
        )
        cof_filtro = self.processor.parse_float_set(self.ui.cofinsFiltroEdit.text())
        cof_dest = (
            self.processor.to_float(self.ui.cofinsDestinoEdit.text())
            if self.ui.cofinsDestinoEdit.text()
            else None
        )

        docs = self.get_filtered_docs()
        if not docs:
            QMessageBox.information(
                self, "Info", "Nenhum documento corresponde aos filtros."
            )
            return

        modified = False
        for doc in docs:
            for idx in doc["c170"]:
                rec = self.sped.records[idx]
                changed = False
                if cst_filtro and cst_dest:
                    changed |= self.processor.apply_cst_correction(
                        rec, cst_filtro, cst_dest
                    )
                if (pis_filtro and pis_dest is not None) or (
                    cof_filtro and cof_dest is not None
                ):
                    changed |= self.processor.apply_aliquot_correction(
                        rec, pis_filtro, pis_dest, cof_filtro, cof_dest
                    )
                if changed:
                    self.processor.recalc_item_values(rec)
                    modified = True
            if modified:
                if doc["c175"]:
                    self.processor.recalc_c175_for_doc(self.sped, doc)
                if self.ui.recalcC190Check.isChecked() and doc["c190"]:
                    self.processor.recalc_c190_for_doc(self.sped, doc)

        if modified:
            self.sped.rebuild_hierarchy()
            QMessageBox.information(
                self, "Concluído", "Correções aplicadas. Lembre-se de salvar o arquivo."
            )
        else:
            QMessageBox.information(self, "Info", "Nenhum registro foi modificado.")

    def adjust_base(self):
        if not self.sped:
            QMessageBox.warning(self, "Aviso", "Carregue um arquivo primeiro.")
            return
        docs = self.get_filtered_docs()
        if not docs:
            QMessageBox.information(
                self, "Info", "Nenhum documento corresponde aos filtros."
            )
            return
        modified = False
        for doc in docs:
            for idx in doc["c170"]:
                rec = self.sped.records[idx]
                if self.processor.adjust_base_calculation(rec):
                    modified = True
            if modified and self.ui.recalcC190Check.isChecked() and doc["c190"]:
                self.processor.recalc_c190_for_doc(self.sped, doc)
        if modified:
            self.sped.rebuild_hierarchy()
            QMessageBox.information(self, "Concluído", "Base de cálculo ajustada.")
        else:
            QMessageBox.information(self, "Info", "Nenhum ajuste necessário.")

    def recalc_c190_manual(self):
        if not self.sped:
            return
        docs = self.get_filtered_docs()
        for doc in docs:
            if doc["c190"]:
                self.processor.recalc_c190_for_doc(self.sped, doc)
        self.sped.rebuild_hierarchy()
        QMessageBox.information(
            self, "Concluído", "C190 recalculado para os documentos filtrados."
        )

    def save_file(self):
        if not self.sped:
            QMessageBox.warning(self, "Aviso", "Nenhum arquivo carregado para salvar.")
            return
        path = self.ui.destEdit.text().strip()
        if not path:
            path, _ = QFileDialog.getSaveFileName(
                self, "Salvar arquivo SPED", "", "Arquivos SPED (*.txt);;Todos (*.*)"
            )
            if not path:
                return
            self.ui.destEdit.setText(path)
        try:
            self.sped.save(path)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Falha ao salvar:\n{str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
