import os
import pandas as pd
import numpy as np

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView

# -------------------------
# Lógica de geração de SQL
# -------------------------

def carregar_arquivo_excel(file_name):
    """Carrega um arquivo Excel e retorna um DataFrame."""
    try:
        if not os.path.isabs(file_name):
            script_dir = os.path.dirname(os.path.abspath(__file__))
            file_name = os.path.join(script_dir, file_name)
        return pd.read_excel(file_name)
    except FileNotFoundError:
        print(f"Erro: Arquivo '{file_name}' não encontrado.")
        exit(1)

def formatar_valor_sql(valor, tipo):
    """Formata o valor para o SQL de acordo com o tipo."""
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

def gerar_update_custom(row, tabela, mappings, where_clause_text=None, where_mappings=None):
    """
    Gera comando SQL UPDATE.
    - mappings: lista de dicionários com chaves:
         'excel', 'excel_format', 'sql', 'sql_format', 'null'
    - where_clause_text: se definido, usa-o literalmente.
    - where_mappings: lista de dicionários para compor a cláusula WHERE.
    """
    set_clauses = []
    for mapping in mappings:
        excel_field = mapping['excel']
        sql_field = mapping['sql']
        excel_format = mapping['excel_format']
        sql_format = mapping['sql_format']
        null_value = mapping['null']
        
        if excel_field in row.index:
            value = row[excel_field]
        else:
            value = excel_field
        
        if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
            if null_value != "":
                value = null_value
                tipo = sql_format
            else:
                tipo = 'NULL'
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
            tipo = sql_format
        
        formatted_value = formatar_valor_sql(value, tipo)
        set_clauses.append(f"{sql_field} = {formatted_value}")
    
    if where_clause_text is not None and where_clause_text.strip() != "":
        where_clause = where_clause_text
    elif where_mappings is not None and len(where_mappings) > 0:
        conditions = []
        for mapping in where_mappings:
            excel_field = mapping['excel']
            sql_field = mapping['sql']
            excel_format = mapping['excel_format']
            sql_format = mapping['sql_format']
            null_value = mapping['null']
            
            if excel_field in row.index:
                value = row[excel_field]
            else:
                value = excel_field
            
            if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
                if null_value != "":
                    value = null_value
                    tipo = sql_format
                else:
                    tipo = 'NULL'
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
                tipo = sql_format
            
            formatted_value = formatar_valor_sql(value, tipo)
            conditions.append(f"{sql_field} = {formatted_value}")
        where_clause = " AND ".join(conditions)
    else:
        where_clause = ""
    
    if where_clause:
        return f"UPDATE {tabela} SET {', '.join(set_clauses)} WHERE {where_clause};"
    else:
        return f"UPDATE {tabela} SET {', '.join(set_clauses)};"

def gerar_update_or_insert_custom(row, tabela, mappings):
    """
    Gera comando SQL UPDATE OR INSERT.
    - mappings: lista de dicionários com as chaves definidas acima.
    """
    campos = []
    valores = []
    for mapping in mappings:
        excel_field = mapping['excel']
        sql_field = mapping['sql']
        excel_format = mapping['excel_format']
        sql_format = mapping['sql_format']
        null_value = mapping['null']
        
        if excel_field in row.index:
            value = row[excel_field]
        else:
            value = excel_field
        
        if pd.isna(value) or (isinstance(value, str) and value.strip() == ""):
            if null_value != "":
                value = null_value
                tipo = sql_format
            else:
                tipo = 'NULL'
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
            tipo = sql_format
        
        campos.append(sql_field)
        valores.append(formatar_valor_sql(value, tipo))
    return f"UPDATE OR INSERT INTO {tabela} ({', '.join(campos)}) VALUES ({', '.join(valores)});"

def salvar_sql(instrucoes_sql, output_file):
    """Salva as instruções SQL em um arquivo .sql."""
    with open(output_file, 'w', encoding='utf-8') as f:
        for instrucao in instrucoes_sql:
            f.write(instrucao + '\n')
    print(f"Instruções SQL geradas e salvas em {output_file}")

# -------------------------
# Componentes da Interface Kivy
# -------------------------

# Popup para seleção de arquivos
class FileChooserPopup(Popup):
    def __init__(self, callback, title="Selecione um arquivo", **kwargs):
        super(FileChooserPopup, self).__init__(**kwargs)
        self.title = title
        self.size_hint = (0.9, 0.9)
        self.callback = callback
        layout = BoxLayout(orientation='vertical')
        self.filechooser = FileChooserListView(filters=['*.xlsx', '*.*'])
        layout.add_widget(self.filechooser)
        btn_layout = BoxLayout(size_hint_y=None, height=40)
        select_btn = Button(text='Selecionar')
        select_btn.bind(on_release=self.select_file)
        cancel_btn = Button(text='Cancelar')
        cancel_btn.bind(on_release=self.dismiss)
        btn_layout.add_widget(select_btn)
        btn_layout.add_widget(cancel_btn)
        layout.add_widget(btn_layout)
        self.add_widget(layout)
    
    def select_file(self, instance):
        if self.filechooser.selection:
            selected = self.filechooser.selection[0]
            self.callback(selected)
            self.dismiss()

# Widget para cada linha de mapeamento (Tabela de Correlação)
class MappingRow(BoxLayout):
    def __init__(self, **kwargs):
        super(MappingRow, self).__init__(orientation='horizontal', size_hint_y=None, height=30, **kwargs)
        self.excel_input = TextInput(multiline=False)
        self.excel_format = Spinner(text='STRING', values=('STRING', 'INTEGER', 'FLOAT', 'BOOLEAN'), size_hint_x=0.3)
        self.sql_input = TextInput(multiline=False)
        self.sql_format = Spinner(text='STRING', values=('STRING', 'INTEGER', 'FLOAT', 'BOOLEAN'), size_hint_x=0.3)
        self.null_input = TextInput(multiline=False, size_hint_x=0.5)
        
        self.add_widget(self.excel_input)
        self.add_widget(self.excel_format)
        self.add_widget(self.sql_input)
        self.add_widget(self.sql_format)
        self.add_widget(self.null_input)
    
    def get_mapping(self):
        return {
            'excel': self.excel_input.text.strip(),
            'excel_format': self.excel_format.text.strip(),
            'sql': self.sql_input.text.strip(),
            'sql_format': self.sql_format.text.strip(),
            'null': self.null_input.text.strip()
        }

# Widget para a tabela de correlação com visualização semelhante a uma TableView
class MappingTable(BoxLayout):
    def __init__(self, **kwargs):
        # Define tamanho fixo para que não ocupe espaço demais
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', 250)
        super(MappingTable, self).__init__(orientation='vertical', **kwargs)
        header = GridLayout(cols=5, size_hint_y=None, height=30)
        header.add_widget(Label(text='Coluna Excel'))
        header.add_widget(Label(text='Formato Excel'))
        header.add_widget(Label(text='Coluna SQL'))
        header.add_widget(Label(text='Formato SQL'))
        header.add_widget(Label(text='Nulos/Vazios'))
        self.add_widget(header)
        self.scroll = ScrollView(size_hint=(1, None), height=200)
        self.rows_container = GridLayout(cols=1, spacing=2, size_hint_y=None)
        self.rows_container.bind(minimum_height=self.rows_container.setter('height'))
        self.scroll.add_widget(self.rows_container)
        self.add_widget(self.scroll)
        add_btn = Button(text='Adicionar Linha', size_hint_y=None, height=40)
        add_btn.bind(on_release=self.add_row)
        self.add_widget(add_btn)
        self.add_row()  # Inicia com uma linha
    
    def add_row(self, instance=None):
        row = MappingRow()
        self.rows_container.add_widget(row)
    
    def get_mappings(self):
        mappings = []
        for child in self.rows_container.children:
            mapping = child.get_mapping()
            if mapping['excel'] and mapping['sql']:
                mappings.append(mapping)
        return mappings

# Widget para cada linha do mapeamento da cláusula WHERE
class WhereMappingRow(BoxLayout):
    def __init__(self, **kwargs):
        super(WhereMappingRow, self).__init__(orientation='horizontal', size_hint_y=None, height=30, **kwargs)
        self.excel_input = TextInput(multiline=False)
        self.excel_format = Spinner(text='STRING', values=('STRING', 'INTEGER', 'FLOAT', 'BOOLEAN'), size_hint_x=0.3)
        self.sql_input = TextInput(multiline=False)
        self.sql_format = Spinner(text='STRING', values=('STRING', 'INTEGER', 'FLOAT', 'BOOLEAN'), size_hint_x=0.3)
        self.null_input = TextInput(multiline=False, size_hint_x=0.5)
        
        self.add_widget(self.excel_input)
        self.add_widget(self.excel_format)
        self.add_widget(self.sql_input)
        self.add_widget(self.sql_format)
        self.add_widget(self.null_input)
    
    def get_mapping(self):
        return {
            'excel': self.excel_input.text.strip(),
            'excel_format': self.excel_format.text.strip(),
            'sql': self.sql_input.text.strip(),
            'sql_format': self.sql_format.text.strip(),
            'null': self.null_input.text.strip()
        }

# Widget para a tabela de mapeamento da cláusula WHERE com tamanho fixo
class WhereMappingTable(BoxLayout):
    def __init__(self, **kwargs):
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', 200)
        super(WhereMappingTable, self).__init__(orientation='vertical', **kwargs)
        header = GridLayout(cols=5, size_hint_y=None, height=30)
        header.add_widget(Label(text='Coluna Excel'))
        header.add_widget(Label(text='Formato Excel'))
        header.add_widget(Label(text='Coluna SQL'))
        header.add_widget(Label(text='Formato SQL'))
        header.add_widget(Label(text='Nulos/Vazios'))
        self.add_widget(header)
        self.scroll = ScrollView(size_hint=(1, None), height=150)
        self.rows_container = GridLayout(cols=1, spacing=2, size_hint_y=None)
        self.rows_container.bind(minimum_height=self.rows_container.setter('height'))
        self.scroll.add_widget(self.rows_container)
        self.add_widget(self.scroll)
        add_btn = Button(text='Adicionar Linha WHERE', size_hint_y=None, height=40)
        add_btn.bind(on_release=self.add_row)
        self.add_widget(add_btn)
        self.add_row()
    
    def add_row(self, instance=None):
        row = WhereMappingRow()
        self.rows_container.add_widget(row)
    
    def get_mappings(self):
        mappings = []
        for child in self.rows_container.children:
            mapping = child.get_mapping()
            if mapping['excel'] and mapping['sql']:
                mappings.append(mapping)
        return mappings

# -------------------------
# Interface Principal
# -------------------------

class SQLMapperInterface(App):
    def build(self):
        root = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Seção: Seleção do arquivo Excel
        file_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        self.excel_path = TextInput(hint_text='Caminho do arquivo Excel', readonly=True)
        file_btn = Button(text='Selecionar', size_hint_x=0.3)
        file_btn.bind(on_release=self.select_excel_file)
        file_layout.add_widget(self.excel_path)
        file_layout.add_widget(file_btn)
        root.add_widget(file_layout)
        
        # Seção: Nome da Tabela SQL
        tabela_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        tabela_layout.add_widget(Label(text='Tabela SQL:', size_hint_x=0.3))
        self.tabela_input = TextInput(text='PRODUTOS_ICMS_INTER')
        tabela_layout.add_widget(self.tabela_input)
        root.add_widget(tabela_layout)
        
        # Seção: Seleção do Tipo de SQL via Radio Buttons
        sql_type_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        sql_type_layout.add_widget(Label(text='Tipo de SQL:', size_hint_x=0.3))
        self.sql_update_btn = ToggleButton(text='UPDATE', group='sql_type', state='down')
        self.sql_update_or_insert_btn = ToggleButton(text='UPDATE OR INSERT', group='sql_type')
        sql_type_layout.add_widget(self.sql_update_btn)
        sql_type_layout.add_widget(self.sql_update_or_insert_btn)
        root.add_widget(sql_type_layout)
        
        # Seção: Tabela de Correlação (Mapping)
        root.add_widget(Label(text='Tabela de Correlação'))
        self.mapping_table = MappingTable()
        root.add_widget(self.mapping_table)
        
        # Seção: Seleção do Tipo de Cláusula WHERE via Radio Buttons
        where_type_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        where_type_layout.add_widget(Label(text='Tipo de Cláusula WHERE:', size_hint_x=0.5))
        self.where_defined_btn = ToggleButton(text='Definido', group='where_type', state='down')
        self.where_columns_btn = ToggleButton(text='Colunas', group='where_type')
        self.where_defined_btn.bind(on_release=self.update_where_area)
        self.where_columns_btn.bind(on_release=self.update_where_area)
        where_type_layout.add_widget(self.where_defined_btn)
        where_type_layout.add_widget(self.where_columns_btn)
        root.add_widget(where_type_layout)
        
        # Seção: Área para definir a cláusula WHERE
        self.where_area = BoxLayout(orientation='vertical', size_hint_y=None, height=100)
        self.where_defined = TextInput(hint_text='Exemplo: COLUNA_T = VALOR_A1')
        self.where_area.add_widget(self.where_defined)
        root.add_widget(self.where_area)
        
        # Seção: Seleção do local para salvar o SQL
        save_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        self.sql_path = TextInput(hint_text='Caminho para salvar o SQL', readonly=True)
        save_btn = Button(text='Selecionar', size_hint_x=0.3)
        save_btn.bind(on_release=self.select_save_file)
        save_layout.add_widget(self.sql_path)
        save_layout.add_widget(save_btn)
        root.add_widget(save_layout)
        
        # Seção: Botão EXECUTAR
        exec_btn = Button(text='EXECUTAR', size_hint_y=None, height=50)
        exec_btn.bind(on_release=self.execute_sql)
        root.add_widget(exec_btn)
        
        return root

    def select_excel_file(self, instance):
        popup = FileChooserPopup(callback=self.set_excel_path, title="Selecione o arquivo Excel")
        popup.open()
    
    def set_excel_path(self, path):
        self.excel_path.text = path

    def select_save_file(self, instance):
        popup = FileChooserPopup(callback=self.set_save_path, title="Selecione o arquivo para salvar")
        popup.open()
    
    def set_save_path(self, path):
        self.sql_path.text = path

    def update_where_area(self, instance):
        self.where_area.clear_widgets()
        if self.where_defined_btn.state == 'down':
            self.where_defined = TextInput(hint_text='Exemplo: COLUNA_T = VALOR_A1')
            self.where_area.add_widget(self.where_defined)
        else:
            self.where_mapping_table = WhereMappingTable()
            self.where_area.add_widget(self.where_mapping_table)

    def execute_sql(self, instance):
        excel_file = self.excel_path.text.strip()
        output_file = self.sql_path.text.strip()
        tabela = self.tabela_input.text.strip()
        tipo_sql = 'update' if self.sql_update_btn.state == 'down' else 'update_or_insert'
        
        mappings = self.mapping_table.get_mappings()
        if not mappings:
            print("Nenhum mapeamento definido.")
            return
        
        where_clause_text = None
        where_mappings = None
        if self.where_defined_btn.state == 'down':
            where_clause_text = self.where_defined.text.strip()
        else:
            where_mappings = self.where_mapping_table.get_mappings()
        
        try:
            df = carregar_arquivo_excel(excel_file)
        except Exception as e:
            print(f'Erro ao carregar o Excel: {e}')
            return
        
        instrucoes_sql = []
        for _, row in df.iterrows():
            if tipo_sql == 'update':
                try:
                    instrucao = gerar_update_custom(row, tabela, mappings, where_clause_text, where_mappings)
                except Exception as e:
                    print(f'Erro ao gerar UPDATE: {e}')
                    return
            else:
                instrucao = gerar_update_or_insert_custom(row, tabela, mappings)
            instrucoes_sql.append(instrucao)
        
        salvar_sql(instrucoes_sql, output_file)
        print("Processo concluído!")

if __name__ == '__main__':
    SQLMapperInterface().run()
