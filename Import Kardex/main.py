import os
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
from tkcalendar import Calendar
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from datetime import datetime


class KardexApp:
    def __init__(self, master):
        self.master = master
        master.title("Gerador de Arquivo SQL - KARDEX")
        master.geometry("600x400")

        # Variables
        self.excel_path = tk.StringVar()
        self.sql_path = tk.StringVar()
        self.history_text = tk.StringVar(value="AJUSTE DE ESTOQUE")
        now = datetime.now()
        self.date_var = tk.StringVar(value=now.strftime("%d-%b-%Y").upper())
        self.time_var = tk.StringVar(value=now.strftime("%H:%M:%S"))

        # PT-BR month abbreviations for SQL formatting
        self.pt_months = {
            1: "JAN",
            2: "FEV",
            3: "MAR",
            4: "ABR",
            5: "MAI",
            6: "JUN",
            7: "JUL",
            8: "AGO",
            9: "SET",
            10: "OUT",
            11: "NOV",
            12: "DEZ",
        }

        pad = {"padx": 10, "pady": 10}

        # Excel file input
        tb.Label(master, text="Arquivo Excel:").grid(row=0, column=0, sticky=W, **pad)
        tb.Entry(master, textvariable=self.excel_path, width=40).grid(
            row=0, column=1, **pad
        )
        tb.Button(
            master, text="Selecionar", bootstyle=PRIMARY, command=self.select_excel
        ).grid(row=0, column=2, **pad)

        # SQL file input
        tb.Label(master, text="Salvar SQL em:").grid(row=1, column=0, sticky=W, **pad)
        tb.Entry(master, textvariable=self.sql_path, width=40).grid(
            row=1, column=1, **pad
        )
        tb.Button(
            master, text="Selecionar", bootstyle=PRIMARY, command=self.select_sql
        ).grid(row=1, column=2, **pad)

        # Date display and calendar button
        tb.Label(master, text="Data de inserção:").grid(
            row=2, column=0, sticky=W, **pad
        )
        tb.Entry(master, textvariable=self.date_var, width=16, state="readonly").grid(
            row=2, column=1, sticky=W, **pad
        )
        tb.Button(
            master, text="Selecionar Data", bootstyle=INFO, command=self.open_calendar
        ).grid(row=2, column=2, **pad)

        # Time entry
        tb.Entry(master, textvariable=self.time_var, width=10).grid(
            row=3, column=1, sticky=W, **pad
        )

        # History text
        tb.Label(master, text="Texto Histórico:").grid(row=4, column=0, sticky=W, **pad)
        tb.Entry(master, textvariable=self.history_text, width=40).grid(
            row=4, column=1, **pad
        )

        # Generate button
        tb.Button(
            master, text="Gerar SQL", bootstyle=SUCCESS, command=self.generate_sql
        ).grid(row=5, column=1, **pad)

        # Status label
        self.status_label = tb.Label(master, text="", foreground="green")
        self.status_label.grid(row=6, column=0, columnspan=3, **pad)

    def open_calendar(self):
        # Temporarily switch to default theme for Calendar
        style = ttk.Style(self.master)
        original_theme = style.theme_use()
        style.theme_use("default")

        top = tk.Toplevel(self.master)
        top.title("Selecione a Data")
        cal = Calendar(top, locale="pt_BR", date_pattern="dd-MM-yyyy")
        cal.pack(padx=10, pady=10)

        def on_select():
            d = cal.selection_get()
            mon = self.pt_months[d.month]
            self.date_var.set(f"{d.day:02d}-{mon}-{d.year}")
            top.destroy()
            # Restore original theme after closing calendar
            style.theme_use(original_theme)

        btn = tb.Button(top, text="OK", bootstyle=PRIMARY, command=on_select)
        btn.pack(pady=5)

    def select_excel(self):
        path = filedialog.askopenfilename(
            title="Selecione o arquivo Excel",
            filetypes=[("Excel", "*.xls;*.xlsx"), ("Todos", "*")],
        )
        if path:
            self.excel_path.set(path)

    def select_sql(self):
        path = filedialog.asksaveasfilename(
            title="Salvar como",
            defaultextension=".sql",
            filetypes=[("SQL files", "*.sql"), ("Todos", "*")],
        )
        if path:
            self.sql_path.set(path)

    def generate_sql(self):
        excel_file = self.excel_path.get()
        sql_file = self.sql_path.get()
        date_part = self.date_var.get().strip()
        time_part = self.time_var.get().strip()
        date_str = f"{date_part} {time_part}"
        history = self.history_text.get().strip().upper()

        # Validate time
        try:
            datetime.strptime(time_part, "%H:%M:%S")
        except ValueError:
            messagebox.showerror("Erro", "Hora inválida. Use o formato HH:MM:SS.")
            return

        # Validate paths
        if not os.path.isfile(excel_file):
            messagebox.showerror("Erro", "Caminho do Excel inválido.")
            return
        if not sql_file:
            messagebox.showerror("Erro", "Caminho de saída não definido.")
            return

        # Read Excel
        try:
            df = pd.read_excel(excel_file)
        except Exception as e:
            messagebox.showerror("Erro ao ler Excel", str(e))
            return
        if (
            "PRODUTOS_ID" not in df.columns
            or "PRODUTO_NOVA_QUANTIDADE" not in df.columns
        ):
            messagebox.showerror("Erro", "Colunas obrigatórias faltando.")
            return

        # Generate SQL
        try:
            with open(sql_file, "w", encoding="utf-8") as f:
                for _, row in df.iterrows():
                    pid = int(row["PRODUTOS_ID"])
                    qty = row["PRODUTO_NOVA_QUANTIDADE"]
                    if pd.isna(qty):
                        raise ValueError(f"Quantidade vazia para {pid}")
                    qty_fmt = (
                        str(int(qty))
                        if float(qty).is_integer()
                        else str(round(qty, 4)).replace(",", ".")
                    )
                    f.write(
                        f"EXECUTE PROCEDURE KARDEX_ALTERA_QUANTIDADE({pid}, '{history}', {qty_fmt}, '{date_str}');\n"
                    )
            self.status_label.config(text="SQL gerado com sucesso!", foreground="green")
        except Exception as e:
            messagebox.showerror("Erro ao gerar SQL", str(e))
            self.status_label.config(text="Falha na geração.", foreground="red")


if __name__ == "__main__":
    root = tb.Window(themename="litera")
    app = KardexApp(root)
    root.mainloop()
