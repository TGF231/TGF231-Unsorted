import configparser
from logging import config
import select
import customtkinter as ctk
import os
import pyshortcuts
import subprocess
import shutil
import sys
import tkinter as tk
import winshell
from PIL import Image
from pyshortcuts import shortcut
from tkinter import messagebox, filedialog, PhotoImage

script_dir = os.path.dirname(os.path.abspath(__file__))
bg1_image_path = os.path.join(script_dir, "bglogin.png")
bg2_image_path = os.path.join(script_dir, "bgconfig.png")
eye_open_path = os.path.join(script_dir, "open.png")
eye_closed_path = os.path.join(script_dir, "closed.png")
file_image_path = os.path.join(script_dir, "file.png")
config_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registros.cfg")
local_backup = r"c:\\BACKUP"

class LoginApp:
    def __init__(self, root):
        app_w = 800  # Largura da janela
        app_h = 600  # Altura da janela
        scr_w = root.winfo_screenwidth()  # Largura da tela
        scr_h = root.winfo_screenheight()  # Altura da tela
        x = scr_w // 2 - app_w // 2  # Posição x da janela
        y = scr_h // 2 - app_h // 2  # Posição y da janela

        self.root = root  # Atribuir a janela principal ao atributo de classe
        self.root.configure(fg_color="white")  # Definir a cor principal do texto para branco
        self.root.title("BACKUP MAXIMUS")  # Definir o título da janela
        self.root.geometry(f'{app_w}x{app_h}+{int(x)}+{int(y)}')  # Centralizar a janela
        self.root.resizable(False, False)  # Impedir redimensionamento manual
        self.labels = []  # Inicialização da lista de labels
        
        self.fonts()  # Inicializar as fontes

        if not os.path.exists(config_file_path):
            with open(config_file_path, 'w'):
                pass

        # Criar os widgets
        self.bg1_image = ctk.CTkImage(Image.open(bg1_image_path), size=(800, 600))
        self.background_label1 = ctk.CTkLabel(root, image=self.bg1_image, text="")
        self.title_label1 = ctk.CTkLabel(root, text_color="black", bg_color="white", text="Backup Maximus", font=self.font)
        self.login_frame = ctk.CTkFrame(root, fg_color="gray", corner_radius=0, width=500, height=400, bg_color="transparent")
        self.user_label = ctk.CTkLabel(self.login_frame, text="Usuário", text_color="Black", font=self.font1)
        self.user_entry = ctk.CTkEntry(self.login_frame, fg_color="white", text_color="black", width=255)
        self.pass_label = ctk.CTkLabel(self.login_frame, text="Senha", text_color="Black", font=self.font1)
        self.pass_entry = ctk.CTkEntry(self.login_frame, show='*', fg_color="white", text_color="black", width=210)
        self.eye_open_image = ctk.CTkImage(Image.open(eye_open_path), size=(20, 20))
        self.eye_closed_image = ctk.CTkImage(Image.open(eye_closed_path), size=(20, 20))
        self.show_pass_button = ctk.CTkButton(self.login_frame, image=self.eye_closed_image, text="", command=self.toggle_password, width=40)
        self.login_button = ctk.CTkButton(self.login_frame, text="Continuar", command=self.login, width=250, font=self.font4)

        # Posicionar os widgets na tela
        self.background_label1.place(relwidth=1, relheight=1)
        self.title_label1.place(x=280, y=50)
        self.login_frame.place(x=400, y=300, anchor='center')
        self.user_label.place(x=220, y=80)
        self.user_entry.place(x=130, y=120)
        self.pass_label.place(x=226, y=200)
        self.pass_entry.place(x=130, y=240)
        self.show_pass_button.place(x=340, y=240)
        self.login_button.place(x=130, y=300)

        self.user_entry.after(100, lambda: self.user_entry.focus_set())  # Focar no campo de usuário
        self.user_entry.bind('<Return>', lambda _: self.pass_entry.focus())  # Mudar para o campo de senha ao pressionar Enter
        self.pass_entry.bind('<Return>', lambda _: self.login())  # Realizar login ao pressionar Enter
        self.show_password = False  # Inicializar a variável para mostrar/ocultar a senha

    def fonts(self):
        self.font = ctk.CTkFont(family="Noto Sans", size=30, weight="bold")
        self.font1 = ctk.CTkFont(family="Noto Sans", size=20, weight="bold")
        self.font2 = ctk.CTkFont(family="Noto Sans", size=14, weight="bold")
        self.font3 = ctk.CTkFont(family="Noto Sans", size=25, weight="bold")
        self.font4 = ctk.CTkFont(family="Noto Sans", size=12, weight="normal")

    def toggle_password(self):  # Função para mostrar/ocultar a senha
        if self.show_password:
            self.pass_entry.configure(show='*')
            self.show_pass_button.configure(image=self.eye_closed_image)
        else:
            self.pass_entry.configure(show='')
            self.show_pass_button.configure(image=self.eye_open_image)
        self.show_password = not self.show_password

    def login(self):  # Função para realizar o login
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
        self.title_label2 = ctk.CTkLabel(self.root, text_color="black", bg_color="white", text="GERENCIADOR DE BACKUP", font=self.font3)
        self.second_page_frame = ctk.CTkFrame(self.root, bg_color="white", fg_color="gray", width=500, height=400)
        self.unidades_label = ctk.CTkLabel(self.second_page_frame, text="Unidades disponíveis:", text_color="black", font=self.font2)
        self.unidades_combobox = ctk.CTkComboBox(self.second_page_frame, values=self.get_drives(), width=220, font=self.font4)
        self.save_drive_button = ctk.CTkButton(self.second_page_frame, text="Salvar Unidade", command=self.save_selected_drive, width=150, font=self.font4)
        self.registros_label = ctk.CTkLabel(self.second_page_frame, text="Registros:", text_color="black", font=self.font2)
        self.registros_listbox = tk.Listbox(self.second_page_frame, width=42, height=7, font=self.font4, bg="gray", relief="flat")
        self.add_button = ctk.CTkButton(self.second_page_frame, text="Adicionar", command=self.open_add_dialog, width=150, font=self.font4)
        self.remove_button = ctk.CTkButton(self.second_page_frame, text="Remover", command=self.remove_selection, width=150, font=self.font4)
        self.save_config_button = ctk.CTkButton(self.root, text="Concluir", command=self.save_config_and_create_shortcut, width=60, height=40, font=self.font4)

        # Carregar os widgets da segunda página
        self.background_label2.place(relwidth=1, relheight=1)
        self.title_label2.place(x=root_width / 2, y=50, anchor='center')
        self.second_page_frame.place(x=root_width / 2, y=root_height / 2, anchor='center')
        self.unidades_label.place(x=60, y=20)
        self.unidades_combobox.place(x=60, y=50)
        self.save_drive_button.place(x=292, y=50)
        self.registros_label.place(x=60, y=100)
        self.registros_listbox.place(x=60, y=130)
        self.add_button.place(x=60, y=340)
        self.remove_button.place(x=292, y=340)
        self.save_config_button.place(x=700, y=540)

        # Atualizar a listbox com os registros
        self.load_records()
        # Carregar a unidade salva no combobox
        self.load_saved_drive()
        # Adicionar evento de mudança no combobox
        self.unidades_combobox.bind("<<ComboboxSelected>>", lambda event: self.save_selected_drive())

    def get_drives(self):
        if os.name == 'nt':  # Windows
            drives = [f'{d}:' for d in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if os.path.exists(f'{d}:')]
        else:  # Unix-based systems
            drives = ['/mnt', '/media']  # Exemplo de pontos de montagem
        return drives

    def load_saved_drive(self):
        config = configparser.ConfigParser()
        config.read(config_file_path)
        if 'Unidade' in config and 'selected_drive' in config['Unidade']:
            selected_drive = config['Unidade']['selected_drive']
            self.unidades_combobox.set(selected_drive)

    def save_selected_drive(self):
        selected_drive = self.unidades_combobox.get()
        config = configparser.ConfigParser()
        config.read(config_file_path)
        if 'Unidade' not in config:
            config['Unidade'] = {}
        config['Unidade']['selected_drive'] = selected_drive
        with open(config_file_path, 'w') as configfile:
            config.write(configfile)

    def open_add_dialog(self):
        # Criar uma nova janela para adicionar seleção
        self.add_dialog = ctk.CTkToplevel(self.root, fg_color="white")
        self.add_dialog.title("Adicionar")
        self.add_dialog.geometry("500x300")
        self.add_dialog.resizable(False, False)

        # Posicionar a janela no topo
        self.add_dialog.lift()
        self.add_dialog.attributes('-topmost', True)
        self.add_dialog.grab_set()
        self.add_dialog.after_idle(self.add_dialog.attributes, '-topmost', False)

        # Adicionar widgets à janela
        self.file_image = ctk.CTkImage(Image.open(file_image_path), size=(20, 20))
        self.file_select = ctk.CTkLabel(self.add_dialog, text="Adicione um caminho de pasta, arquivo ou\nalias do banco de dados ao backup", text_color="black", font=self.font2)
        self.file_folder_label = ctk.CTkLabel(self.add_dialog, text="Arquivo\nou\nPasta:", text_color="black", font=self.font2)
        self.file_folder_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black", width=310, font=self.font4)
        self.file_path_button = ctk.CTkButton(self.add_dialog, text="", image=self.file_image, command=lambda: self.select_path('file'), width=30)
        self.host_label = ctk.CTkLabel(self.add_dialog, text="Host:", text_color="black", font=self.font2)
        self.host_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black", width=350, font=self.font4)
        self.alias_label = ctk.CTkLabel(self.add_dialog, text="Alias:", text_color="black", font=self.font2)
        self.alias_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black", width=310, font=self.font4)
        self.alias_path_button = ctk.CTkButton(self.add_dialog, text="", image=self.file_image, command=lambda: self.select_path('alias'), width=30)
        self.add_confirm_button = ctk.CTkButton(self.add_dialog, text="Confirmar", command=self.add_selection, width=200)

        self.file_select.place(x=30, y=5)
        self.file_folder_label.place(x=40, y=50)
        self.file_folder_entry.place(x=100, y=60)
        self.file_path_button.place(x=414, y=60)
        self.host_label.place(x=50, y=130)
        self.host_entry.place(x=100, y=130)
        self.alias_label.place(x=50, y=160)
        self.alias_entry.place(x=100, y=160)
        self.alias_path_button.place(x=414, y=160)
        self.add_confirm_button.place(x=150, y=200)

    def select_path(self, field):
        path = filedialog.askopenfilename()
        if path:
            if field == 'alias':
                self.alias_entry.delete(0, tk.END)
                self.alias_entry.insert(tk.END, path)
            elif field == 'file':
                self.file_folder_entry.delete(0, tk.END)
                self.file_folder_entry.insert(tk.END, path)

    def add_selection(self):
        if self.file_folder_entry.get():
            record = f"Caminho: {self.file_folder_entry.get()}"
            self.add_record_to_file(record)
        elif self.alias_entry.get() and self.host_entry.get():
            record = f"Host: {self.host_entry.get()} Alias: {self.alias_entry.get()} "
            self.add_record_to_file(record)
        self.add_confirm_button.configure(command=lambda: self.add_dialog.destroy())

    def remove_selection(self):
        selection = self.registros_listbox.curselection()
        if selection:
            index = selection[0]
            self.remove_record_from_file(index)
        self.load_records()

    def add_record_to_file(self, record):
        config = configparser.ConfigParser()
        config.read(config_file_path)
        section = 'Registros'
        if section not in config:
            config[section] = {}
        key = str(len(config[section]) + 1)
        config[section][key] = record
        with open(config_file_path, 'w') as configfile:
            config.write(configfile)
        self.load_records()

    def remove_record_from_file(self, index):
        config = configparser.ConfigParser()
        config.read(config_file_path)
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
                with open(config_file_path, 'w') as configfile:
                    config.write(configfile)
        self.load_records()

    def load_records(self):
        self.registros_listbox.delete(0, tk.END)
        config = configparser.ConfigParser()
        config.read(config_file_path)
        if 'Registros' in config:
            for key in sorted(config['Registros'], key=int):
                self.registros_listbox.insert(tk.END, config['Registros'][key])

    def save_config_and_create_shortcut(self):
        self.save_selected_drive()
        self.create_desktop_shortcut()
        self.root.destroy()

    def create_desktop_shortcut(self):
        desktop = winshell.desktop()
        path = sys.executable
        target = os.path.join(os.path.dirname(__file__), "BKP.py")
        shortcut = os.path.join(desktop, "BKP.lnk")
        winshell.CreateShortcut(Path=shortcut, Target=path, Arguments=target, Icon=(target, 0), Description="Shortcut to BKP.py")

    def backup(self):
        config = configparser.ConfigParser()
        config.read(config_file_path)
        # Read the alias and Host from the file and print the output
        if 'Registros' in config:
            for value in config['Registros'].values():
                parts = value.split('Alias:')
                if len(parts) > 1:
                    alias = parts[1].split('Host:')[0].strip()
                    Host = parts[1].split('Host:')[1].strip() if len(parts[1].split('Host:')) > 1 and parts[1].split('Host:')[1].strip() != 'LOCALHOST' else ''
                    Host = f"{Host}:" if Host else ''
                    print(f"{alias} {Host}")
                    username = "SYSDBA"
                    password = "masterkey"
                    if alias == "PDVEXPRESSO":
                        backup_file_path = r"C:\BACKUP\PDVEXPRESSO\{Host}-{alias}.fbk".format(Host=Host, alias=alias)
                    else:
                        backup_file_path = r"C:\BACKUP\{alias}.fbk".format(alias=alias)
                    command = r'"C:\Program Files\Firebird\Firebird_2_5\bin\gbak.exe" -b -user {username} -password {password} {Host}"{alias}" {backup_file_path}'.format(username=username, password=password, Host=Host, alias=alias, backup_file_path=backup_file_path)
                    subprocess.run(command, shell=True)


if __name__ == "__main__":
    root = ctk.CTk()
    app = LoginApp(root)
    # app.backup()
    root.mainloop()
