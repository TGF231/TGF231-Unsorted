"""
main_window.py
==============
Interface gráfica (PyQt6) que orquestra os módulos SpedFile, SpedProcessor
e Database — sem dependências circulares.

Topo do grafo de dependências
------------------------------
main_window  ->  database, sped_file, sped_processor
Nenhum desses três importa main_window, logo o grafo é acíclico.

A janela possui três abas:
  1. "Processar SPED"        : entrada/saída de arquivo, cabeçalho, tipo de
                               SPED (radio), seleção e execução de
                               procedimentos com criação de campos dinâmicos.
  2. "Editor de Layouts"     : CRUD visual dos layouts (campo, nome, índice,
                               registro pai) por modelo.
  3. "Procedimentos/Funções" : editor do código Python persistido no banco.

Sistema de procedimentos
------------------------
Procedimentos são código Python (string) que define ``def executar(ctx):``.
Ao executar, recebem um ``ProcedureContext`` (ctx) que expõe:
    ctx.sped       -> SpedFile carregado
    ctx.processor  -> SpedProcessor
    ctx.db         -> Database
    ctx.call(nome, *a, **k)      -> chama função built-in OU função do banco
    ctx.add_text_field(rotulo)   -> cria QLineEdit dinâmico, retorna o widget
    ctx.add_checkbox(rotulo)     -> cria QCheckBox dinâmico, retorna o widget
    ctx.add_filter(rotulo, ops)  -> cria QComboBox dinâmico, retorna o widget
    ctx.log(texto)               -> escreve no log de execução
    ctx.show_result(texto)       -> mostra texto no painel de resultado
"""

from __future__ import annotations

import os
import traceback
from typing import Any, Callable, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QCheckBox, QComboBox, QFileDialog,
    QFormLayout, QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMainWindow, QMessageBox, QPlainTextEdit,
    QPushButton, QRadioButton, QScrollArea, QSplitter, QTabWidget,
    QTableWidget, QTableWidgetItem, QTextEdit, QVBoxLayout, QWidget,
)

from database import Database
from sped_file import SpedFile, SpedHeader
from sped_processor import SpedProcessor


# --------------------------------------------------------------------------- #
# Contexto de execução de procedimentos (API exposta ao código persistido)
# --------------------------------------------------------------------------- #
class ProcedureContext:
    """Fachada passada aos procedimentos. Concentra toda a interação com a
    GUI e com as funções chamáveis, mantendo o código persistido simples."""

    def __init__(self, window: "MainWindow") -> None:
        self._w = window
        self.sped: Optional[SpedFile] = window.sped
        self.processor: SpedProcessor = window.processor
        self.db: Database = window.db
        self.dynamic_widgets: dict[str, QWidget] = {}

    # --- chamada de funções (built-in + persistidas) --------------------- #
    def call(self, name: str, *args, **kwargs) -> Any:
        fn = self._w.resolve_function(name)
        if fn is None:
            raise NameError(f"Função não encontrada: {name!r}")
        return fn(*args, **kwargs)

    # --- criação de widgets dinâmicos ----------------------------------- #
    def add_text_field(self, rotulo: str) -> QLineEdit:
        w = QLineEdit()
        self._w.add_dynamic_row(rotulo, w)
        self.dynamic_widgets[rotulo] = w
        return w

    def add_checkbox(self, rotulo: str) -> QCheckBox:
        w = QCheckBox(rotulo)
        self._w.add_dynamic_row("", w)
        self.dynamic_widgets[rotulo] = w
        return w

    def add_filter(self, rotulo: str, opcoes: list[str]) -> QComboBox:
        w = QComboBox()
        w.addItems([str(o) for o in opcoes])
        self._w.add_dynamic_row(rotulo, w)
        self.dynamic_widgets[rotulo] = w
        return w

    def add_button(self, rotulo: str, callback) -> QPushButton:
        """Cria um botão dinâmico ligado a um callback Python.

        Permite procedimentos interativos: os campos/filtros são criados na
        execução e o botão dispara a ação lendo os valores atuais deles."""
        w = QPushButton(rotulo)
        w.clicked.connect(lambda: self._w.safe_run_callback(rotulo, callback))
        self._w.add_dynamic_row("", w)
        self.dynamic_widgets[rotulo] = w
        return w

    # --- saída ---------------------------------------------------------- #
    def get_output_path(self) -> str:
        """Caminho do arquivo de saída digitado na aba 'Processar SPED'."""
        return self._w.out_path.text().strip().strip('"')

    def save_output(self) -> bool:
        """Salva o SPED no caminho de saída (ISO-8859-1). Retorna False se
        o caminho não estiver definido."""
        path = self.get_output_path()
        if not path or self.sped is None:
            return False
        self.sped.save(path)
        return True

    # --- saída ---------------------------------------------------------- #
    def log(self, texto: str) -> None:
        self._w.append_log(str(texto))

    def show_result(self, texto: str) -> None:
        self._w.set_result(str(texto))


# --------------------------------------------------------------------------- #
# Janela principal
# --------------------------------------------------------------------------- #
class MainWindow(QMainWindow):
    def __init__(self, db: Optional[Database] = None) -> None:
        super().__init__()
        self.setWindowTitle("SPED MVP — EFD ICMS/IPI e EFD Contribuições")
        self.resize(1100, 760)

        # Módulos (injeção simples; nenhum deles conhece esta janela).
        self.db = db or Database()
        self.processor = SpedProcessor()
        self.sped: Optional[SpedFile] = None

        tabs = QTabWidget()
        tabs.addTab(self._build_process_tab(), "Processar SPED")
        tabs.addTab(self._build_layout_tab(), "Editor de Layouts")
        tabs.addTab(self._build_code_tab(), "Procedimentos / Funções")
        self.setCentralWidget(tabs)

        self._refresh_procedure_list()
        self._reload_layout_model()

    # =================================================================== #
    # ABA 1 — Processar SPED
    # =================================================================== #
    def _build_process_tab(self) -> QWidget:
        root = QWidget()
        outer = QVBoxLayout(root)

        # ---- Entrada de arquivo ---------------------------------------- #
        gb_in = QGroupBox("Arquivo de entrada")
        in_lay = QVBoxLayout(gb_in)
        row1 = QHBoxLayout()
        self.in_path = QLineEdit()
        self.in_path.setPlaceholderText("Cole o caminho do arquivo SPED aqui…")
        btn_browse_in = QPushButton("Selecionar…")
        btn_browse_in.clicked.connect(self._browse_input)
        btn_load = QPushButton("Carregar Dados")
        btn_load.clicked.connect(self._load_data)
        row1.addWidget(self.in_path, 1)
        row1.addWidget(btn_browse_in)
        row1.addWidget(btn_load)
        in_lay.addLayout(row1)

        # Radio buttons de TIPO de SPED (não confundir com modelo do documento)
        row2 = QHBoxLayout()
        row2.addWidget(QLabel("Tipo de SPED:"))
        self.rb_icms = QRadioButton("EFD ICMS/IPI")
        self.rb_contrib = QRadioButton("EFD Contribuições")
        self.rb_group = QButtonGroup(self)
        self.rb_group.addButton(self.rb_icms)
        self.rb_group.addButton(self.rb_contrib)
        self.rb_icms.setChecked(True)
        self.rb_icms.toggled.connect(self._on_model_radio_changed)
        row2.addWidget(self.rb_icms)
        row2.addWidget(self.rb_contrib)
        row2.addStretch(1)
        in_lay.addLayout(row2)
        outer.addWidget(gb_in)

        # ---- Cabeçalho parseado ---------------------------------------- #
        gb_head = QGroupBox("Cabeçalho (registro 0000) e resumo")
        head_lay = QFormLayout(gb_head)
        self.lbl_total = QLabel("—")
        self.lbl_tipo = QLabel("—")
        self.lbl_empresa = QLabel("—")
        self.lbl_versao = QLabel("—")
        self.lbl_dt_ini = QLabel("—")
        self.lbl_dt_fim = QLabel("—")
        self.lbl_dt_mod = QLabel("—")
        head_lay.addRow("Total de registros:", self.lbl_total)
        head_lay.addRow("Tipo identificado:", self.lbl_tipo)
        head_lay.addRow("Empresa:", self.lbl_empresa)
        head_lay.addRow("Versão do layout:", self.lbl_versao)
        head_lay.addRow("Data de início:", self.lbl_dt_ini)
        head_lay.addRow("Data de fim:", self.lbl_dt_fim)
        head_lay.addRow("Data de modificação:", self.lbl_dt_mod)
        outer.addWidget(gb_head)

        # ---- Saída ----------------------------------------------------- #
        gb_out = QGroupBox("Arquivo de saída")
        out_lay = QVBoxLayout(gb_out)
        row_out = QHBoxLayout()
        self.out_path = QLineEdit()
        self.out_path.setPlaceholderText("Caminho do arquivo de destino…")
        btn_browse_out = QPushButton("Selecionar…")
        btn_browse_out.clicked.connect(self._browse_output)
        row_out.addWidget(self.out_path, 1)
        row_out.addWidget(btn_browse_out)
        out_lay.addLayout(row_out)
        self.lbl_out_header = QLabel("Cabeçalho: —")
        self.lbl_out_header.setWordWrap(True)
        out_lay.addWidget(self.lbl_out_header)
        outer.addWidget(gb_out)

        # ---- Procedimentos + execução ---------------------------------- #
        gb_proc = QGroupBox("Procedimentos")
        proc_lay = QVBoxLayout(gb_proc)
        row_proc = QHBoxLayout()
        self.cmb_proc = QComboBox()
        btn_exec = QPushButton("Executar")
        btn_exec.clicked.connect(self._run_procedure)
        row_proc.addWidget(QLabel("Procedimento:"))
        row_proc.addWidget(self.cmb_proc, 1)
        row_proc.addWidget(btn_exec)
        proc_lay.addLayout(row_proc)

        # Área de campos dinâmicos (preenchida pelos procedimentos)
        self.dynamic_box = QGroupBox("Campos dinâmicos do procedimento")
        self.dynamic_form = QFormLayout(self.dynamic_box)
        proc_lay.addWidget(self.dynamic_box)
        outer.addWidget(gb_proc)

        # ---- Log + resultado ------------------------------------------- #
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.txt_log = QPlainTextEdit()
        self.txt_log.setReadOnly(True)
        self.txt_log.setPlaceholderText("Log de execução…")
        self.txt_result = QPlainTextEdit()
        self.txt_result.setReadOnly(True)
        self.txt_result.setPlaceholderText("Resultado do procedimento…")
        for w, title in ((self.txt_log, "Log"), (self.txt_result, "Resultado")):
            box = QGroupBox(title)
            bl = QVBoxLayout(box)
            bl.addWidget(w)
            splitter.addWidget(box)
        outer.addWidget(splitter, 1)

        return root

    # =================================================================== #
    # ABA 2 — Editor de Layouts
    # =================================================================== #
    def _build_layout_tab(self) -> QWidget:
        root = QWidget()
        lay = QVBoxLayout(root)

        top = QHBoxLayout()
        top.addWidget(QLabel("Modelo:"))
        self.cmb_layout_model = QComboBox()
        self.cmb_layout_model.addItems(["EFD ICMS/IPI", "EFD Contribuições"])
        self.cmb_layout_model.currentIndexChanged.connect(self._reload_layout_model)
        top.addWidget(self.cmb_layout_model)

        top.addWidget(QLabel("Registro:"))
        self.cmb_layout_register = QComboBox()
        self.cmb_layout_register.currentIndexChanged.connect(self._reload_layout_table)
        top.addWidget(self.cmb_layout_register, 1)

        self.ed_new_register = QLineEdit()
        self.ed_new_register.setPlaceholderText("Novo registro (ex.: C500)")
        btn_add_reg = QPushButton("Criar registro")
        btn_add_reg.clicked.connect(self._add_register)
        top.addWidget(self.ed_new_register)
        top.addWidget(btn_add_reg)
        lay.addLayout(top)

        self.tbl_layout = QTableWidget(0, 4)
        self.tbl_layout.setHorizontalHeaderLabels(
            ["Nº campo", "Nome do campo", "Índice no arquivo", "Registro pai"])
        self.tbl_layout.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        lay.addWidget(self.tbl_layout, 1)

        btns = QHBoxLayout()
        btn_add_row = QPushButton("Adicionar campo")
        btn_add_row.clicked.connect(self._add_layout_row)
        btn_del_row = QPushButton("Remover campo selecionado")
        btn_del_row.clicked.connect(self._del_layout_row)
        btn_save = QPushButton("Salvar layout")
        btn_save.clicked.connect(self._save_layout)
        btns.addWidget(btn_add_row)
        btns.addWidget(btn_del_row)
        btns.addStretch(1)
        btns.addWidget(btn_save)
        lay.addLayout(btns)
        return root

    # =================================================================== #
    # ABA 3 — Procedimentos / Funções
    # =================================================================== #
    def _build_code_tab(self) -> QWidget:
        root = QWidget()
        outer = QHBoxLayout(root)

        # Lista lateral
        side = QVBoxLayout()
        side.addWidget(QLabel("Procedimentos"))
        self.lst_proc = QListWidget()
        self.lst_proc.itemClicked.connect(self._load_procedure_into_editor)
        side.addWidget(self.lst_proc, 1)
        side.addWidget(QLabel("Funções"))
        self.lst_fn = QListWidget()
        self.lst_fn.itemClicked.connect(self._load_function_into_editor)
        side.addWidget(self.lst_fn, 1)
        # Built-ins (somente leitura, informativo)
        side.addWidget(QLabel("Funções compiladas (built-in)"))
        self.lst_builtin = QListWidget()
        for name in sorted(self.processor.get_builtins()):
            self.lst_builtin.addItem(name)
        side.addWidget(self.lst_builtin, 1)
        side_w = QWidget()
        side_w.setLayout(side)
        side_w.setMaximumWidth(300)
        outer.addWidget(side_w)

        # Editor
        editor = QVBoxLayout()
        form = QFormLayout()
        self.ed_code_name = QLineEdit()
        self.ed_code_model = QComboBox()
        self.ed_code_model.addItems(["both", "icms_ipi", "contribuicoes"])
        self.ed_code_desc = QLineEdit()
        form.addRow("Nome:", self.ed_code_name)
        form.addRow("Modelo (proc.):", self.ed_code_model)
        form.addRow("Descrição:", self.ed_code_desc)
        editor.addLayout(form)

        self.ed_code = QPlainTextEdit()
        self.ed_code.setFont(QFont("Monospace", 10))
        self.ed_code.setPlaceholderText(
            "Procedimento: def executar(ctx): ...\n"
            "Função:       def minha_func(sped): ...")
        editor.addWidget(self.ed_code, 1)

        btns = QHBoxLayout()
        btn_save_proc = QPushButton("Salvar como procedimento")
        btn_save_proc.clicked.connect(self._save_procedure_from_editor)
        btn_save_fn = QPushButton("Salvar como função")
        btn_save_fn.clicked.connect(self._save_function_from_editor)
        btn_del = QPushButton("Excluir (proc./func.)")
        btn_del.clicked.connect(self._delete_code_item)
        btns.addWidget(btn_save_proc)
        btns.addWidget(btn_save_fn)
        btns.addStretch(1)
        btns.addWidget(btn_del)
        editor.addLayout(btns)

        ew = QWidget()
        ew.setLayout(editor)
        outer.addWidget(ew, 1)
        self._refresh_code_lists()
        return root

    # =================================================================== #
    # Helpers de modelo / radio
    # =================================================================== #
    def current_type(self) -> str:
        return "contribuicoes" if self.rb_contrib.isChecked() else "icms_ipi"

    def _on_model_radio_changed(self) -> None:
        # Atualiza a lista de procedimentos pertinentes ao modelo escolhido.
        self._refresh_procedure_list()

    # =================================================================== #
    # Entrada / saída de arquivo
    # =================================================================== #
    def _browse_input(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Selecionar arquivo SPED", "",
            "Arquivos SPED (*.txt);;Todos (*.*)")
        if path:
            self.in_path.setText(path)

    def _browse_output(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Arquivo de saída", "", "Arquivos SPED (*.txt);;Todos (*.*)")
        if path:
            self.out_path.setText(path)
            self._update_output_header()

    def _load_data(self) -> None:
        path = self.in_path.text().strip().strip('"')
        if not path:
            QMessageBox.warning(self, "Atenção", "Informe o caminho do arquivo.")
            return
        try:
            sped = SpedFile(layout_provider=self.db)
            sped.load(path)
        except FileNotFoundError as exc:
            QMessageBox.critical(self, "Erro", str(exc))
            return
        except Exception as exc:  # robustez de encoding/leitura
            QMessageBox.critical(self, "Erro ao carregar",
                                 f"{type(exc).__name__}: {exc}")
            return

        self.sped = sped
        # Sincroniza os radio buttons com o tipo detectado.
        if sped.sped_type == "contribuicoes":
            self.rb_contrib.setChecked(True)
        else:
            self.rb_icms.setChecked(True)

        h: SpedHeader = sped.header
        self.lbl_total.setText(str(sped.total_records))
        self.lbl_tipo.setText(sped.type_label())
        self.lbl_empresa.setText(h.empresa or "—")
        self.lbl_versao.setText(h.versao_layout or "—")
        self.lbl_dt_ini.setText(SpedHeader.fmt_data(h.data_inicio) or "—")
        self.lbl_dt_fim.setText(SpedHeader.fmt_data(h.data_fim) or "—")
        self.lbl_dt_mod.setText(h.data_modificacao or "—")
        self._update_output_header()
        self._refresh_procedure_list()
        self.append_log(f"Arquivo carregado: {os.path.basename(path)} "
                        f"({sped.total_records} registros, {sped.type_label()}).")

    def _update_output_header(self) -> None:
        if not self.sped:
            return
        h = self.sped.header
        self.lbl_out_header.setText(
            f"Cabeçalho: {h.empresa} | versão {h.versao_layout} | "
            f"{SpedHeader.fmt_data(h.data_inicio)} a "
            f"{SpedHeader.fmt_data(h.data_fim)} | "
            f"mod.: {h.data_modificacao}")

    # =================================================================== #
    # Campos dinâmicos / log / resultado
    # =================================================================== #
    def _clear_dynamic(self) -> None:
        while self.dynamic_form.rowCount():
            self.dynamic_form.removeRow(0)

    def add_dynamic_row(self, rotulo: str, widget: QWidget) -> None:
        if rotulo:
            self.dynamic_form.addRow(rotulo, widget)
        else:
            self.dynamic_form.addRow(widget)

    def safe_run_callback(self, nome: str, callback) -> None:
        """Executa o callback de um botão dinâmico com tratamento de erro."""
        import traceback as _tb
        try:
            callback()
        except Exception:
            tb = _tb.format_exc(limit=3)
            self.append_log(f"ERRO no botao '{nome}':\n" + tb)
            QMessageBox.critical(self, "Erro na acao", tb)

    def append_log(self, texto: str) -> None:
        self.txt_log.appendPlainText(texto)

    def set_result(self, texto: str) -> None:
        self.txt_result.setPlainText(texto)

    # =================================================================== #
    # Resolução e execução de procedimentos
    # =================================================================== #
    def resolve_function(self, name: str) -> Optional[Callable[..., Any]]:
        """Procura uma função built-in; se não houver, compila uma função
        persistida no banco e a retorna."""
        builtins_map = self.processor.get_builtins()
        if name in builtins_map:
            return builtins_map[name]
        row = self.db.get_function(name)
        if row is None:
            return None
        ns: dict[str, Any] = {}
        try:
            exec(compile(row["code"], f"<func:{name}>", "exec"), ns, ns)
        except Exception as exc:
            self.append_log(f"Erro ao compilar função {name!r}: {exc}")
            return None
        fn = ns.get(name)
        return fn if callable(fn) else None

    def _refresh_procedure_list(self) -> None:
        self.cmb_proc.clear()
        for p in self.db.list_procedures(self.current_type()):
            self.cmb_proc.addItem(p["name"])

    def _run_procedure(self) -> None:
        if not self.sped:
            QMessageBox.warning(self, "Atenção",
                                "Carregue um arquivo SPED antes de executar.")
            return
        name = self.cmb_proc.currentText()
        if not name:
            QMessageBox.warning(self, "Atenção", "Selecione um procedimento.")
            return
        row = self.db.get_procedure(name)
        if row is None:
            QMessageBox.critical(self, "Erro", "Procedimento não encontrado.")
            return

        self._clear_dynamic()
        self.set_result("")
        self.append_log(f"--- Executando procedimento: {name} ---")

        ctx = ProcedureContext(self)
        ns: dict[str, Any] = {}
        try:
            exec(compile(row["code"], f"<proc:{name}>", "exec"), ns, ns)
            executar = ns.get("executar")
            if not callable(executar):
                raise ValueError("O procedimento deve definir 'def executar(ctx):'.")
            executar(ctx)
            self.append_log(f"--- Concluído: {name} ---")
        except Exception:
            tb = traceback.format_exc(limit=3)
            self.append_log("ERRO no procedimento:\n" + tb)
            QMessageBox.critical(self, "Erro no procedimento", tb)

    # =================================================================== #
    # Editor de layouts — handlers
    # =================================================================== #
    def _layout_type_code(self) -> str:
        return ("contribuicoes" if self.cmb_layout_model.currentIndex() == 1
                else "icms_ipi")

    def _reload_layout_model(self) -> None:
        self.cmb_layout_register.blockSignals(True)
        self.cmb_layout_register.clear()
        for reg in self.db.get_registers(self._layout_type_code()):
            self.cmb_layout_register.addItem(reg)
        self.cmb_layout_register.blockSignals(False)
        self._reload_layout_table()

    def _reload_layout_table(self) -> None:
        stype = self._layout_type_code()
        reg = self.cmb_layout_register.currentText()
        self.tbl_layout.setRowCount(0)
        if not reg:
            return
        for r in self.db.get_layout(stype, reg):
            self._append_table_row(
                r["field_number"], r["field_name"], r["field_index"],
                r["parent_register"] or "")

    def _append_table_row(self, fnum, fname, fidx, parent) -> None:
        row = self.tbl_layout.rowCount()
        self.tbl_layout.insertRow(row)
        self.tbl_layout.setItem(row, 0, QTableWidgetItem(str(fnum)))
        self.tbl_layout.setItem(row, 1, QTableWidgetItem(str(fname)))
        self.tbl_layout.setItem(row, 2, QTableWidgetItem(str(fidx)))
        self.tbl_layout.setItem(row, 3, QTableWidgetItem(str(parent)))

    def _add_layout_row(self) -> None:
        next_num = self.tbl_layout.rowCount() + 1
        self._append_table_row(next_num, "", next_num, "")

    def _del_layout_row(self) -> None:
        r = self.tbl_layout.currentRow()
        if r >= 0:
            self.tbl_layout.removeRow(r)

    def _add_register(self) -> None:
        reg = self.ed_new_register.text().strip().upper()
        if not reg:
            return
        stype = self._layout_type_code()
        # Cria um campo REG inicial para materializar o registro.
        self.db.upsert_field(stype, reg, 1, "REG", 1, None)
        self.ed_new_register.clear()
        self._reload_layout_model()
        idx = self.cmb_layout_register.findText(reg)
        if idx >= 0:
            self.cmb_layout_register.setCurrentIndex(idx)

    def _save_layout(self) -> None:
        stype = self._layout_type_code()
        reg = self.cmb_layout_register.currentText()
        if not reg:
            return
        # Estratégia simples: regravar o registro inteiro a partir da tabela.
        self.db.delete_register(stype, reg)
        ok = 0
        for r in range(self.tbl_layout.rowCount()):
            try:
                fnum = int(self.tbl_layout.item(r, 0).text())
                fname = self.tbl_layout.item(r, 1).text().strip()
                fidx = int(self.tbl_layout.item(r, 2).text())
                parent = self.tbl_layout.item(r, 3).text().strip() or None
            except (AttributeError, ValueError):
                continue
            if not fname:
                continue
            self.db.upsert_field(stype, reg, fnum, fname, fidx, parent)
            ok += 1
        QMessageBox.information(self, "Layout salvo",
                                f"{ok} campo(s) gravado(s) em {reg} ({stype}).")

    # =================================================================== #
    # Editor de procedimentos/funções — handlers
    # =================================================================== #
    def _refresh_code_lists(self) -> None:
        self.lst_proc.clear()
        for p in self.db.list_procedures():
            QListWidgetItem(p["name"], self.lst_proc)
        self.lst_fn.clear()
        for f in self.db.list_functions():
            QListWidgetItem(f["name"], self.lst_fn)

    def _load_procedure_into_editor(self, item: QListWidgetItem) -> None:
        row = self.db.get_procedure(item.text())
        if row:
            self.ed_code_name.setText(row["name"])
            self.ed_code_desc.setText(row["description"] or "")
            i = self.ed_code_model.findText(row["sped_type"])
            self.ed_code_model.setCurrentIndex(max(i, 0))
            self.ed_code.setPlainText(row["code"])

    def _load_function_into_editor(self, item: QListWidgetItem) -> None:
        row = self.db.get_function(item.text())
        if row:
            self.ed_code_name.setText(row["name"])
            self.ed_code_desc.setText(row["description"] or "")
            self.ed_code.setPlainText(row["code"])

    def _save_procedure_from_editor(self) -> None:
        name = self.ed_code_name.text().strip()
        code = self.ed_code.toPlainText()
        if not name or not code.strip():
            QMessageBox.warning(self, "Atenção", "Informe nome e código.")
            return
        if "def executar(" not in code:
            QMessageBox.warning(
                self, "Atenção",
                "Um procedimento deve definir 'def executar(ctx):'.")
            return
        self.db.save_procedure(name, code, self.ed_code_model.currentText(),
                               self.ed_code_desc.text().strip())
        self._refresh_code_lists()
        self._refresh_procedure_list()
        QMessageBox.information(self, "OK", f"Procedimento '{name}' salvo.")

    def _save_function_from_editor(self) -> None:
        name = self.ed_code_name.text().strip()
        code = self.ed_code.toPlainText()
        if not name or not code.strip():
            QMessageBox.warning(self, "Atenção", "Informe nome e código.")
            return
        if f"def {name}(" not in code:
            QMessageBox.warning(
                self, "Atenção",
                f"A função deve definir 'def {name}(...):' (mesmo nome).")
            return
        self.db.save_function(name, code, self.ed_code_desc.text().strip())
        self._refresh_code_lists()
        QMessageBox.information(self, "OK", f"Função '{name}' salva.")

    def _delete_code_item(self) -> None:
        name = self.ed_code_name.text().strip()
        if not name:
            return
        if QMessageBox.question(
                self, "Confirmar",
                f"Excluir '{name}' (procedimento e/ou função com este nome)?"
        ) != QMessageBox.StandardButton.Yes:
            return
        self.db.delete_procedure(name)
        self.db.delete_function(name)
        self._refresh_code_lists()
        self._refresh_procedure_list()

    # =================================================================== #
    def closeEvent(self, event) -> None:  # noqa: N802 (assinatura Qt)
        try:
            self.db.close()
        finally:
            super().closeEvent(event)
