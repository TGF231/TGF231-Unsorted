# main.py

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox
from database import create_connection, create_tables
from scripts import load_sped_file #type: ignore
import multiprocessing


class SPEDApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SPED Tools")
        self.root.geometry("800x600")  # Define o tamanho inicial da janela
        # Impede o redimensionamento automático
        #self.root.resizable(False, False)
        self.db_file = "sped.db"
        self.conn = create_connection(self.db_file)
        create_tables(self.conn)
        self.create_widgets()
        

    def create_widgets(self):
        # Frame para os botões
        button_frame = ttk.Frame(self.root)
        button_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        # Botão para carregar o arquivo SPED
        load_button = ttk.Button(
            button_frame, text="Carregar SPED", command=self.load_sped)
        load_button.pack(side=tk.LEFT)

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

        # Notebook para as abas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Dicionário para armazenar as Treeviews de cada aba
        self.treeviews = {}


    def load_sped(self):
        # Abrir diálogo para selecionar o arquivo SPED
        file_path = filedialog.askopenfilename(title="Selecione o arquivo SPED", filetypes=[
                                               ("Arquivos TXT", "*.txt"), ("Todos os Arquivos", "*.*")])
        if file_path:
            # Desabilitar botões
            self.run_button['state'] = 'disabled'
            self.load_button['state'] = 'disabled' #type: ignore

            # Limpar notebook e banco de dados
            self.clear_notebook()
            create_tables(self.conn)  # Recria as tabelas

            # Mostrar a barra de progresso
            self.progress.pack(side=tk.BOTTOM, fill=tk.X) #type: ignore
            self.progress.start()  # type: ignore

            # Criar um Pipe para comunicação entre processos
            parent_conn, child_conn = multiprocessing.Pipe()

            # Iniciar o processo filho para carregar o arquivo SPED
            self.process = multiprocessing.Process(
                target=load_sped_process, args=(file_path, child_conn)) #type: ignore
            self.process.start()

            # Monitorar o processo filho
            self.root.after(100, lambda: self.check_process(parent_conn)) #type: ignore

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
        else:
            messagebox.showerror(
                "Erro", f"Erro ao carregar o arquivo SPED: {error_msg}")

    def check_process(self, parent_conn):
        if parent_conn.poll():
            # Recebeu uma mensagem do processo filho
            msg = parent_conn.recv()
            if msg == 'success':
                self.on_load_complete(success=True)  # type: ignore
            elif msg.startswith('error:'):
                error_msg = msg[6:]
                self.on_load_complete(
                    success=False, error_msg=error_msg)  # type: ignore
        else:
            # Continuar monitorando
            self.root.after(100, lambda: self.check_process(parent_conn))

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
        # Adicione outros tipos conforme necessário
        valid_tables = set(record_types) & {'C100', 'C170'}

        for record_type in valid_tables:
            # Criar uma aba para cada tipo de registro
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=record_type)
            # Obter os nomes das colunas da tabela
            cursor.execute(f"PRAGMA table_info({record_type})")
            columns_info = cursor.fetchall()
            columns = [info[1]
                       for info in columns_info]  # info[1] é o nome da coluna

            # Criar a Treeview dentro do frame
            tree = ttk.Treeview(frame, columns=columns, show='headings')
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100, anchor='center',
                            stretch=False)  # Definir stretch=False

            # Configurar as barras de rolagem
            h_scrollbar = ttk.Scrollbar(
                frame, orient=tk.HORIZONTAL, command=tree.xview)
            v_scrollbar = ttk.Scrollbar(
                frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(xscrollcommand=h_scrollbar.set,
                           yscrollcommand=v_scrollbar.set)

            # Layout usando grid
            tree.grid(row=0, column=0, sticky='nsew')
            v_scrollbar.grid(row=0, column=1, sticky='ns')
            h_scrollbar.grid(row=1, column=0, sticky='ew')

            # Configurar a expansão do frame
            frame.grid_rowconfigure(0, weight=1)
            frame.grid_columnconfigure(0, weight=1)

            # Armazenar a Treeview no dicionário
            self.treeviews[record_type] = tree

            # Recuperar e inserir os dados na Treeview
            cursor.execute(f"SELECT * FROM {record_type}")
            records = cursor.fetchall()
            for record in records:
                tree.insert('', tk.END, values=record)


    def clear_notebook(self):
        # Remove todas as abas do notebook
        for tab in self.notebook.tabs():
            self.notebook.forget(tab)
        # Limpa o dicionário de treeviews
        self.treeviews.clear()

    def clear_table(self):
        self.clear_notebook()


def main():
    root = tk.Tk()
    app = SPEDApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
