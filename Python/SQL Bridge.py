import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, filedialog, simpledialog
import sys
import os
import datetime
import pandas as pd
import fdb
from ttkbootstrap.scrolled import ScrolledText

class MainApplication(ttk.Window):
    def __init__(self):
        super().__init__(themename='darkly')
        self.title("SQL Bridge")
        self.geometry("800x600")
        
        self.is_installed = self.check_installation()
        self.create_widgets()
        self.load_config()
        
    def check_installation(self):
        return getattr(sys, 'frozen', False)
        
    def create_widgets(self):
        self.notebook = ttk.Notebook(self, bootstyle=PRIMARY)
        
        # Aba SQL
        self.sql_frame = SQLFrame(self.notebook)
        self.notebook.add(self.sql_frame, text="SQL")
        
        # Aba Planilha
        self.sheet_frame = SheetFrame(self.notebook)
        self.notebook.add(self.sheet_frame, text="Planilha")
        
        # Aba Procedimentos (só se instalado)
        if self.is_installed:
            self.proc_frame = ProcedureFrame(self.notebook)
            self.notebook.add(self.proc_frame, text="Procedimentos")
        
        self.notebook.pack(expand=1, fill=BOTH)
        
        # Botão de Configurações
        self.settings_btn = ttk.Button(
            self, 
            text="Configurações", 
            command=self.open_settings,
            bootstyle=(OUTLINE, PRIMARY)
        )
        self.settings_btn.pack(side=BOTTOM, pady=10)
        
    def open_settings(self):
        password = self.calculate_daily_password()
        input_pass = simpledialog.askstring("Senha", "Digite a senha:", parent=self)
        if input_pass == str(password):
            SettingsWindow(self)
        else:
            messagebox.showerror("Erro", "Senha incorreta!")
            
    def calculate_daily_password(self):
        today = datetime.date.today()
        return (30676 * today.month * today.day) + today.year

class SQLFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.create_widgets()
        
    def create_widgets(self):
        # Editor SQL
        self.sql_editor = SqlEditor(self, width=80, height=20)
        self.sql_editor.pack(fill=X, padx=5, pady=5)
        
        # Botões
        btn_frame = ttk.Frame(self)
        ttk.Button(
            btn_frame, 
            text="Executar", 
            command=self.execute_sql,
            bootstyle=(OUTLINE, SUCCESS)
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            btn_frame, 
            text="Salvar", 
            command=self.save_script,
            bootstyle=(OUTLINE, INFO)
        ).pack(side=LEFT, padx=2)
        btn_frame.pack(pady=5)
        
        # Barra de progresso e output
        self.progress = ttk.Progressbar(self, orient=HORIZONTAL, mode=INDETERMINATE, bootstyle=STRIPED)
        self.progress.pack(fill=X, padx=5, pady=5)
        
        self.output = ScrolledText(self, height=10, autohide=True)
        self.output.pack(fill=BOTH, expand=YES, padx=5, pady=5)

class SqlEditor(ScrolledText):
    KEYWORDS = ['SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'TABLE']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bind('<KeyRelease>', self.highlight)
        self.tag_configure('keyword', foreground='#00ff00', font=('Helvetica', 10, 'bold'))
        
    def highlight(self, event=None):
        self.tag_remove('keyword', '1.0', 'end')
        
        text = self.get('1.0', 'end-1c').upper()
        for word in self.KEYWORDS:
            start = '1.0'
            while True:
                pos = self.search(r'\m{}\M'.format(word), start, stopindex='end', regexp=True)
                if not pos:
                    break
                end = f'{pos}+{len(word)}c'
                self.tag_add('keyword', pos, end)
                start = end

# Classes restantes seguindo o mesmo padrão de estilização
class SheetFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.create_widgets()
        
    def create_widgets(self):
        # Radio buttons
        self.mode_var = tk.StringVar(value='import')
        radio_frame = ttk.Frame(self)
        ttk.Radiobutton(
            radio_frame, 
            text="Importar", 
            variable=self.mode_var, 
            value='import',
            bootstyle=(TOOLBUTTON, INFO)
        ).pack(side=LEFT, padx=5)
        
        ttk.Radiobutton(
            radio_frame, 
            text="Exportar", 
            variable=self.mode_var, 
            value='export',
            bootstyle=(TOOLBUTTON, WARNING)
        ).pack(side=LEFT, padx=5)
        radio_frame.pack(pady=10)

# ... (demais classes seguindo o mesmo padrão de estilização)

class SettingsWindow(ttk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Configurações")
        self.geometry("600x400")
        
        self.notebook = ttk.Notebook(self, bootstyle=PRIMARY)
        
        # Aba Bancos de Dados
        self.db_tab = DBTab(self.notebook)
        self.notebook.add(self.db_tab, text="Bancos de Dados")
        
        # Demais abas...
        self.notebook.pack(expand=1, fill=BOTH)

if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()