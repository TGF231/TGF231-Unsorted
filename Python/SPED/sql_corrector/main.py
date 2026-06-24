# -*- coding: utf-8 -*-
"""
main.py

Ponto de entrada do programa "Corretor de Entrada/Saída ETRADE".

Como executar:
    python main.py

Dependências:
    pip install pyodbc
    (opcionais, mas recomendados) pip install cryptography openpyxl

Também é necessário ter instalado no sistema operacional o driver ODBC do
SQL Server (ex.: "ODBC Driver 17 for SQL Server" ou "ODBC Driver 18 for
SQL Server"), disponível em:
    https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server
"""

import sys
import tkinter as tk
from tkinter import messagebox


def main():
    root = tk.Tk()
    try:
        # Em alguns ambientes Windows isto melhora a nitidez em telas HiDPI.
        root.tk.call("tk", "scaling", 1.2)
    except Exception:
        pass

    from gui.app import App  # import tardio para que qualquer erro de import apareça em messagebox
    App(root)

    def _on_close():
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", _on_close)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # último recurso: mostra erro mesmo sem GUI funcional
        print(f"Erro fatal ao iniciar a aplicação: {exc}", file=sys.stderr)
        try:
            r = tk.Tk()
            r.withdraw()
            messagebox.showerror("Erro fatal", str(exc))
        except Exception:
            pass
        raise
