# main.py

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox
import os
from database import create_connection, create_tables
from scripts import load_sped_file #type: ignore


class SPEDApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SPED Tools")
        self.db_file = "spedtest.db"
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

        self.run_button = ttk.Button(button_frame, text="Executar Script", command=self.run_script)
        self.run_button.pack(side=tk.LEFT)
        self.run_button['state'] = 'disabled'  # Desabilita o botão inicialmente

        # Frame para a tabela
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Criar a árvore para exibir a tabela
        self.tree = ttk.Treeview(table_frame, columns=('ID', 'Tipo', 'Conteúdo'), show='headings')
        self.tree.heading('ID', text='ID')
        self.tree.heading('Tipo', text='Tipo')
        self.tree.heading('Conteúdo', text='Conteúdo')
        self.tree.column('ID', width=50)
        self.tree.column('Tipo', width=50)
        self.tree.column('Conteúdo', width=500)
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Eventos para tornar a árvore editável
        self.tree.bind('<Double-1>', self.on_double_click)
    
    def on_double_click(self, event):
        item_id = self.tree.focus()
        column = self.tree.identify_column(event.x)
        column_index = int(column.replace('#', '')) - 1
        if column_index >= 0:
            # Obter os valores da linha selecionada
            values = self.tree.item(item_id, 'values')
            record_id = values[0]
            record_type = values[1]
            self.edit_item(item_id, column_index, record_id, record_type)
    
    def edit_item(self, item_id, column_index, record_id, record_type):
        x, y, width, height = self.tree.bbox(item_id, f'#{column_index+1}')
        entry = tk.Entry(self.tree)
        entry.place(x=x, y=y, width=width, height=height)
        current_value = self.tree.item(item_id, 'values')[column_index]
        entry.insert(0, current_value)
        entry.focus_set()

        def on_focus_out(event):
            new_value = entry.get()
            self.tree.set(item_id, column=f'#{column_index+1}', value=new_value)
            entry.destroy()
            # Atualizar no banco de dados
            self.update_record(record_id, record_type, column_index, new_value)

        entry.bind('<FocusOut>', on_focus_out)

    def update_record(self, record_id, record_type, column_index, new_value):
        if column_index == 2:
            # Atualizar o conteúdo do registro específico
            # Aqui você precisará implementar a lógica para atualizar o campo correto
            # Isso varia dependendo do tipo de registro
            # Por simplicidade, vamos exibir uma mensagem informando que a edição não está implementada
            messagebox.showinfo("Aviso", "Edição de registros não implementada.")
        else:
            # Não permitir edição dos outros campos (ID e Tipo)
            messagebox.showwarning("Aviso", "Não é possível editar este campo.")


    def load_sped(self):
        # Abrir diálogo para selecionar o arquivo SPED
        file_path = filedialog.askopenfilename(title="Selecione o arquivo SPED", filetypes=[
                                               ("SPED", "*.txt"), ("Todos os Arquivos", "*.*")])
        if file_path:
            # Limpar tabela e banco de dados
            self.clear_table()
            # Recriar as tabelas
            create_tables(self.conn)
            # Carregar o arquivo SPED
            load_sped_file(file_path, self.conn)
            messagebox.showinfo("Sucesso", "Arquivo SPED carregado com sucesso.")
            # Habilita o botão após carregar o arquivo
            self.run_button['state'] = 'normal'


    def run_script(self):
        script_name = self.script_var.get()
        if script_name == 'Gerar Tabela Editável':
            self.display_records()
        else:
            messagebox.showwarning("Aviso", "Script não implementado.")


    def display_records(self):
        self.clear_table()
        cursor = self.conn.cursor()
        # Recuperar os registros mantendo a ordem
        cursor.execute(
            "SELECT id, record_type, parent_id FROM hierarchy ORDER BY order_id")
        records = cursor.fetchall()
        # Adicione outros nomes de tabelas válidas conforme necessário
        valid_tables = {'C100', 'C170'}
        for record in records:
            record_id, record_type, parent_id = record
            # Verificar se record_type é um nome de tabela válido
            if record_type in valid_tables:
                # Obter os campos específicos do registro
                cursor.execute(
                    f"SELECT * FROM {record_type} WHERE ID = ?", (record_id,))
                record_data = cursor.fetchone()
                if record_data:
                    # Convertendo os dados do registro em uma string para exibição
                    record_fields = record_data[1:]  # Ignora o campo ID
                    record_content = ', '.join(str(field)
                    for field in record_fields)
                    display_data = [record_id, record_type, record_content]
                    self.tree.insert('', tk.END, values=display_data)
                else:
                    # Caso não haja dados específicos, exibir apenas ID e Tipo
                    display_data = [record_id, record_type, '']
                    self.tree.insert('', tk.END, values=display_data)
            else:
                # Tratar tipos de registro inválidos
                display_data = [record_id, record_type,
                                'Tipo de registro desconhecido']
                self.tree.insert('', tk.END, values=display_data)

    def clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)


def main():
    root = tk.Tk()
    app = SPEDApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
