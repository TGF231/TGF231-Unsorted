#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerador de script SQL (Firebird 2.5) com interface PySide6.
Suporta: csv, xls, xlsx
Comentários em Português-BR.
"""

import sys
import os
import math
import tempfile
from pathlib import Path
from functools import partial
import concurrent.futures
import multiprocessing
import re
from datetime import datetime
import pandas as pd
from PySide6 import QtCore, QtWidgets

# ---------------------------
# Helpers para formatação SQL
# ---------------------------

def _sql_escape_string(s: str) -> str:
    """Escapa aspas simples para SQL (duplica as aspas)."""
    return s.replace("'", "''")


def _format_value(val):
    """Formata valor Python/pandas para literal SQL Firebird, com tratamento pt-BR."""
    if pd.isna(val):
        return "NULL"

    # pandas Timestamp
    if isinstance(val, (pd.Timestamp,)):
        return f"'{val.strftime('%Y-%m-%d')}'"

    # bool
    if isinstance(val, bool):
        return "1" if val else "0"

    # números nativos
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return str(val)

    # --- strings (tratar número e data em formato texto) ---
    s = str(val).strip()
    if not s:
        return "NULL"

    # 1️⃣ Converter decimal com vírgula (formato pt-BR)
    if re.fullmatch(r"-?\d+,\d+", s):
        s = s.replace(",", ".")
        return s  # retorna como número sem aspas

    # 2️⃣ Converter inteiro armazenado como string
    if re.fullmatch(r"-?\d+", s):
        return s

    # 3️⃣ Converter data formato brasileiro (dd/mm/yyyy)
    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d"):
        try:
            d = datetime.strptime(s, fmt)
            return f"'{d.strftime('%Y-%m-%d')}'"
        except ValueError:
            pass

    # 4️⃣ Caso contrário, é string normal
    s = _sql_escape_string(s)
    return f"'{s}'"


def _quote_column(col: str) -> str:
    """Coloca aspas duplas no nome da coluna (evita problema com espaços)."""
    # Se já vier com aspas, remove e reaplica
    col = col.strip()
    if col.startswith('"') and col.endswith('"'):
        return col
    return f'"{col}"'


# ---------------------------
# Funções que serão executadas em paralelo (devem ficar no nível do módulo)
# ---------------------------


def build_insert_row(args):
    """Constrói instrução INSERT para cada linha.
    args = (index, columns, row_values, table_name)
    Retorna (index, statement)
    """
    index, columns, values, table = args
    cols_quoted = ", ".join(_quote_column(c) for c in columns)
    vals_fmt = ", ".join(_format_value(v) for v in values)
    stmt = f"INSERT INTO {table} ({cols_quoted}) VALUES ({vals_fmt});"
    return (index, stmt)


def build_update_row(args):
    """Constrói instrução UPDATE por linha usando primary_key.
    args = (index, columns, values, table, pk_column)
    Gera: UPDATE table SET colunaA = valorA, colunaB = valorB WHERE "colunapk" = valorpk;
    """
    index, columns, values, table, pk = args
    # localizar posição da pk na colunas
    try:
        pk_idx = columns.index(pk)
    except ValueError:
        raise ValueError("Coluna primaria não encontrada.")
    set_parts = []
    for i, col in enumerate(columns):
        if i == pk_idx:
            continue
        set_parts.append(f"{_quote_column(col)} = {_format_value(values[i])}")
    where_val = _format_value(values[pk_idx])
    stmt = f'UPDATE {table} SET {", ".join(set_parts)} WHERE {_quote_column(pk)} = {where_val};'
    return (index, stmt)


def build_upsert_row(args):
    """Constrói instrução UPDATE OR INSERT ... MATCHING (colunapk) por linha.
    args = (index, columns, values, table, pk_column)
    Gera: UPDATE OR INSERT INTO table (colunas) VALUES (valores) MATCHING ("colunapk");
    """
    index, columns, values, table, pk = args
    cols_quoted = ", ".join(_quote_column(c) for c in columns)
    vals_fmt = ", ".join(_format_value(v) for v in values)
    stmt = f"UPDATE OR INSERT INTO {table} ({cols_quoted}) VALUES ({vals_fmt}) MATCHING ({_quote_column(pk)});"
    return (index, stmt)


# ---------------------------
# Função principal de geração
# ---------------------------


def generate_script(
    df: pd.DataFrame,
    table_name: str,
    mode: str,
    pk_column: str = None,
    max_workers=None,
):
    """Gera lista de SQL statements mantendo a ordem original do DataFrame.
    mode: 'insert' | 'update' | 'upsert'
    Retorna lista de strings (ordenadas).
    """
    if df is None or df.empty:
        return []

    columns = list(df.columns.astype(str))
    rows = list(df.itertuples(index=False, name=None))  # tuples de valores na ordem
    total = len(rows)

    if max_workers is None:
        max_workers = multiprocessing.cpu_count() or 1

    # Monta argumentos para map
    args_iter = []
    if mode == "insert":
        builder = build_insert_row
        for idx, values in enumerate(rows):
            args_iter.append((idx, columns, values, table_name))
    elif mode == "update":
        if not pk_column:
            raise ValueError("Coluna de chave primária obrigatória para modo update.")
        builder = build_update_row
        for idx, values in enumerate(rows):
            args_iter.append((idx, columns, values, table_name, pk_column))
    elif mode == "upsert":
        if not pk_column:
            raise ValueError("Coluna de chave primária obrigatória para modo upsert.")
        builder = build_upsert_row
        for idx, values in enumerate(rows):
            args_iter.append((idx, columns, values, table_name, pk_column))
    else:
        raise ValueError("ERRO DE SISTEMA - Modo desconhecido")

    # Processa em paralelo e mantém índice de registros ordenado
    results = [None] * total

    # Usamos ThreadPoolExecutor (evita MemoryError no Windows/PySide)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as exe:
        # map retornará na ordem de entrega das threads, porém retornamos (idx, stmt) para garantir posição ordenada pelas linhas da tabela
        futures = [exe.submit(builder, a) for a in args_iter]
        for fut in concurrent.futures.as_completed(futures):
            idx, stmt = fut.result()
            results[idx] = stmt

    return results


# ---------------------------
# GUI: PySide6
# ---------------------------


class WorkerThread(QtCore.QThread):
    """Thread que chama generate_script para não travar UI."""

    finished = QtCore.Signal(list)
    error = QtCore.Signal(str)

    def __init__(self, df, table_name, mode, pk_column, max_workers):
        super().__init__()
        self.df = df
        self.table_name = table_name
        self.mode = mode
        self.pk_column = pk_column
        self.max_workers = max_workers

    def run(self):
        try:
            stmts = generate_script(
                self.df, self.table_name, self.mode, self.pk_column, self.max_workers
            )
            self.finished.emit(stmts)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gerador de Script FB 2.5")
        self.resize(720, 240)
        w = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(w)

        # File selection
        file_layout = QtWidgets.QHBoxLayout()
        self.file_path = QtWidgets.QLineEdit()
        self.file_path.setReadOnly(True)
        btn_browse = QtWidgets.QPushButton("Entrada (csv, xls, xlsx)")
        btn_browse.clicked.connect(self.choose_input_file)
        file_layout.addWidget(self.file_path)
        file_layout.addWidget(btn_browse)
        layout.addLayout(file_layout)

        # Table name
        t_layout = QtWidgets.QHBoxLayout()
        t_layout.addWidget(QtWidgets.QLabel("Nome da tabela:"))
        self.table_name_edit = QtWidgets.QLineEdit()
        t_layout.addWidget(self.table_name_edit)
        layout.addLayout(t_layout)

        # Mode selection + primary key selection
        mode_layout = QtWidgets.QHBoxLayout()
        mode_layout.addWidget(QtWidgets.QLabel("Função:"))

        self.mode_combo = QtWidgets.QComboBox()
        self.mode_combo.addItems(["INSERT", "UPDATE", "UPDATE OR INSERT (MATCHING_ID)"])
        self.mode_combo.currentIndexChanged.connect(self.mode_changed)
        mode_layout.addWidget(self.mode_combo)

        # Label + combo de chave primária (aparecem apenas para UPDATE e UPSERT)
        self.pk_label = QtWidgets.QLabel("Chave Primária:")
        self.pk_combo = QtWidgets.QComboBox()
        self.pk_label.setVisible(False)
        self.pk_combo.setVisible(False)

        mode_layout.addWidget(self.pk_label)
        mode_layout.addWidget(self.pk_combo)

        layout.addLayout(mode_layout)

        # Save path
        save_layout = QtWidgets.QHBoxLayout()
        self.save_path = QtWidgets.QLineEdit()
        self.save_path.setReadOnly(True)
        btn_save = QtWidgets.QPushButton("Saída (sql)")
        btn_save.clicked.connect(self.choose_output_file)
        save_layout.addWidget(self.save_path)
        save_layout.addWidget(btn_save)
        layout.addLayout(save_layout)

        # Execute + progress
        control_layout = QtWidgets.QHBoxLayout()
        self.execute_btn = QtWidgets.QPushButton("Executar")
        self.execute_btn.clicked.connect(self.execute)
        self.progress = QtWidgets.QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        control_layout.addWidget(self.execute_btn)
        control_layout.addWidget(self.progress)
        layout.addLayout(control_layout)

        # Status
        self.status_label = QtWidgets.QLabel("")
        layout.addWidget(self.status_label)

        self.setCentralWidget(w)
        self.df = None  # DataFrame carregado

    def choose_input_file(self):
        fname, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Selecione o arquivo", "", "Tabelas (*.csv *.xls *.xlsx);;Todos os arquivos (*)"
        )
        if not fname:
            return
        self.file_path.setText(fname)
        # tenta ler com pandas
        try:
            ext = Path(fname).suffix.lower()
            if ext in [".xls", ".xlsx"]:
                # read excel
                df = pd.read_excel(fname, dtype=object)
            else:
                # assume csv: tentar autodetect separator
                df = pd.read_csv(fname, dtype=object, sep=';', engine='python') # type: ignore
        except Exception as e:
            QtWidgets.QMessageBox.critical(
                self, "Erro ao ler arquivo", f"Não foi possível ler o arquivo:\n{e}"
            )
            return
        # normaliza colunas para string
        df.columns = df.columns.map(lambda c: str(c).strip())
        self.df = df
        # popula pk_combo
        self.pk_combo.clear()
        self.pk_combo.addItems(list(self.df.columns))
        # mostra pk combo se necessário
        self.mode_changed()
        self.status_label.setText(
            f"Arquivo carregado: {len(df)} Linhas, {len(df.columns)} Colunas"
        )

    def choose_output_file(self):
        fname, _ = QtWidgets.QFileDialog.getSaveFileName(
            self, "Salvar arquivo .sql como", "script.sql", "Arquivo SQL (*.sql);;Todos os arquivos (*)"
        )
        if not fname:
            return
        # assegura extensão .sql
        if not fname.lower().endswith(".sql"):
            fname += ".sql"
        self.save_path.setText(fname)

    def mode_changed(self):
        idx = self.mode_combo.currentIndex()
        show_pk = idx in (1, 2)  # 1 = UPDATE, 2 = UPSERT
        self.pk_label.setVisible(show_pk)
        self.pk_combo.setVisible(show_pk)

    def execute(self):
        # validações
        if self.df is None:
            QtWidgets.QMessageBox.warning(
                self, "Aviso", "Selecione primeiro o arquivo de entrada."
            )
            return
        table = self.table_name_edit.text().strip()
        if not table:
            QtWidgets.QMessageBox.warning(
                self, "Aviso", "Digite o nome da tabela."
            )
            return
        out = self.save_path.text().strip()
        if not out:
            QtWidgets.QMessageBox.warning(
                self, "Aviso", "Selecione o caminho para salvar o .sql resultante."
            )
            return
        mode_idx = self.mode_combo.currentIndex()
        selected_text = self.mode_combo.currentText().upper()
        if "INSERT" in selected_text and "UPDATE" not in selected_text:
            mode = "insert"
        elif selected_text.startswith("UPDATE"):
            mode = "update"
        elif "UPDATE OR INSERT (MATCHING_ID)" in selected_text:
            mode = "upsert"
        else:
            raise ValueError("ERRO DE SISTEMA - Modo desconhecido")

        # desabilita UI
        self.execute_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.status_label.setText("Processando...")

        # Thread worker
        max_workers = multiprocessing.cpu_count() or 1
        pk = self.pk_combo.currentText().strip() if self.pk_combo.isVisible() else None

        self.worker = WorkerThread(self.df, table, mode, pk, max_workers)
        self.worker.finished.connect(lambda stmts: self.on_generation_finished(stmts, out))
        self.worker.error.connect(self.on_generation_error)
        self.worker.start()

    def on_generation_error(self, msg):
        self.progress.setVisible(False)
        self.execute_btn.setEnabled(True)
        QtWidgets.QMessageBox.critical(self, "Erro", msg)
        self.status_label.setText("Erro durante geração.")
        # encerra thread
        if hasattr(self, "worker") and self.worker:
            self.worker.quit()
            self.worker.wait()
            self.worker = None

    def on_generation_finished(self, stmts: list, out_path: str):
        try:
            with open(out_path, "w", encoding="windows-1252", errors="replace") as f:
                for s in stmts:
                    f.write(s + "\n")
            self.status_label.setText(
                f"Concluído. {len(stmts)} resultados salvos em {out_path}"
            )
            QtWidgets.QMessageBox.information(
                self, "Concluído", f"Arquivo salvo em:\n{out_path}"
            )
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Erro ao salvar", str(e))
            self.status_label.setText("Erro ao salvar arquivo.")
        finally:
            self.progress.setVisible(False)
            self.execute_btn.setEnabled(True)
            # encerra thread
            if hasattr(self, "worker") and self.worker:
                self.worker.quit()
                self.worker.wait()
                self.worker = None


# ---------------------------
# Entry point
# ---------------------------


def main():
    app = QtWidgets.QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
