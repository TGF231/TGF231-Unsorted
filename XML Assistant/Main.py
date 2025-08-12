import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import configparser
import os
import sys
import calendar
from datetime import date, datetime
import fdb
from PIL import Image, ImageTk
import xml.etree.ElementTree as ET

class Application:
    @staticmethod
    def get_base_path():
        if hasattr(sys, '_MEIPASS'):
            return sys._MEIPASS
        return os.path.dirname(os.path.abspath(__file__))

    def __init__(self):
        self.root = ttk.Window(themename="darkly")
        self.root.title("Assistente de XMLs")
        self.root.geometry("480x360")
        self.root.resizable(False, False)

        self.config = configparser.ConfigParser()
        self.databases = {}        # nome -> (host, alias)
        self.selected_db = None
        self.default_folder = ""
        self.load_config()

        top_frame = ttk.Frame(self.root, padding=5)
        top_frame.pack(side=tk.TOP, fill=tk.X)

        help_btn = ttk.Button(top_frame, text="Ajuda", command=self.open_help_window, bootstyle="primary")
        help_btn.pack(side=tk.LEFT)

        base_path = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))
        icon_path = os.path.join(base_path, "config_icon.png")
        try:
            img = Image.open(icon_path).convert("RGBA")
            resized_img = img.resize((25, 25), Image.LANCZOS)
            self.config_icon = ImageTk.PhotoImage(resized_img)
        except Exception:
            self.config_icon = None

        config_btn = ttk.Button(top_frame, image=self.config_icon, command=self.check_password, bootstyle="primary", padding=0)
        if self.config_icon:
            config_btn.pack(side=tk.RIGHT)
        else:
            ttk.Button(top_frame, text="Configurações", command=self.check_password, bootstyle="primary").pack(side=tk.RIGHT)

        main_frame = ttk.Frame(self.root, padding=12)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Seletor de conexão (DB)
        ttk.Label(main_frame, text="Conexão (DB)").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.db_var = tk.StringVar()
        db_names = list(self.databases.keys()) if self.databases else []
        self.db_cb = ttk.Combobox(main_frame, textvariable=self.db_var, values=db_names, state='readonly')
        self.db_cb.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        if self.selected_db and self.selected_db in db_names:
            self.db_cb.set(self.selected_db)
        elif db_names:
            self.db_cb.current(0)

        # (Mantive os controles de mês/ano — serão usados como filtro de período)
        ttk.Label(main_frame, text="Mês").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.month_var = tk.StringVar()
        months = [f"{m:02d}" for m in range(1, 13)]
        month_cb = ttk.Combobox(main_frame, textvariable=self.month_var, values=months, state='readonly')
        month_cb.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        month_cb.set(f"{date.today().month:02d}")

        ttk.Label(main_frame, text="Ano").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.year_var = tk.StringVar()
        years = [str(y) for y in range(2010, 2031)]
        year_cb = ttk.Combobox(main_frame, textvariable=self.year_var, values=years, state='readonly')
        year_cb.grid(row=2, column=1, padx=5, pady=5, sticky=tk.EW)
        year_cb.set(str(date.today().year))

        # Seletor de pasta (salva nas configurações)
        ttk.Label(main_frame, text="Pasta Destino (base)").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.folder_path = tk.StringVar()
        if self.default_folder:
            self.folder_path.set(self.default_folder)
        ttk.Entry(main_frame, textvariable=self.folder_path, state='readonly').grid(row=3, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Button(main_frame, text="Selecionar", command=self.select_folder).grid(row=3, column=2, padx=5, pady=5)

        # Observação: agora exporta automaticamente ambas ENTRADAS e SAÍDAS
        note = ttk.Label(main_frame, text="A exportação gerará ENTRADAS e SAÍDAS automaticamente.")
        note.grid(row=4, column=0, columnspan=3, pady=(8, 4), sticky=tk.W)

        ttk.Button(main_frame, text="Exportar (Entradas+Saídas)", command=self.execute, bootstyle=PRIMARY).grid(row=5, column=0, columnspan=3, pady=16)

        # Ajustes de grid
        main_frame.columnconfigure(1, weight=1)

    def load_config(self):
        config_dir = os.path.join(os.getenv("APPDATA"), "XML Assistant")
        os.makedirs(config_dir, exist_ok=True)
        config_path = os.path.join(config_dir, "config.ini")
        if os.path.exists(config_path):
            self.config.read(config_path)
            # Carrega DBs (seções que começam com DB:)
            for section in self.config.sections():
                if section.startswith("DB:"):
                    name = section.split("DB:", 1)[1]
                    host = self.config[section].get("Host", "")
                    alias = self.config[section].get("Alias", "")
                    self.databases[name] = (host, alias)
            # Settings
            if "Settings" in self.config:
                self.selected_db = self.config["Settings"].get("SelectedDB", None)
                self.default_folder = self.config["Settings"].get("DefaultFolder", "")
        else:
            # cria arquivo vazio
            with open(config_path, "w") as f:
                self.config.write(f)

    def save_config_file(self):
        config_dir = os.path.join(os.getenv("APPDATA"), "XML Assistant")
        os.makedirs(config_dir, exist_ok=True)
        config_path = os.path.join(config_dir, "config.ini")

        # limpa seções DB: antigas
        for section in list(self.config.sections()):
            if section.startswith("DB:"):
                self.config.remove_section(section)

        # escreve DBs atuais
        for name, (host, alias) in self.databases.items():
            section = f"DB:{name}"
            if section not in self.config:
                self.config.add_section(section)
            self.config[section]["Host"] = host
            self.config[section]["Alias"] = alias

        if "Settings" not in self.config:
            self.config.add_section("Settings")
        self.config["Settings"]["SelectedDB"] = self.selected_db or ""
        self.config["Settings"]["DefaultFolder"] = self.default_folder or ""

        with open(config_path, "w", encoding="utf-8") as f:
            self.config.write(f)

    def check_password(self):
        now = datetime.now()
        expected_password = (30676 * now.month * now.day) + now.year

        senha_win = ttk.Toplevel(title="Senha")
        senha_win.geometry("260x140")
        senha_win.resizable(False, False)
        self.center_window(self.root, senha_win)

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

        ttk.Button(senha_win, text="Entrar", command=verificar).pack(pady=6)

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
        config_win.geometry("520x300")
        config_win.resizable(False, False)
        self.center_window(self.root, config_win)

        # Lista de DBs
        db_listbox = tk.Listbox(config_win, height=8)
        db_listbox.grid(row=0, column=0, rowspan=6, padx=8, pady=8, sticky=tk.NS)
        for name in self.databases.keys():
            db_listbox.insert(tk.END, name)

        # Campos de edição
        ttk.Label(config_win, text="Nome:").grid(row=0, column=1, sticky=tk.W, padx=4)
        name_entry = ttk.Entry(config_win)
        name_entry.grid(row=0, column=2, padx=4, pady=4, sticky=tk.EW)

        ttk.Label(config_win, text="Host:").grid(row=1, column=1, sticky=tk.W, padx=4)
        host_entry = ttk.Entry(config_win)
        host_entry.grid(row=1, column=2, padx=4, pady=4, sticky=tk.EW)

        ttk.Label(config_win, text="Alias:").grid(row=2, column=1, sticky=tk.W, padx=4)
        alias_entry = ttk.Entry(config_win)
        alias_entry.grid(row=2, column=2, padx=4, pady=4, sticky=tk.EW)

        def on_list_select(evt=None):
            sel = db_listbox.curselection()
            if not sel:
                return
            name = db_listbox.get(sel[0])
            host, alias = self.databases.get(name, ("", ""))
            name_entry.delete(0, tk.END); name_entry.insert(0, name)
            host_entry.delete(0, tk.END); host_entry.insert(0, host)
            alias_entry.delete(0, tk.END); alias_entry.insert(0, alias)

        db_listbox.bind("<<ListboxSelect>>", on_list_select)

        def add_or_update_db():
            name = name_entry.get().strip()
            host = host_entry.get().strip()
            alias = alias_entry.get().strip()
            if not name:
                messagebox.showerror("Erro", "Nome da conexão é obrigatório.")
                return
            self.databases[name] = (host, alias)
            refresh_listbox()
            messagebox.showinfo("OK", f"Conexão '{name}' adicionada/atualizada.")

        def delete_db():
            sel = db_listbox.curselection()
            if not sel:
                messagebox.showerror("Erro", "Selecione uma conexão para excluir.")
                return
            name = db_listbox.get(sel[0])
            if messagebox.askyesno("Confirmar", f"Excluir conexão '{name}'?"):
                self.databases.pop(name, None)
                refresh_listbox()

        def refresh_listbox():
            db_listbox.delete(0, tk.END)
            for n in self.databases.keys():
                db_listbox.insert(tk.END, n)
            # atualiza combobox principal imediatamente
            self.db_cb['values'] = list(self.databases.keys())
            if self.selected_db in self.databases:
                self.db_cb.set(self.selected_db)
            elif self.databases:
                first = next(iter(self.databases.keys()))
                self.db_cb.set(first)

        ttk.Button(config_win, text="Adicionar/Atualizar", command=add_or_update_db).grid(row=3, column=1, padx=4, pady=6)
        ttk.Button(config_win, text="Excluir", command=delete_db).grid(row=3, column=2, padx=4, pady=6)

        # Configurações gerais: pasta padrão e DB selecionado por padrão
        ttk.Label(config_win, text="Pasta Padrão:").grid(row=6, column=0, sticky=tk.W, padx=8, pady=(10,0))
        default_folder_var = tk.StringVar(value=self.default_folder)
        ttk.Entry(config_win, textvariable=default_folder_var).grid(row=6, column=1, columnspan=2, sticky=tk.EW, padx=4, pady=(10,0))
        def select_default_folder():
            p = filedialog.askdirectory()
            if p:
                default_folder_var.set(p)
        ttk.Button(config_win, text="Selecionar...", command=select_default_folder).grid(row=6, column=3, padx=6, pady=(10,0))

        ttk.Label(config_win, text="DB Padrão:").grid(row=7, column=0, sticky=tk.W, padx=8, pady=(6,0))
        default_db_var = tk.StringVar(value=self.selected_db or "")
        default_db_cb = ttk.Combobox(config_win, textvariable=default_db_var, values=list(self.databases.keys()), state='readonly')
        default_db_cb.grid(row=7, column=1, columnspan=2, sticky=tk.EW, padx=4, pady=(6,0))

        def save_settings_and_close():
            self.default_folder = default_folder_var.get().strip()
            self.selected_db = default_db_var.get().strip() or (next(iter(self.databases.keys())) if self.databases else "")
            self.save_config_file()
            # atualiza combobox principal imediatamente
            self.db_cb['values'] = list(self.databases.keys())
            if self.selected_db:
                self.db_cb.set(self.selected_db)
            if self.default_folder:
                self.folder_path.set(self.default_folder)
            messagebox.showinfo("Salvo", "Configurações salvas com sucesso.")
            config_win.destroy()

        ttk.Button(config_win, text="Salvar e Fechar", command=save_settings_and_close, bootstyle=SUCCESS).grid(row=8, column=1, columnspan=2, pady=12)

        # layout columns
        config_win.columnconfigure(2, weight=1)
        refresh_listbox()

    def open_help_window(self):
        help_text = """Como usar o assistente de XMLs:
1) Configure suas conexões em Configurações (pode adicionar várias).
2) Selecione a conexão desejada no campo \"Conexão (DB)\".
3) Escolha mês e ano (filtro de emissão).
4) Selecione a pasta base onde serão criadas as subpastas por ano/mês/tipo.
5) Clique em Exportar — o sistema exportará automaticamente ENT﻿RADAS e SAÍDAS.
"""
        messagebox.showinfo("Ajuda", help_text)

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.set(folder)
            self.default_folder = folder
            # não salvamos automaticamente no arquivo de config aqui — salvo quando usuário abrir Configurações
            # mas mantemos a pasta atual em memória

    # helpers para extrair chave de XML
    @staticmethod
    def _find_first_by_localname(root, localname):
        for elem in root.iter():
            tag = elem.tag
            if isinstance(tag, str) and (tag.endswith('}' + localname) or tag == localname):
                return elem
        return None

    def extract_chave_e_numero(self, xml_content):
        """
        Retorna (chave, numero) onde:
         - chave: conteúdo de chNFe ou, se ausente, a chave extraída do Id do infNFe (removendo 'NFe')
         - numero: conteúdo da tag nNF (se existir)
        """
        try:
            tree = ET.ElementTree(ET.fromstring(xml_content))
            root = tree.getroot()
        except Exception:
            return (None, None)

        # buscar chNFe
        ch_elem = self._find_first_by_localname(root, "chNFe")
        if ch_elem is not None and ch_elem.text and ch_elem.text.strip():
            chave = ch_elem.text.strip()
        else:
            # fallback: pegar atributo Id de infNFe
            inf_elem = self._find_first_by_localname(root, "infNFe")
            chave = None
            if inf_elem is not None:
                id_attr = inf_elem.attrib.get("Id") or inf_elem.attrib.get(
                    "{http://www.portalfiscal.inf.br/nfe}Id"
                )
                if id_attr:
                    chave = (
                        id_attr[3:] if id_attr.upper().startswith("NFE") else id_attr
                    )

        # buscar numero da nota (nNF)
        nNF_elem = self._find_first_by_localname(root, "nNF")
        numero = (
            nNF_elem.text.strip() if (nNF_elem is not None and nNF_elem.text) else None
        )

        return (chave, numero)

    # ------ sanitizador simples de nomes de arquivo ------
    def sanitize_filename(self, name):
        if not name:
            return ""
        # remove caracteres inválidos para Windows e *nix e espaços finais
        invalid = r'<>:"/\\|?*\0'
        for ch in invalid:
            name = name.replace(ch, "_")
        name = name.strip()
        # opcional: limitar tamanho
        return name[:200]

    def execute(self):
        # validações
        if not self.db_cb.get():
            messagebox.showerror("Erro", "Selecione uma conexão (DB) antes de exportar.")
            return
        if not all([self.month_var.get(), self.year_var.get(), self.folder_path.get()]):
            messagebox.showerror("Erro", "Preencha mês, ano e selecione a pasta destino.")
            return

        try:
            month = int(self.month_var.get())
            year = int(self.year_var.get())
        except ValueError:
            messagebox.showerror("Erro", "Mês e/ou ano inválidos.")
            return

        last_day = calendar.monthrange(year, month)[1]
        start_date = date(year, month, 1)
        end_date = date(year, month, last_day)

        db_name = self.db_cb.get()
        host, alias = self.databases.get(db_name, ("", ""))
        dsn = f"{host}:{alias}" if host else alias

        try:
            con = fdb.connect(dsn=dsn, user='SYSDBA', password='masterkey', charset='UTF8')
            cur = con.cursor()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao conectar ao banco:\n{str(e)}")
            return

        # Vamos exportar ambos tipos
        types = [
            {"display": "ENTRADAS", "table": "ENTRADAS", "date_column": "ENTRADA"},
            {"display": "SAIDAS", "table": "SAIDAS", "date_column": "SAIDA"},
        ]

        base_folder = self.folder_path.get()
        month_pt = ["JANEIRO","FEVEREIRO","MARÇO","ABRIL","MAIO","JUNHO","JULHO","AGOSTO","SETEMBRO","OUTUBRO","NOVEMBRO","DEZEMBRO"]
        month_folder = f"{month:02d}-{month_pt[month-1]}"  # ex: 08-AGOSTO

        total_exported = 0
        errors = []

        for t in types:
            try:
                q = f"""
                    SELECT NFE_XML 
                    FROM {t['table']} 
                    WHERE ({t['date_column']}_DATA_EMISSAO BETWEEN ? AND ?) 
                      AND DELETADO = 0 
                      AND {t['date_column']}_CANCELADA = 0
                """
                cur.execute(q, (start_date, end_date))
                registros = cur.fetchall()
            except Exception as e:
                errors.append(f"Erro na consulta {t['table']}: {e}")
                continue

            if not registros:
                # sem registros para este tipo — continua
                continue

            tipo_folder = os.path.join(base_folder, str(year), month_folder, t['display'])
            os.makedirs(tipo_folder, exist_ok=True)

            for idx, registro in enumerate(registros, 1):
                raw = registro[0]
                if raw is None:
                    continue
                try:
                    # BlobReader possivelmente
                    try:
                        xml_content = raw.read().decode('utf-8')
                    except AttributeError:
                        xml_content = raw if isinstance(raw, str) else raw.decode('utf-8', errors='ignore')
                except Exception as e:
                    errors.append(f"Erro decodificando XML no registro {idx} tabela {t['table']}: {e}")
                    continue

                # extrai chave e numero
                chave, numero = self.extract_chave_e_numero(xml_content)

                tipo_prefix = (
                    "entrada" if t["display"].upper().startswith("ENTRAD") else "saida"
                )

                # fallback caso falte alguma info
                chave_safe = (
                    self.sanitize_filename(chave)
                    if chave
                    else f"{t['display']}_{idx:04d}"
                )
                numero_safe = self.sanitize_filename(numero) if numero else "0"

                filename = f"{tipo_prefix}-{numero_safe}-{chave_safe}.xml"
                path = os.path.join(tipo_folder, filename)
                # se já existir, acrescenta sufixo para não sobrescrever
                if os.path.exists(path):
                    base, ext = os.path.splitext(filename)
                    i = 1
                    while os.path.exists(os.path.join(tipo_folder, f"{base}_{i}{ext}")):
                        i += 1
                    path = os.path.join(tipo_folder, f"{base}_{i}{ext}")

                try:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(xml_content)
                    total_exported += 1
                except Exception as e:
                    errors.append(f"Erro salvando arquivo {path}: {e}")

        con.close()

        msg = f"{total_exported} arquivos exportados com sucesso."
        if errors:
            msg += f"\nForam encontrados {len(errors)} erros (veja o console ou log para detalhes)."
            print("\n".join(errors))
        messagebox.showinfo("Concluído", msg)

if __name__ == "__main__":
    app = Application()
    app.root.mainloop()
