"""Workers em QThread — processamento pesado fora da thread da UI.

PyQt6 congela a interface se você carregar/transformar arquivos grandes na thread
principal. Loaders e migração rodam aqui e emitem sinais com o resultado.
"""

from __future__ import annotations

import pandas as pd
from PyQt6.QtCore import QThread, pyqtSignal

from ..io.loaders import load_table
from ..mapping.model import Layout
from ..pipeline.runner import MigrationResult, run_migration


class LoadWorker(QThread):
    done = pyqtSignal(object)        # emite pd.DataFrame
    failed = pyqtSignal(str)

    def __init__(self, path: str):
        super().__init__()
        self.path = path

    def run(self):
        try:
            df = load_table(self.path)
            self.done.emit(df)
        except Exception as exc:                       # noqa: BLE001
            self.failed.emit(str(exc))


class MigrateWorker(QThread):
    done = pyqtSignal(object)        # emite MigrationResult
    failed = pyqtSignal(str)

    def __init__(self, df: pd.DataFrame, layout: Layout):
        super().__init__()
        self.df = df
        self.layout = layout

    def run(self):
        try:
            result: MigrationResult = run_migration(self.df, self.layout)
            self.done.emit(result)
        except Exception as exc:                       # noqa: BLE001
            self.failed.emit(str(exc))
