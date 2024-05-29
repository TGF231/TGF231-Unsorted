import os
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image
import customtkinter as ctk
import configparser
from tkinter import ttk
import subprocess
import winshell
import pyshortcuts
from pyshortcuts import shortcut

script_dir = os.path.dirname(os.path.abspath(__file__))
bg1_image_path = os.path.join(script_dir, "bglogin.png")
bg2_image_path = os.path.join(script_dir, "bgconfig.png")
eye_open_path = os.path.join(script_dir, "open.png")
eye_closed_path = os.path.join(script_dir, "closed.png")
file_image_path = os.path.join(script_dir, "file.png")

class LoginApp:
    def __init__(self, root):
        
        app_w = 800 # Largura da janela
        app_h = 600 # Altura da janela
        scr_w = root.winfo_screenwidth() # Largura da tela
        scr_h = root.winfo_screenheight() # Altura da tela
        x = scr_w//2 - app_w//2 # Posição x da janela
        y = scr_h//2 - app_h//2 # Posição y da janela
        
        self.root = root # Atribuir a janela principal ao atributo de classe
        self.root.configure(fg_color="white") # Definir a cor principal do texto para branco
        self.root.title("BACKUP MAXIMUS") # Definir o título da janela
        self.root.geometry(f'{app_w}x{app_h}+{int(x)}+{int(y)}') # Centralizar a janela
        self.root.resizable(False, False)  # Impedir redimensionamento manual
        self.labels = []  # Inicialização da lista de labels
        self.config_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registros.cfg")  # Inicialização do caminho do arquivo de configuração
        if not os.path.exists(self.config_file_path):
            with open(self.config_file_path, 'w'):
                pass
        
        # Definir o caminho das imagens
        
        # Criar os widgets
        self.bg1_image = ctk.CTkImage(Image.open(bg1_image_path), size=(800, 600))
        self.background_label1 = ctk.CTkLabel(root, image=self.bg1_image, text="")
        self.title_label1 = ctk.CTkLabel(root, text_color="black", bg_color="white", text="Backup Maximus", font=("Noto Sans", 30), width=400)
        self.login_frame = ctk.CTkFrame(root, fg_color="gray", corner_radius=0, width=500, height=400, bg_color="transparent")
        self.user_label = ctk.CTkLabel(self.login_frame, text="Usuário", text_color="Black", font=("Noto Sans", 20))
        self.user_entry = ctk.CTkEntry(self.login_frame, fg_color="white", text_color="black", width=255)
        self.pass_label = ctk.CTkLabel(self.login_frame, text="Senha", text_color="Black", font=("Noto Sans", 20))
        self.pass_entry = ctk.CTkEntry(self.login_frame, show='*', fg_color="white", text_color="black", width=210)
        self.eye_open_image = ctk.CTkImage(Image.open(eye_open_path), size=(20, 20))
        self.eye_closed_image = ctk.CTkImage(Image.open(eye_closed_path), size=(20, 20))
        self.show_pass_button = ctk.CTkButton(self.login_frame, image=self.eye_closed_image, text="", command=self.toggle_password, width=40)
        self.login_button = ctk.CTkButton(self.login_frame, text="Continuar", command=self.login, width=250)
        
        # Posicionar os widgets na tela
        self.background_label1.place(relwidth=1, relheight=1)
        self.title_label1.place(x=200, y=50)
        self.login_frame.place(x=400, y=300, anchor='center')
        self.user_label.place(x=130, y=60)
        self.user_entry.place(x=130, y=120)
        self.pass_label.place(x=130, y=180)
        self.pass_entry.place(x=130, y=240)
        self.show_pass_button.place(x=340, y=240)
        self.login_button.place(x=130, y=300)
        
        self.user_entry.after(100, lambda: self.user_entry.focus_set()) # Focar no campo de usuário
        self.user_entry.bind('<Return>', lambda _: self.pass_entry.focus()) # Mudar para o campo de senha ao pressionar Enter
        self.pass_entry.bind('<Return>', lambda _: self.login()) # Realizar login ao pressionar Enter
        self.show_password = False # Inicializar a variável para mostrar/ocultar a senha

    def toggle_password(self): # Função para mostrar/ocultar a senha
        if self.show_password:
            self.pass_entry.configure(show='*')
            self.show_pass_button.configure(image=self.eye_closed_image)
        else:
            self.pass_entry.configure(show='')
            self.show_pass_button.configure(image=self.eye_open_image)
        self.show_password = not self.show_password

    def login(self): # Função para realizar o login
        username = self.user_entry.get()
        password = self.pass_entry.get()
        if username == "123" and password == "123":
            self.background_label1.destroy()
            self.title_label1.destroy()
            self.login_frame.destroy()
            self.user_label.destroy()
            self.user_entry.destroy()
            self.pass_label.destroy()
            self.pass_entry.destroy()
            self.show_pass_button.destroy()
            self.login_button.destroy()
            self.root.after(500, self.open_second_page())
        else:
            messagebox.showerror("Login", "Usuário ou senha incorretos!") 
        
    def open_second_page(self):
        root_width = self.root.winfo_width()
        root_height = self.root.winfo_height()

        # Criar os widgets
        self.bg2_image = ctk.CTkImage(Image.open(bg2_image_path), size=(800, 600))
        self.background_label2 = ctk.CTkLabel(self.root, image=self.bg2_image, text="")
        self.title_label2 = ctk.CTkLabel(self.root, text_color="black", bg_color="white", text="GERENCIADOR DE BACKUP", font=("Noto Sans", 25))
        self.second_page_frame = ctk.CTkFrame(self.root, bg_color="white", fg_color="gray", width=500, height=400)
        self.unidades_label = ctk.CTkLabel(self.second_page_frame, text="Unidades disponíveis:", text_color="black", font=("Noto Sans", 15))
        self.unidades_combobox = ctk.CTkComboBox(self.second_page_frame, values=self.get_drives(), width=200)
        self.registros_label = ctk.CTkLabel(self.second_page_frame, text="Registros:", text_color="black", font=("Noto Sans", 15))
        self.registros_listbox = tk.Listbox(self.second_page_frame, width=42, height=7, font=("Noto Sans", 12), bg="gray", relief="flat")
        self.add_button = ctk.CTkButton(self.second_page_frame, text="Adicionar", command=self.open_add_dialog, width=150)
        self.remove_button = ctk.CTkButton(self.second_page_frame, text="Remover", command=self.remove_selection, width=150)

        # Carregar os widgets da segunda página
        self.background_label2.place(relwidth=1, relheight=1)
        self.title_label2.place(x=root_width / 2, y=50, anchor='center')
        self.second_page_frame.place(x=root_width / 2, y=root_height / 2, anchor='center')
        self.unidades_label.place(x=60, y=20)
        self.unidades_combobox.place(x=60, y=50)
        self.registros_label.place(x=60, y=100)
        self.registros_listbox.place(x=60, y=130)
        self.add_button.place(x=60, y=340)
        self.remove_button.place(x=292, y=340)
        
        # Atualizar a listbox com os registros
        self.load_records()

    def get_drives(self):
        if os.name == 'nt':  # Windows
            drives = [f'{d}:' for d in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if os.path.exists(f'{d}:')]
        else:  # Unix-based systems
            drives = ['/mnt', '/media']  # Exemplo de pontos de montagem
        return drives

    def open_add_dialog(self):
        # Criar uma nova janela para adicionar seleção
        self.add_dialog = ctk.CTkToplevel(self.root, fg_color="white")
        self.add_dialog.title("Adicionar")
        self.add_dialog.geometry("500x250")
        self.add_dialog.resizable(False, False)

        # Posicionar a janela no topo
        self.add_dialog.lift()
        self.add_dialog.attributes('-topmost', True)
        self.add_dialog.grab_set()
        self.add_dialog.after_idle(self.add_dialog.attributes, '-topmost', False)
        
        # Adicionar widgets à janela
        self.selection_var = tk.StringVar(value="arquivo")
        self.file_select = ctk.CTkLabel(self.add_dialog, text="Selecione o que deseja adicionar ao backup:", text_color="black")
        self.file_radio = ctk.CTkRadioButton(self.add_dialog, text="Arquivo", variable=self.selection_var, value="arquivo", text_color="black")
        self.folder_radio = ctk.CTkRadioButton(self.add_dialog, text="Pasta", variable=self.selection_var, value="pasta", text_color="black")
        self.alias_radio = ctk.CTkRadioButton(self.add_dialog, text="Alias e Host", variable=self.selection_var, value="alias", text_color="black")
        self.server_label = ctk.CTkLabel(self.add_dialog, text="Host:", text_color="black")
        self.server_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black", width=350)
        self.alias_label = ctk.CTkLabel(self.add_dialog, text="Alias:", text_color="black")
        self.alias_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black", width=320)
        self.file_image = ctk.CTkImage(Image.open(file_image_path), size=(20, 20))  
        self.add_confirm_button = ctk.CTkButton(self.add_dialog, text="Confirmar", command=self.add_selection, width=200)
        self.path_button = ctk.CTkButton(self.add_dialog, text="", image=self.file_image, command=lambda: self.select_path(self.alias_entry.get().upper()), width=30)
        
        self.file_select.place(x=50, y=5)
        self.file_radio.place(x=50, y=40)
        self.folder_radio.place(x=50, y=70)
        self.alias_radio.place(x=50, y=100)
        self.server_label.place(x=50, y=130)
        self.server_entry.place(x=100, y=130)
        self.alias_label.place(x=50, y=160)
        self.alias_entry.place(x=100, y=160)
        self.add_confirm_button.place(x=150, y=200)
        self.path_button.place(x=420, y=160)

    def select_path(self, entry):
        path = filedialog.askopenfilename()
        if path:
            self.alias_entry.delete(0, tk.END)
            self.alias_entry.insert(tk.END, path)

    def add_selection(self):
        selection = self.selection_var.get()
        if selection == "arquivo":
            file_path = filedialog.askopenfilename()
            if file_path:
                self.add_record_to_file(f"Arquivo: {file_path}")
        elif selection == "pasta":
            dir_path = filedialog.askdirectory()
            if dir_path:
                self.add_record_to_file(f"Pasta: {dir_path}")
        elif selection == "alias":
            alias = self.alias_entry.get().upper()
            host_location = self.server_entry.get().upper()
            if alias and host_location:
                self.add_record_to_file(f"Alias: {alias} Host: {host_location}")
        self.add_dialog.destroy()
        self.load_records()
        
    def add_record_to_file(self, record):
        config = configparser.ConfigParser()
        config.read(self.config_file_path)
        section = 'Registros'
        if section not in config:
            config[section] = {}
        key = str(len(config[section]) + 1)
        config[section][key] = record
        with open(self.config_file_path, 'w') as configfile:
            config.write(configfile)
        self.load_records()
            
    def remove_selection(self):
        selection = self.registros_listbox.curselection()
        if selection:
            index = selection[0]
            self.remove_record_from_file(index)
        self.load_records()
            
    def remove_record_from_file(self, index):
        config = configparser.ConfigParser()
        config.read(self.config_file_path)
        section = 'Registros'
        if section in config:
            keys = list(config[section].keys())
            if index < len(keys):
                del config[section][keys[index]]
                # Reordenar os índices no arquivo de configuração
                new_section = {}
                for i, key in enumerate(config[section]):
                    new_section[str(i + 1)] = config[section][key]
                config[section] = new_section
                with open(self.config_file_path, 'w') as configfile:
                    config.write(configfile)
        self.load_records()
                    
    def load_records(self):
        self.registros_listbox.delete(0, tk.END)
        config = configparser.ConfigParser()
        config.read(self.config_file_path)
        if 'Registros' in config:
            for key in sorted(config['Registros'], key=int):
                self.registros_listbox.insert(tk.END, config['Registros'][key])
                
    # def backup(self):
    #     config = configparser.ConfigParser()
    #     config.read(self.config_file_path)
    #     # Read the alias and Host from the file and print the output
    #     if 'Registros' in config:
    #         for key, value in config['Registros'].items():
    #             parts = value.split('Alias:')
    #             if len(parts) > 1:
    #                 alias = parts[1].split('Host:')[0].strip()
    #                 Host = parts[1].split('Host:')[1].strip() if len(parts[1].split('Host:')) > 1 and parts[1].split('Host:')[1].strip() != 'LOCALHOST' else ''
    #                 Host = f"{Host} || :" if Host else ''
    #                 print(f"{alias} {Host}")
    #                 username = "SYSDBA"
    #                 password = "masterkey"
    #                 backup_file_path = r"C:\Users\thiag\Documents\BKP.fbk"
    #                 command = r'"C:\Program Files\Firebird\Firebird_2_5\bin\gbak.exe" -b -user {username} -password {password} {Host}"{alias}" {backup_file_path}'.format(username=username, password=password, Host=Host, alias=alias, backup_file_path=backup_file_path)
    #                 subprocess.run(command, shell=True)
    

if __name__ == "__main__":
    root = ctk.CTk()
    app = LoginApp(root)
    # app.backup()
    root.mainloop()
