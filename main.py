# main.py

import tkinter as tk
from tkinter import filedialog, messagebox
from database import create_connection, create_tables
from scripts import load_sped_process #type: ignore
from tksheet import Sheet
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import multiprocessing


class SPEDApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SPED Tools")
        self.root.geometry("800x600")  # Define o tamanho inicial da janela
        self.style = ttk.Style("cosmo")  # Inicializa o estilo do ttkbootstrap
        self.db_file = "sped.db"
        self.conn = create_connection(self.db_file)
        create_tables(self.conn)
        self.create_widgets()
        # Dicionário para armazenar as views de dados
        self.data_views = {}
        self.default_font = ('Arial', 12, '')

    def create_widgets(self):
        # Barra de Menus
        menu_bar = tk.Menu(self.root)
        self.root.config(menu=menu_bar)

        # Menu Arquivo
        file_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Arquivo", menu=file_menu)
        file_menu.add_command(label="Carregar SPED", command=self.load_sped)
        file_menu.add_separator()
        file_menu.add_command(label="Sair", command=self.root.quit)

        # Menu Ajuda
        help_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Ajuda", menu=help_menu)
        help_menu.add_command(label="Sobre", command=self.show_about_dialog)

        # Frame para os botões
        button_frame = ttk.Frame(self.root)
        button_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        # Botão para carregar o arquivo SPED
        self.load_button = ttk.Button(
            button_frame, text="Carregar SPED", command=self.load_sped)
        self.load_button.pack(side=tk.LEFT)

        # Combobox para selecionar o script
        self.script_var = tk.StringVar()
        self.script_combobox = ttk.Combobox(
            button_frame, textvariable=self.script_var)
        self.script_combobox['values'] = ['Gerar Tabela Editável']
        self.script_combobox.current(0)
        self.script_combobox.pack(side=tk.LEFT, padx=5)

        self.run_button = ttk.Button(
            button_frame, text="Executar Script", command=self.run_script)
        self.run_button.pack(side=tk.LEFT)
        # Desabilita o botão inicialmente
        self.run_button['state'] = 'disabled'

        # Barra de progresso
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.pack(side=tk.BOTTOM, fill=tk.X)
        self.progress.pack_forget()  # Inicialmente oculta

        # Notebook para as abas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Barra de Status
        self.status_bar = ttk.Label(self.root, text="Pronto", anchor='w')
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def show_about_dialog(self):
        messagebox.showinfo(
            "Sobre", "SPED Tools\nVersão 1.0\nDesenvolvido por [Seu Nome]")

    def load_sped(self):
        # Abrir diálogo para selecionar o arquivo SPED
        file_path = filedialog.askopenfilename(title="Selecione o arquivo SPED", filetypes=[
                                               ("Arquivos TXT", "*.txt"), ("Todos os Arquivos", "*.*")])
        if file_path:
            # Desabilitar botões
            self.run_button['state'] = 'disabled'
            self.load_button['state'] = 'disabled'

            # Limpar notebook e banco de dados
            self.clear_notebook()
            create_tables(self.conn)  # Recria as tabelas

            # Mostrar a barra de progresso
            self.progress.pack(side=tk.BOTTOM, fill=tk.X)
            self.progress.start()

            # Atualizar a barra de status
            self.status_bar.config(text="Carregando arquivo SPED...")

            # Criar um Pipe para comunicação entre processos
            parent_conn, child_conn = multiprocessing.Pipe()

            # Iniciar o processo filho para carregar o arquivo SPED
            self.process = multiprocessing.Process(
                target=load_sped_process, args=(file_path, child_conn))
            self.process.start()

            # Monitorar o processo filho
            self.root.after(100, lambda: self.check_process(parent_conn))

    def check_process(self, parent_conn):
        if parent_conn.poll():
            # Recebeu uma mensagem do processo filho
            msg = parent_conn.recv()
            if msg == 'success':
                self.on_load_complete(success=True)
            elif msg.startswith('error:'):
                error_msg = msg[6:]
                self.on_load_complete(success=False, error_msg=error_msg)
        else:
            # Continuar monitorando
            self.root.after(100, lambda: self.check_process(parent_conn))

    def on_load_complete(self, success=True, error_msg=None):
        # Ocultar a barra de progresso
        self.progress.stop()
        self.progress.pack_forget()

        # Reabilitar botões
        self.run_button['state'] = 'normal'
        self.load_button['state'] = 'normal'

        if success:
            messagebox.showinfo(
                "Sucesso", "Arquivo SPED carregado com sucesso.")
            self.status_bar.config(text="Arquivo SPED carregado com sucesso.")
        else:
            messagebox.showerror(
                "Erro", f"Erro ao carregar o arquivo SPED: {error_msg}")
            self.status_bar.config(text="Erro ao carregar o arquivo SPED.")

    def run_script(self):
        script_name = self.script_var.get()
        if script_name == 'Gerar Tabela Editável':
            self.display_records()
        else:
            messagebox.showwarning("Aviso", "Script não implementado.")


    def display_records(self):
        self.clear_notebook()
        cursor = self.conn.cursor()

        # Obter todos os tipos de registros válidos
        cursor.execute("SELECT DISTINCT RECORD_TYPE FROM HIERARCHY")
        record_types = [row[0] for row in cursor.fetchall()]
        valid_tables = set(record_types) & {'C100', 'C170'}

        for record_type in valid_tables:
            # Criar uma aba para cada tipo de registro
            frame = ttk.Frame(self.notebook)

            # Determinar o nome amigável da aba
            if record_type == 'C100':
                tab_text = "Notas Fiscais (C100)"
            elif record_type == 'C170':
                tab_text = "Itens de Notas Fiscais (C170)"
            else:
                tab_text = record_type  # Use o nome padrão

            self.notebook.add(frame, text=tab_text)

            # Obter os nomes das colunas da tabela
            cursor.execute(f"PRAGMA table_info({record_type})")
            columns_info = cursor.fetchall()
            columns = [info[1] for info in columns_info]

            # Criar o Sheet dentro do frame
            sheet = Sheet(frame, show_row_index=False, show_top_left=False)
            sheet.pack(fill=tk.BOTH, expand=True)

            # Definir as colunas
            sheet.headers(columns)

            # Definir a altura da linha
            sheet.set_options(row_height=25)  # Ajuste o valor conforme necessário

            # Definir a fonte padrão
            default_font = ('Arial', 12, '')  # Fonte padrão
            sheet.set_options(font=default_font)

            # Habilitar bindings e opções
            sheet.enable_bindings(
                "single_select",
                "column_select",
                "row_select",
                "column_width_resize",
                "double_click_column_resize",
                "row_height_resize",
                "arrowkeys",
                "right_click_popup_menu",
                "rc_select",
                "rc_insert_row",
                "rc_delete_row",
                "rc_insert_column",
                "rc_delete_column",
                "copy",
                "cut",
                "paste",
                "delete",
                "undo",
                "edit_cell",
                "edit_header",
            )
            sheet.set_options(alternating_row_colors=True)

            # Obter os dados
            cursor.execute(f"SELECT * FROM {record_type}")
            records = cursor.fetchall()

            # Converter cada tupla em uma lista
            records = [list(record) for record in records]

            # Inserir os dados
            sheet.set_sheet_data(records)

            # Armazenar o sheet no dicionário
            self.data_views[record_type] = sheet

            # Vincular o evento 'create_cell_editor' ao método da classe
            sheet.extra_bindings("create_cell_editor", self.create_cell_editor)

            # Rastrear a aba ativa
            self.current_tab = record_type


    def create_cell_editor(self, row, col, value):
        """Forçar a criação de um editor de linha única (Entry) sem padding"""

        # Criar o Entry (editor) para a célula
        editor = tk.Entry(self.notebook, font=self.default_font, justify='left')

        # Inserir o valor da célula no editor
        editor.insert(0, value)

        # Configurar o Entry para não ter bordas e padding
        editor.configure(
            bd=0,                # Sem bordas
            highlightthickness=0,  # Sem destaque
            relief='flat'         # Estilo plano
        )

        # Posicionar o editor corretamente na célula
        editor.place(relx=0, rely=0, relheight=1, relwidth=1)

        # Vincular o evento de pressionamento de tecla para garantir que "Enter" finalize a edição
        editor.bind("<Return>", lambda event: self.end_edit_cell(row, col, editor))

        # Retornar o editor configurado
        return editor


    def end_edit_cell(self, row, col, editor):
        """Finalizar a edição da célula e salvar o valor atualizado"""
        new_value = editor.get()  # Pegar o novo valor do editor

        # Atualizar o valor da célula no Sheet
        # Usamos o tipo de registro atual (aba ativa)
        sheet = self.data_views[self.current_tab]
        sheet.set_cell_data(row, col, new_value)   # Atualizar o valor na célula

        editor.destroy()  # Remover o editor após salvar o valor

    def clear_notebook(self):
        # Remove todas as abas do notebook
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        # Limpa o dicionário de data views
        self.data_views.clear()

    def clear_table(self):
        self.clear_notebook()


def main():
    # Use ttkbootstrap para a janela principal
    root = ttk.Window(themename="flatly")
    app = SPEDApp(root)
    root.mainloop()


if __name__ == '__main__':
    multiprocessing.freeze_support()  # Necessário para Windows
    main()
