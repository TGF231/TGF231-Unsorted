"""Ponto de entrada da aplicação desktop.

    python run.py
"""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from migrador.persistence.repo import Repo
from migrador.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    repo = Repo("migrador.db")
    win = MainWindow(repo)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
