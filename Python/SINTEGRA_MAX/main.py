import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import json
import os
import csv
from typing import Dict, Any

script_path = os.path.abspath(os.path.dirname(__file__))

def load_image(image_path: str, size: tuple = (24, 24)) -> ImageTk.PhotoImage:
    img = Image.open(image_path)
    img = img.resize(size, Image.Resampling.LANCZOS)  # Use Image.Resampling.LANCZOS
    return ImageTk.PhotoImage(img)

def load_structure() -> Dict[str, Any]:
    try:
        with open(os.path.join(script_path, 'estruturas.json'), 'r', encoding='utf-8') as f:
            structures: Dict[str, Any] = json.load(f)
        return structures
    except FileNotFoundError:
        messagebox.showerror("Erro", "Arquivo 'estruturas.json' não encontrado.")
        root.destroy()
        return {}
    except json.JSONDecodeError:
        messagebox.showerror("Erro", "Erro ao decodificar 'estruturas.json'. Verifique o formato do arquivo.")
        root.destroy()
        return {}

def load_key_fields() -> Dict[str, str]:
    key_fields = {}
    try:
        with open(os.path.join(script_path, 'campos_chave.csv'), 'r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            for row in reader:
                if len(row) == 2:
                    record_type, key_field = row
                    key_fields[record_type] = key_field
    except FileNotFoundError:
        messagebox.showerror("Erro", "Arquivo 'campos_chave.csv' não encontrado.")
        root.destroy()
    return key_fields

def select_file():
    file_path = filedialog.askopenfilename(filetypes=[("Sintegra Files", "*.txt")])
    if file_path:
        file_path_label.config(text=file_path)
        display_records_in_tabs(file_path, structures, key_fields)

def extract_field_value(record: str, field: Dict[str, Any]) -> str:
    start = field['inicio'] - 1
    end = field['fim']
    return record[start:end].strip()

def display_records_in_tabs(file_path: str, structures: Dict[str, Any], key_fields: Dict[str, str]):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            records = file.readlines()

        record_dict = {}
        for line in records:
            record_type = line[0:2]
            if record_type not in structures:
                continue
            if record_type not in record_dict:
                record_dict[record_type] = []
            record_dict[record_type].append(line.strip())

        for record_type, lines in record_dict.items():
            tab = ttk.Frame(tab_control)
            tab_control.add(tab, text=f"Registro {record_type}")

            # Criar o Frame principal para o conteúdo da aba
            tab_content_frame = tk.Frame(tab)
            tab_content_frame.pack(fill="both", expand=True, padx=10, pady=10)

            if record_type == "50":
                # Criar o Frame para os labels de título
                labels_title_frame = tk.Frame(tab_content_frame)
                labels_title_frame.pack(side="left", fill="y", padx=5)

                # Adicionar Labels com os títulos Número, Série e Modelo
                tk.Label(labels_title_frame, text="Número", anchor="w", bg="#e0e0e0", relief="solid", borderwidth=1, padx=5, pady=5).grid(row=0, column=0, sticky="w")
                tk.Label(labels_title_frame, text="Série", anchor="w", bg="#e0e0e0", relief="solid", borderwidth=1, padx=5, pady=5).grid(row=1, column=0, sticky="w")
                tk.Label(labels_title_frame, text="Modelo", anchor="w", bg="#e0e0e0", relief="solid", borderwidth=1, padx=5, pady=5).grid(row=2, column=0, sticky="w")

                # Criar o Frame para os labels de valores e o seletor
                info_selector_frame = tk.Frame(tab_content_frame)
                info_selector_frame.pack(side="left", fill="y", padx=5)

                # Adicionar Labels com os valores Número, Série e Modelo
                number_label = tk.Label(info_selector_frame, text="Número: ", anchor="w", bg="#e0e0e0", relief="solid", borderwidth=1, padx=5, pady=5)
                number_label.grid(row=0, column=0, sticky="w")

                serie_label = tk.Label(info_selector_frame, text="Série: ", anchor="w", bg="#e0e0e0", relief="solid", borderwidth=1, padx=5, pady=5)
                serie_label.grid(row=1, column=0, sticky="w")

                modelo_label = tk.Label(info_selector_frame, text="Modelo: ", anchor="w", bg="#e0e0e0", relief="solid", borderwidth=1, padx=5, pady=5)
                modelo_label.grid(row=2, column=0, sticky="w")

                # Adicionar o seletor de registros
                key_field_name = key_fields.get(record_type, "Número")
                structure = structures[record_type]
                key_field = next((field for field in structure if field['nome'] == key_field_name), None)
                
                if key_field:
                    # Extrair valores do campo chave
                    key_values = [extract_field_value(line, key_field) for line in lines]
                    selected_record_var = tk.StringVar(value=key_values[0])
                    record_selector = tk.OptionMenu(info_selector_frame, selected_record_var, *key_values)
                    record_selector.config(width=50)  # Ajustar a largura do seletor
                    record_selector.grid(row=3, column=0, pady=10)  # Manter o seletor no topo

                    def update_info(*args):
                        selected_key_value = selected_record_var.get()
                        selected_record = next(line for line in lines if extract_field_value(line, key_field) == selected_key_value)
                        display_record_info(selected_record, structure, number_label, serie_label, modelo_label)  # Atualizar todos os labels de valor

                    selected_record_var.trace("w", update_info)
                    update_info()
                else:
                    # Exibir apenas um registro se não houver campo chave
                    display_record_info(lines[0], structures[record_type], number_label, serie_label, modelo_label)  # Atualizar todos os labels de valor

            else:
                info_label = tk.Label(tab_content_frame, text="", anchor="nw", justify="left", bg="#f0f0f0", relief="solid", borderwidth=1, padx=10, pady=10)
                info_label.pack(fill="both", expand=True)
                display_record_info(lines[0], structures[record_type], info_label, None, None)  # Passe None para os labels não aplicáveis

            # Armazenar referência ao info_label e ao Frame para usar na edição e cópia
            tab.info_label = info_label
            tab.info_frame = tab_content_frame  # Armazenar a referência ao Frame
            tab.entries = []  # Inicializa a lista de entradas para esta aba

    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao ler o arquivo:\n{e}")

def display_record_info(record: str, structure: Dict[str, Any], number_label: tk.Label, serie_label: tk.Label, modelo_label: tk.Label):
    try:
        for field in structure:
            start = field['inicio'] - 1
            end = field['fim']
            value = record[start:end].strip()
            if field['nome'] == "Número" and number_label:
                number_label.config(text=f"Número: {value}")
            elif field['nome'] == "Série" and serie_label:
                serie_label.config(text=f"Série: {value}")
            elif field['nome'] == "Modelo" and modelo_label:
                modelo_label.config(text=f"Modelo: {value}")
    except Exception as e:
        if number_label:
            number_label.config(text=f"Erro ao processar o registro:\n{e}")
        if serie_label:
            serie_label.config(text=f"Erro ao processar o registro:\n{e}")
        if modelo_label:
            modelo_label.config(text=f"Erro ao processar o registro:\n{e}")




def toggle_edit(info_label: tk.Label, button: tk.Button):
    if button.cget("image") == edit_icon:  # Se estiver no modo de visualização
        button.config(image=save_icon)
        entries = []
        # Criar campos de entrada a partir do texto do info_label
        for line in info_label.cget("text").splitlines():
            if ": " not in line:
                continue
            name, value = line.split(": ", 1)
            entry_frame = tk.Frame(info_label.master)
            entry_frame.pack(fill="x", pady=2)
            label = tk.Label(entry_frame, text=f"{name}:")
            label.pack(side="left", padx=5)
            entry = tk.Entry(entry_frame)
            entry.insert(0, value)
            entry.pack(side="left", fill="x", expand=True)
            entries.append((name, entry))
        info_label.pack_forget()
        info_label.master.entries = entries
    else:  # Se estiver no modo de edição
        button.config(image=edit_icon)
        # Atualizar o texto do info_label com os valores das entradas
        info_label.config(text="\n".join(f"{name}: {entry.get()}" for name, entry in info_label.master.entries))
        info_label.pack(fill="both", expand=True, padx=10, pady=10)
        # Remover as caixas de entrada
        for _, entry in info_label.master.entries:
            entry.master.destroy()
        info_label.master.entries = []  # Limpa a lista de entradas após salvar

def get_active_info_label() -> tk.Label:
    current_tab = tab_control.select()
    if current_tab:
        return tab_control.nametowidget(current_tab).info_label
    return None

def copy_action():
    info_label = get_active_info_label()
    if info_label:
        root.clipboard_clear()
        root.clipboard_append(info_label.cget("text"))

def edit_action():
    info_label = get_active_info_label()
    if info_label:
        toggle_edit(info_label, edit_button)

# Configuração da Interface Tkinter
root = tk.Tk()
root.title("Editor de Arquivo Sintegra")
root.geometry("600x600")
root.minsize(600, 400)

# Carregar ícones
edit_icon = load_image(os.path.join(script_path, 'edit_icon.png'))
save_icon = load_image(os.path.join(script_path, 'save_icon.png'))
copy_icon = load_image(os.path.join(script_path, 'copy_icon.png'))
select_icon = load_image(os.path.join(script_path, 'select_icon.png'))
operation_icon = load_image(os.path.join(script_path, 'operation_icon.png'))

# Carregar campos chave
key_fields = load_key_fields()

# Toolbar
toolbar = tk.Frame(root, bd=1, relief="raised")
toolbar.pack(side="top", fill="x")

# Botão para selecionar o arquivo
select_file_button = tk.Button(toolbar, image=select_icon, command=select_file)
select_file_button.pack(side="left", padx=5, pady=5)

# Botão para copiar o conteúdo
copy_button = tk.Button(toolbar, image=copy_icon, command=copy_action)
copy_button.pack(side="left", padx=5, pady=5)

# Botão para editar o conteúdo
edit_button = tk.Button(toolbar, image=edit_icon, command=edit_action)
edit_button.pack(side="left", padx=5, pady=5)

# Botão de menu dropdown para operações
def set_operation(option):
    # Implementar ação para a operação selecionada
    print(f"Operação selecionada: {option}")

operation_menu = tk.Menubutton(toolbar, image=operation_icon, relief="raised")
operation_menu.pack(side="left", padx=5, pady=5)

menu = tk.Menu(operation_menu, tearoff=0)
operation_options = ["Adicionar registros", "Excluir registros", "Editar registros", "Corrigir erros comuns"]
for option in operation_options:
    menu.add_command(label=option, command=lambda opt=option: set_operation(opt))

operation_menu.config(menu=menu)

# Label para mostrar o caminho do arquivo selecionado
file_path_label = tk.Label(root, text="Nenhum arquivo selecionado", anchor="w", wraplength=500)
file_path_label.pack(side="top", fill="x", padx=10, pady=5)

# Controle de abas
tab_control = ttk.Notebook(root)
tab_control.pack(fill="both", expand=True, padx=10, pady=5)

structures = load_structure()

root.mainloop()
