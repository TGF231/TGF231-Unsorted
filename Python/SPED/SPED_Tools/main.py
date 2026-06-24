"""
main.py
=======
Ponto de entrada da aplicação SPED MVP.

Cria a aplicação Qt, instancia o banco e a janela principal, e inicia o
loop de eventos. Este arquivo não contém lógica de negócio — apenas
inicialização (composição dos módulos), reforçando o desacoplamento.

Execução:
    python main.py
"""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from database import Database
from main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    db = Database()                 # cria/abre sped_app.db e faz o seed
    window = MainWindow(db=db)      # injeção do banco (sem dependência circular)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
