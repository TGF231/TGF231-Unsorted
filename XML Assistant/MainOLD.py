import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import configparser
import os
import io
import sys
import calendar
from datetime import date, datetime
import fdb
from PIL import Image, ImageTk 
import xml.etree.ElementTree as ET

class Application:
    @staticmethod
    def get_base_path():
        # Resolve o caminho base para recursos embutidos
        if hasattr(sys, '_MEIPASS'):
            return sys._MEIPASS
        return os.path.dirname(os.path.abspath(__file__))

    def __init__(self):
        self.root = ttk.Window(themename="darkly")
        self.root.title("Assistente de XMLs")
        self.root.geometry("400x280")
        self.root.resizable(False, False)

        self.config = configparser.ConfigParser()
        self.host = ''
        self.alias = ''
        self.load_config()

        # Frame superior para os botões de Ajuda e Configurações
        top_frame = ttk.Frame(self.root, padding=5)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        # Botão de Ajuda (texto) no canto superior esquerdo
        help_btn = ttk.Button(top_frame, text="Ajuda", command=self.open_help_window, bootstyle="primary")
        help_btn.pack(side=tk.LEFT)

        base_path = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))
        icon_path = os.path.join(base_path, "config_icon.png")
        img = Image.open(icon_path).convert("RGBA")
        resized_img = img.resize((25, 25), Image.LANCZOS)
        self.config_icon = ImageTk.PhotoImage(resized_img)

        config_btn = ttk.Button(
            top_frame,
            image=self.config_icon,
            command=self.check_password,
            bootstyle="primary",
            padding=0,
        )
        config_btn.pack(side=tk.RIGHT)

        # Frame principal para os demais widgets da interface
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Seletor de tabela
        ttk.Label(main_frame, text="Entradas/Saídas").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.table_var = tk.StringVar()
        tables = ['Entradas', 'Saídas']
        table_cb = ttk.Combobox(main_frame, textvariable=self.table_var, values=tables, state='readonly')
        table_cb.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        table_cb.current(0)

        # Seletor de mês
        ttk.Label(main_frame, text="Mês").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.month_var = tk.StringVar()
        months = [f"{m:02d}" for m in range(1, 13)]
        month_cb = ttk.Combobox(main_frame, textvariable=self.month_var, values=months, state='readonly')
        month_cb.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        month_cb.current(0)

        # Seletor de ano
        ttk.Label(main_frame, text="Ano").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.year_var = tk.StringVar()
        years = [str(y) for y in range(2010, 2031)]
        year_cb = ttk.Combobox(main_frame, textvariable=self.year_var, values=years, state='readonly')
        year_cb.grid(row=2, column=1, padx=5, pady=5, sticky=tk.EW)
        year_cb.set(str(date.today().year))

        # Seletor de pasta
        ttk.Label(main_frame, text="Pasta Destino").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.folder_path = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.folder_path, state='readonly').grid(row=3, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Button(main_frame, text="Selecionar", command=self.select_folder).grid(row=3, column=2, padx=5, pady=5)

        # Botão executar
        ttk.Button(main_frame, text="Exportar", command=self.execute, bootstyle=PRIMARY)\
            .grid(row=4, column=0, columnspan=3, pady=20)

    def load_config(self):
        config_dir = os.path.join(os.getenv("APPDATA"), "XML Assistant")
        config_path = os.path.join(config_dir, "config.ini")

        # Cria o diretório se não existir
        os.makedirs(config_dir, exist_ok=True)

        if os.path.exists(config_path):
            self.config.read(config_path)
            if "Database" in self.config:
                self.host = self.config["Database"].get("Host", "")
                self.alias = self.config["Database"].get("Alias", "")

    def save_config(self, host, alias):
        config_dir = os.path.join(os.getenv("APPDATA"), "XML Assistant")
        os.makedirs(config_dir, exist_ok=True)  # Garante que o diretório existe

        config_path = os.path.join(config_dir, "config.ini")
        self.config["Database"] = {"Host": host, "Alias": alias}

        with open(config_path, "w") as f:
            self.config.write(f)

    def check_password(self):
        now = datetime.now()
        expected_password = (30676 * now.month * now.day) + now.year

        # Cria uma janela Toplevel para solicitar a senha
        senha_win = ttk.Toplevel(title="Senha")
        senha_win.geometry("250x120")
        senha_win.resizable(False, False)
        Application.center_window(self.root, senha_win)

        ttk.Label(senha_win, text="Digite a senha:").pack(pady=10)
        senha_var = tk.StringVar()
        senha_entry = ttk.Entry(senha_win, textvariable=senha_var, show="*")
        senha_entry.pack(pady=5)
        senha_entry.focus()

        def verificar():
            try:
                if int(senha_var.get()) == expected_password:
                    senha_win.destroy()
                    self.open_config_window()
                else:
                    messagebox.showerror("Erro", "Senha incorreta!")
            except ValueError:
                messagebox.showerror("Erro", "Senha incorreta!")
                senha_win.destroy()

        ttk.Button(senha_win, text="Entrar", command=verificar).pack(pady=5)

    @staticmethod
    def center_window(parent, child):
        parent.update_idletasks()
        child.update_idletasks()

        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()

        child_width = child.winfo_width()
        child_height = child.winfo_height()

        x = parent_x + (parent_width // 2) - (child_width // 2)
        y = parent_y + (parent_height // 2) - (child_height // 2)

        child.geometry(f"+{x}+{y}")

    def open_config_window(self):
        config_win = ttk.Toplevel(title="Configurações de Conexão")
        config_win.geometry("216x150")
        config_win.resizable(False, False)
        Application.center_window(self.root, config_win)

        ttk.Label(config_win, text="HOST:").grid(row=0, column=0, padx=10, pady=10)
        host_entry = ttk.Entry(config_win)
        host_entry.insert(0, self.host)
        host_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(config_win, text="ALIAS:").grid(row=1, column=0, padx=10, pady=10)
        alias_entry = ttk.Entry(config_win)
        alias_entry.insert(0, self.alias)
        alias_entry.grid(row=1, column=1, padx=10, pady=10)

        def salvar():
            self.save_config(host_entry.get(), alias_entry.get())
            config_win.destroy()
            messagebox.showinfo(
                "Sucesso",
                "Configurações salvas com sucesso em:\n"
                + os.path.join(os.getenv("APPDATA"), "XML Assistant"),
            )

        ttk.Button(config_win, text="Salvar", command=salvar, bootstyle=SUCCESS)\
            .grid(row=2, column=0, columnspan=2, pady=10)

    def open_help_window(self):
        help_text = """Como usar o assistente de XMLs do Eagle Gestão:
1. Selecione qual o tipo de movimentação (Entradas ou Saídas)
2. Escolha o mês e ano referentes a movimentação
3. Selecione a pasta onde deseja salvar os arquivos (Lembre-se de criar uma pasta para os XMLs)
4. Clique em Executar para exportar os XMLs

Antes de utilizar certifique-se de configurar a conexão com o banco de dados."""
        messagebox.showinfo("Ajuda", help_text)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)

    def execute(self):
        table_key = self.table_var.get()
        if not all([self.table_var.get(), self.month_var.get(), self.year_var.get(), self.folder_path.get()]):
            messagebox.showerror("Erro", "Preencha todos os campos!")
            return

        try:
            month = int(self.month_var.get())
            year = int(self.year_var.get())
        except ValueError:
            messagebox.showerror("Erro", "Mês e ano devem ser válidos!")
            return

        try:
            last_day = calendar.monthrange(year, month)[1]
            start_date = date(year, month, 1)
            end_date = date(year, month, last_day)
        except Exception as e:
            messagebox.showerror("Erro de Data", f"Data inválida: {str(e)}")
            return

        try:
            dsn = f"{self.host}:{self.alias}" if self.host else self.alias
            con = fdb.connect(
                dsn=dsn,
                user='SYSDBA',
                password='masterkey',
                charset='UTF8'
            )
            cur = con.cursor()

            # Mapeamento entre nome exibido na interface e nome real de tabela e coluna
            table_mapping = {
                "Entradas": {"table": "ENTRADAS", "date_column": "ENTRADA"},
                "Saídas": {"table": "SAIDAS", "date_column": "SAIDA"}
            }

            table_info = table_mapping.get(table_key)
            if not table_info:
                messagebox.showerror("Erro", f"Tabela desconhecida: {table_key}")
                return

            query = f"""
                SELECT NFE_XML 
                FROM {table_info['table']} 
                WHERE ({table_info['date_column']}_DATA_EMISSAO BETWEEN ? AND ?) AND DELETADO = 0 {table_info['date_column']}_CANCELADA = 0
            """
            cur.execute(query, (start_date, end_date))
            registros = cur.fetchall()

            if not registros:
                messagebox.showinfo("Info", "Nenhum registro encontrado!")
                return

            pasta = self.folder_path.get()
            for idx, registro in enumerate(registros, 1):
                if registro[0]:
                    try:
                        xml_content = registro[0].read().decode('utf-8')  # Se for BlobReader
                    except AttributeError:
                        xml_content = registro[0]  # Já é str

                    numero_nota = f"{idx:04d}"  # valor padrão
                    chave_acesso = f"{root.find('.//nfe:infNFe/nfe:ide/nfe:chNFe', namespaces=ns).text.strip()}"

                    try:
                        # Define o namespace utilizado nos XMLs
                        ns = {'nfe': 'http://www.portalfiscal.inf.br/nfe'}

                        # Faz o parse respeitando o namespace
                        tree = ET.ElementTree(ET.fromstring(xml_content))
                        root = tree.getroot()

                        # Procura o número da nota usando o caminho completo com namespace
                        nnf = root.find(".//nfe:infNFe/nfe:ide/nfe:nNF", namespaces=ns)
                        if nnf is not None and nnf.text:
                            numero_nota = nnf.text.strip()
                    except Exception as e:
                        print(f"Erro ao extrair nNF: {e}")  # Log interno (ou ignore)

                    # Salva o arquivo com o número correto da nota
                    caminho = os.path.join(pasta, f'{table_info['date_column']}_{numero_nota}.xml')
                    with open(caminho, 'w', encoding='utf-8') as f:
                        f.write(xml_content)
            messagebox.showinfo("Sucesso", f"{len(registros)} arquivos exportados com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro durante a execução:\n{str(e)}")
        finally:
            if 'con' in locals():
                con.close()

if __name__ == "__main__":
    app = Application()
    app.root.mainloop()
