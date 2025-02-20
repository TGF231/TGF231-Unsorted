import os
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter.filedialog as fd
import pandas as pd
import numpy as np

# Funções de processamento

def carregar_arquivo_excel(file_name):
    try:
        if not os.path.isabs(file_name):
            file_name = os.path.join(os.getcwd(), file_name)
        return pd.read_excel(file_name)
    except Exception as e:
        print(f"Erro: {e}")
        return None

def inferir_tipo_dado(valor):
    if pd.isna(valor):
        return 'NULL'
    elif isinstance(valor, (int, np.integer)):
        return 'INTEGER'
    elif isinstance(valor, (float, np.floating)):
        return 'FLOAT'
    elif isinstance(valor, str):
        return 'STRING'
    elif isinstance(valor, bool):
        return 'BOOLEAN'
    else:
        return 'STRING'

def formatar_valor_sql(valor, tipo):
    if tipo.upper() == 'NULL':
        return 'NULL'
    elif tipo.upper() == 'INTEGER':
        try:
            return str(int(valor))
        except:
            return 'NULL'
    elif tipo.upper() == 'FLOAT':
        try:
            return str(float(valor))
        except:
            return 'NULL'
    elif tipo.upper() == 'STRING':
        return "'" + str(valor).replace("'", "''") + "'"
    elif tipo.upper() == 'BOOLEAN':
        return '1' if valor else '0'
    else:
        return "'" + str(valor) + "'"

def generate_where_clause(row, where_mapping):
    conditions = []
    for m in where_mapping:
        excel_col = m['excel']
        sql_col = m['sql']
        excel_format = m['excel_format']
        sql_format = m['sql_format']
        null_val = m['null']
        if excel_col in row.index:
            value = row[excel_col]
        else:
            value = excel_col
        if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
            if null_val != "":
                value = null_val
                value_type = sql_format
            else:
                value_type = 'NULL'
        else:
            try:
                if excel_format.upper() == 'INTEGER':
                    value = int(value)
                elif excel_format.upper() == 'FLOAT':
                    value = float(value)
                elif excel_format.upper() == 'BOOLEAN':
                    value = bool(value)
                else:
                    value = str(value)
            except Exception:
                value = str(value)
            value_type = sql_format
        formatted_value = formatar_valor_sql(value, value_type)
        conditions.append(f"{sql_col} = {formatted_value}")
    return " AND ".join(conditions)

def generate_sql_command(row, tabela, mapping, sql_type, where_mode, manual_where, where_mapping):
    if sql_type == "UPDATE":
        set_clauses = []
        key_col = mapping[0]['sql'] if mapping else None
        for m in mapping:
            excel_col = m['excel']
            sql_col = m['sql']
            excel_format = m['excel_format']
            sql_format = m['sql_format']
            null_val = m['null']
            if excel_col in row.index:
                value = row[excel_col]
            else:
                value = excel_col
            if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
                if null_val != "":
                    value = null_val
                    value_type = sql_format
                else:
                    value_type = 'NULL'
            else:
                try:
                    if excel_format.upper() == 'INTEGER':
                        value = int(value)
                    elif excel_format.upper() == 'FLOAT':
                        value = float(value)
                    elif excel_format.upper() == 'BOOLEAN':
                        value = bool(value)
                    else:
                        value = str(value)
                except Exception:
                    value = str(value)
                value_type = sql_format
            formatted_value = formatar_valor_sql(value, value_type)
            # Considera a primeira coluna SQL como chave para WHERE se não for substituída
            if sql_col == key_col:
                key_condition = f"{sql_col} = {formatted_value}"
            else:
                set_clauses.append(f"{sql_col} = {formatted_value}")
        if where_mode == "Fixo" and manual_where.strip() != "":
            where_clause = manual_where
        elif where_mode == "Colunas" and where_mapping:
            where_clause = generate_where_clause(row, where_mapping)
        else:
            where_clause = key_condition if key_col else ""
        return f"UPDATE {tabela} SET {', '.join(set_clauses)} WHERE {where_clause};"
    else:
        campos = []
        valores = []
        for m in mapping:
            excel_col = m['excel']
            sql_col = m['sql']
            excel_format = m['excel_format']
            sql_format = m['sql_format']
            null_val = m['null']
            if excel_col in row.index:
                value = row[excel_col]
            else:
                value = excel_col
            if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
                if null_val != "":
                    value = null_val
                    value_type = sql_format
                else:
                    value_type = 'NULL'
            else:
                try:
                    if excel_format.upper() == 'INTEGER':
                        value = int(value)
                    elif excel_format.upper() == 'FLOAT':
                        value = float(value)
                    elif excel_format.upper() == 'BOOLEAN':
                        value = bool(value)
                    else:
                        value = str(value)
                except Exception:
                    value = str(value)
                value_type = sql_format
            campos.append(sql_col)
            valores.append(formatar_valor_sql(value, value_type))
        return f"UPDATE OR INSERT INTO {tabela} ({', '.join(campos)}) VALUES ({', '.join(valores)});"

# Componentes da interface usando tkinterbootstrap

class MappingTable(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        headers = ["Coluna Excel", "Formato Excel", "Coluna SQL", "Formato SQL", "Nulos ou Vazios"]
        for j, header in enumerate(headers):
            lbl = ttk.Label(self, text=header, bootstyle="info")
            lbl.grid(row=0, column=j, padx=5, pady=2)
        self.rows = []
        self.add_row()  # Linha inicial
        btn = ttk.Button(self, text="Adicionar Linha", command=self.add_row, bootstyle="primary")
        btn.grid(row=999, column=0, columnspan=5, pady=5)
    
    def add_row(self):
        row_index = len(self.rows) + 1
        entries = {}
        entries['excel'] = ttk.Entry(self)
        entries['excel'].grid(row=row_index, column=0, padx=5, pady=2)
        entries['excel_format'] = ttk.Combobox(self, values=["TEXTO", "INTEIRO", "DECIMAL", "TRUE/FALSE"], state="readonly")
        entries['excel_format'].set("TEXTO")
        entries['excel_format'].grid(row=row_index, column=1, padx=5, pady=2)
        entries['sql'] = ttk.Entry(self)
        entries['sql'].grid(row=row_index, column=2, padx=5, pady=2)
        entries['sql_format'] = ttk.Combobox(self, values=["TEXTO", "INTEIRO", "DECIMAL", "TRUE/FALSE"], state="readonly")
        entries['sql_format'].set("TEXTO")
        entries['sql_format'].grid(row=row_index, column=3, padx=5, pady=2)
        entries['null'] = ttk.Entry(self)
        entries['null'].grid(row=row_index, column=4, padx=5, pady=2)
        self.rows.append(entries)
    
    def get_mappings(self):
        mapping_list = []
        for entries in self.rows:
            excel = entries['excel'].get().strip()
            sql = entries['sql'].get().strip()
            if excel and sql:
                mapping_list.append({
                    'excel': excel,
                    'excel_format': entries['excel_format'].get().strip(),
                    'sql': sql,
                    'sql_format': entries['sql_format'].get().strip(),
                    'null': entries['null'].get().strip()
                })
        return mapping_list

class WhereMappingTable(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        headers = ["Coluna Tabela", "Dados Tabela", "Coluna SQL", "Formato SQL", "Nulos ou Vazios"]
        for j, header in enumerate(headers):
            lbl = ttk.Label(self, text=header, bootstyle="info")
            lbl.grid(row=0, column=j, padx=5, pady=2)
        self.rows = []
        self.add_row()
        btn = ttk.Button(self, text="Adicionar", command=self.add_row, bootstyle="primary")
        btn.grid(row=999, column=0, columnspan=5, pady=5)
    
    def add_row(self):
        row_index = len(self.rows) + 1
        entries = {}
        entries['excel'] = ttk.Entry(self)
        entries['excel'].grid(row=row_index, column=0, padx=5, pady=2)
        entries['excel_format'] = ttk.Combobox(self, values=["STRING", "INTEGER", "FLOAT", "BOOLEAN"], state="readonly")
        entries['excel_format'].set("STRING")
        entries['excel_format'].grid(row=row_index, column=1, padx=5, pady=2)
        entries['sql'] = ttk.Entry(self)
        entries['sql'].grid(row=row_index, column=2, padx=5, pady=2)
        entries['sql_format'] = ttk.Combobox(self, values=["STRING", "INTEGER", "FLOAT", "BOOLEAN"], state="readonly")
        entries['sql_format'].set("STRING")
        entries['sql_format'].grid(row=row_index, column=3, padx=5, pady=2)
        entries['null'] = ttk.Entry(self)
        entries['null'].grid(row=row_index, column=4, padx=5, pady=2)
        self.rows.append(entries)
    
    def get_mappings(self):
        mapping_list = []
        for entries in self.rows:
            excel = entries['excel'].get().strip()
            sql = entries['sql'].get().strip()
            if excel and sql:
                mapping_list.append({
                    'excel': excel,
                    'excel_format': entries['excel_format'].get().strip(),
                    'sql': sql,
                    'sql_format': entries['sql_format'].get().strip(),
                    'null': entries['null'].get().strip()
                })
        return mapping_list

class Application(ttk.Window):
    def __init__(self):
        super().__init__(themename="darkly")
        self.title("Conversor Excel para SQL")
        self.geometry("700x400")
        
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=BOTH, expand=YES, padx=10, pady=10)
        
        # Seleção do arquivo Excel
        file_frame = ttk.Frame(main_frame)
        file_frame.pack(fill=X, pady=5)
        ttk.Label(file_frame, text="Tabela (XLSX):").pack(side=LEFT)
        self.excel_path_var = tk.StringVar()
        excel_entry = ttk.Entry(file_frame, textvariable=self.excel_path_var, state="readonly")
        excel_entry.pack(side=LEFT, fill=X, expand=YES, padx=5)
        ttk.Button(file_frame, text="Selecionar", command=self.select_excel_file, bootstyle="primary").pack(side=LEFT)
        
        # Seleção do tipo de SQL
        sql_type_frame = ttk.Frame(main_frame)
        sql_type_frame.pack(fill=X, pady=5)
        ttk.Label(sql_type_frame, text="Comando:").pack(side=LEFT)
        self.sql_type_var = tk.StringVar(value="UPDATE")
        ttk.Radiobutton(sql_type_frame, text="UPDATE", variable=self.sql_type_var, value="UPDATE").pack(side=LEFT, padx=5)
        ttk.Radiobutton(sql_type_frame, text="UPDATE OR INSERT", variable=self.sql_type_var, value="UPDATE OR INSERT").pack(side=LEFT, padx=5)
        
        # Tabela de correlação (Mapping)
        mapping_label = ttk.Label(main_frame, text="Colunas", font=("Century Gothic", 12, "bold"))
        mapping_label.pack(fill=X, pady=5)
        self.mapping_table = MappingTable(main_frame)
        self.mapping_table.pack(fill=X, pady=5)
        
        # Seleção do tipo de cláusula WHERE via radio buttons
        where_type_frame = ttk.Frame(main_frame)
        where_type_frame.pack(fill=X, pady=5)
        ttk.Label(where_type_frame, text="Cláusula WHERE:").pack(side=LEFT)
        self.where_mode_var = tk.StringVar(value="Fixo")
        ttk.Radiobutton(where_type_frame, text="Fixo", variable=self.where_mode_var, value="Fixo", command=self.update_where_area).pack(side=LEFT, padx=5)
        ttk.Radiobutton(where_type_frame, text="Colunas", variable=self.where_mode_var, value="Colunas", command=self.update_where_area).pack(side=LEFT, padx=5)
        
        # Área para cláusula WHERE
        self.where_area_frame = ttk.Frame(main_frame)
        self.where_area_frame.pack(fill=X, pady=5)
        self.where_defined_text = ttk.Entry(self.where_area_frame)
        self.where_defined_text.pack(fill=X, pady=5)
        
        # Seleção do local para salvar SQL
        output_frame = ttk.Frame(main_frame)
        output_frame.pack(fill=X, pady=5)
        ttk.Label(output_frame, text="Selecione o local para salvar o SQL:").pack(side=LEFT)
        self.sql_output_var = tk.StringVar()
        output_entry = ttk.Entry(output_frame, textvariable=self.sql_output_var, state="readonly")
        output_entry.pack(side=LEFT, fill=X, expand=YES, padx=5)
        ttk.Button(output_frame, text="Selecionar", command=self.select_output_file, bootstyle="primary").pack(side=LEFT)
        
        # Botão EXECUTAR
        exec_button = ttk.Button(main_frame, text="EXECUTAR", command=self.execute_process, bootstyle="success")
        exec_button.pack(pady=10)
    
    def select_excel_file(self):
        filename = fd.askopenfilename(filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")])
        if filename:
            self.excel_path_var.set(filename)
    
    def select_output_file(self):
        filename = fd.asksaveasfilename(defaultextension=".sql", filetypes=[("SQL files", "*.sql"), ("All files", "*.*")])
        if filename:
            self.sql_output_var.set(filename)
    
    def update_where_area(self):
        for widget in self.where_area_frame.winfo_children():
            widget.destroy()
        if self.where_mode_var.get() == "Fixo":
            self.where_defined_text = ttk.Entry(self.where_area_frame)
            self.where_defined_text.pack(fill=X, pady=5)
        else:
            self.where_mapping_table = WhereMappingTable(self.where_area_frame)
            self.where_mapping_table.pack(fill=X, pady=5)
    
    def execute_process(self):
        excel_file = self.excel_path_var.get().strip()
        output_file = self.sql_output_var.get().strip()
        tabela = "PRODUTOS_ICMS_INTER"  # Nome fixo; pode ser transformado em campo editável
        sql_type = self.sql_type_var.get().strip()
        mapping = self.mapping_table.get_mappings()
        if not mapping:
            print("Nenhum mapeamento Fixo na Tabela de Correlação!")
            return
        if self.where_mode_var.get() == "Fixo":
            manual_where = self.where_defined_text.get().strip()
            where_mapping = None
        else:
            manual_where = ""
            where_mapping = self.where_mapping_table.get_mappings()
        df = carregar_arquivo_excel(excel_file)
        if df is None:
            print("Erro ao carregar o arquivo Excel.")
            return
        instructions = []
        for index, row in df.iterrows():
            if sql_type.upper() == "UPDATE":
                command = generate_sql_command(row, tabela, mapping, "UPDATE", self.where_mode_var.get(), manual_where, where_mapping)
            else:
                command = generate_sql_command(row, tabela, mapping, "UPDATE OR INSERT", self.where_mode_var.get(), manual_where, where_mapping)
            instructions.append(command)
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                for instr in instructions:
                    f.write(instr + "\n")
            print(f"Instruções SQL geradas e salvas em {output_file}")
        except Exception as e:
            print(f"Erro ao salvar o arquivo: {e}")

if __name__ == "__main__":
    app = Application()
    app.mainloop()
