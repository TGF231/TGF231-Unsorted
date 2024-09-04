import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, StringVar, OptionMenu
import os

# Função para abrir a janela de seleção de arquivo
def selecionar_arquivo():
    arquivo_selecionado = filedialog.askopenfilename(
        title="Selecione o arquivo Excel",
        filetypes=[("Excel files", "*.xls;*.xlsx")]
    )
    if arquivo_selecionado:
        excel_file_var.set(arquivo_selecionado)
        carregar_colunas(arquivo_selecionado)
    else:
        messagebox.showwarning("Atenção", "Nenhum arquivo selecionado.")

# Função para carregar as colunas do arquivo Excel
def carregar_colunas(arquivo):
    try:
        # Especifica o engine para leitura do arquivo Excel e força a leitura como strings
        df = pd.read_excel(arquivo, engine='xlrd' if arquivo.endswith('.xls') else 'openpyxl', dtype=str)
        colunas = list(df.columns)
        key_column_var.set('')
        column_to_update_var.set('')
        key_column_menu['menu'].delete(0, 'end')
        column_to_update_menu['menu'].delete(0, 'end')
        for col in colunas:
            key_column_menu['menu'].add_command(label=col, command=tk._setit(key_column_var, col))
            column_to_update_menu['menu'].add_command(label=col, command=tk._setit(column_to_update_var, col))
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao carregar colunas: {e}")

# Função para gerar comandos SQL
def gerar_comandos_sql():
    arquivo = excel_file_var.get()
    if not arquivo:
        messagebox.showwarning("Atenção", "Selecione um arquivo Excel.")
        return
    
    tabela = table_name_entry.get()
    chave = key_column_var.get()
    coluna = column_to_update_var.get()
    
    if not tabela or not chave or not coluna:
        messagebox.showwarning("Atenção", "Preencha todos os campos.")
        return
    
    try:
        df = pd.read_excel(arquivo, engine='xlrd' if arquivo.endswith('.xls') else 'openpyxl', dtype=str)
        sql_statements = []
        for index, row in df.iterrows():
            key_value = row[chave]  # Valor da chave primária
            update_value = row[coluna]  # Novo valor para a coluna a ser atualizada
            
            if pd.isna(update_value) or update_value.strip() == '':
                # Se o valor estiver vazio, gera o comando SET NULL
                sql = f"UPDATE {tabela} SET {coluna} = NULL WHERE {chave} = '{key_value}';"
            else:
                # Caso contrário, gera o comando UPDATE com o valor
                sql = f"UPDATE {tabela} SET {coluna} = '{update_value}' WHERE {chave} = '{key_value}';"
            
            sql_statements.append(sql)

        # Define o nome do arquivo com base na coluna a ser atualizada
        nome_arquivo = f'update_commands_{coluna}.sql'
        with open(nome_arquivo, 'w') as file:
            for statement in sql_statements:
                file.write(statement + '\n')

        messagebox.showinfo("Sucesso", f"Comandos SQL gerados e salvos em '{nome_arquivo}'")
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao gerar comandos SQL: {e}")

# Interface Tkinter
root = tk.Tk()
root.title("Gerador de Comandos SQL UPDATE para Firebird 2.5")

# Variáveis Tkinter
excel_file_var = StringVar()
key_column_var = StringVar()
column_to_update_var = StringVar()

# Layout da Interface
frame = tk.Frame(root, padx=10, pady=10)
frame.pack()

# Seleção do Arquivo Excel
tk.Label(frame, text="Arquivo Excel:").grid(row=0, column=0, sticky='e')
excel_entry = tk.Entry(frame, textvariable=excel_file_var, width=50)
excel_entry.grid(row=0, column=1, padx=5)
tk.Button(frame, text="Selecionar", command=selecionar_arquivo).grid(row=0, column=2, padx=5)

# Nome da Tabela
tk.Label(frame, text="Nome da Tabela:").grid(row=1, column=0, sticky='e')
table_name_entry = tk.Entry(frame, width=50)
table_name_entry.grid(row=1, column=1, padx=5)

# Coluna Chave
tk.Label(frame, text="Coluna Chave:").grid(row=2, column=0, sticky='e')
key_column_menu = OptionMenu(frame, key_column_var, '')
key_column_menu.grid(row=2, column=1, padx=5, sticky='w')

# Coluna a Ser Atualizada
tk.Label(frame, text="Coluna para Atualizar:").grid(row=3, column=0, sticky='e')
column_to_update_menu = OptionMenu(frame, column_to_update_var, '')
column_to_update_menu.grid(row=3, column=1, padx=5, sticky='w')

# Botão para Gerar os Comandos SQL
tk.Button(frame, text="Gerar Comandos SQL", command=gerar_comandos_sql).grid(row=4, columnspan=3, pady=10)

# Executa a interface
root.mainloop()
