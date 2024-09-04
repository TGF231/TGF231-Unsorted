import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
from typing import Dict, Any

# Definindo o caminho absoluto para o diretório onde o script está localizado
script_path = os.path.abspath(os.path.dirname(__file__))

def load_structure() -> Dict[str, Any]:
    """Carrega a estrutura dos registros a partir do arquivo estruturas.json"""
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

def select_file():
    """Permite ao usuário selecionar um arquivo Sintegra e exibe o caminho"""
    file_path = filedialog.askopenfilename(filetypes=[("Sintegra Files", "*.txt")])
    if file_path:
        file_path_label.config(text=file_path)
        display_records_in_tabs(file_path, structures)

def display_records_in_tabs(file_path: str, structures: Dict[str, Any]):
    """Cria abas para cada tipo de registro e exibe os dados correspondentes"""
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

            if len(lines) > 1:
                field_names = [field['nome'] for field in structures[record_type]]
                key_field_name = field_names[0]  # Exemplo, vamos pegar o primeiro campo como chave

                # Criar um menu para selecionar o registro
                selected_record_var = tk.StringVar(value=lines[0])
                record_selector = tk.OptionMenu(tab, selected_record_var, *lines)
                record_selector.pack(pady=10)

                # Exibir as informações do registro selecionado
                info_label = tk.Label(tab, text="", anchor="nw", justify="left", bg="#f0f0f0", relief="solid", borderwidth=1, padx=10, pady=10)
                info_label.pack(fill="both", expand=True, padx=10, pady=10)

                def update_info(*args):
                    selected_record = selected_record_var.get()
                    display_record_info(selected_record, structures[record_type], info_label)

                selected_record_var.trace("w", update_info)
                update_info()  # Atualiza a informação no início

            else:
                # Se há apenas um registro do tipo, exibir diretamente
                info_label = tk.Label(tab, text="", anchor="nw", justify="left", bg="#f0f0f0", relief="solid", borderwidth=1, padx=10, pady=10)
                info_label.pack(fill="both", expand=True, padx=10, pady=10)
                display_record_info(lines[0], structures[record_type], info_label)

    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao ler o arquivo:\n{e}")

def display_record_info(record: str, structure: Dict[str, Any], label: tk.Label):
    """Exibe as informações de um único registro"""
    try:
        info_text = f"Registro {record[0:2]}:\n\n"
        for field in structure:
            start = field['inicio'] - 1  # Ajuste para índice zero
            end = field['fim']
            value = record[start:end].strip()
            info_text += f"{field['nome']}: {value}\n"
        label.config(text=info_text)
    except Exception as e:
        label.config(text=f"Erro ao processar o registro:\n{e}")

# Configuração da Interface Tkinter
root = tk.Tk()
root.title("Editor de Arquivo Sintegra")
root.geometry("800x600")

# Carregar estrutura dos registros
structures = load_structure()

# Botão para selecionar o arquivo Sintegra
select_file_button = tk.Button(root, text="Selecionar arquivo Sintegra", command=select_file, width=25)
select_file_button.place(x=20, y=20)

# Label para mostrar o caminho do arquivo selecionado (à direita do botão)
file_path_label = tk.Label(root, text="Nenhum arquivo selecionado", anchor="w", wraplength=500)
file_path_label.place(x=250, y=25)

# Controle de abas
tab_control = ttk.Notebook(root)
tab_control.place(x=20, y=70, width=760, height=450)

# Seletor para escolher a alteração no arquivo
operation_label = tk.Label(root, text="Escolha a operação:")
operation_label.place(x=20, y=540)

operation_var = tk.StringVar(value="Adicionar registros")
operation_options = ["Adicionar registros", "Excluir registros", "Editar registros", "Corrigir erros comuns"]
operation_menu = tk.OptionMenu(root, operation_var, *operation_options)
operation_menu.place(x=150, y=535)

# Botão para executar a operação selecionada
execute_button = tk.Button(root, text="Executar Operação", width=20)
execute_button.place(x=320, y=535)

root.mainloop()
