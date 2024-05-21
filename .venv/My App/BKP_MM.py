import os
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import customtkinter as ctk
import configparser

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.configure(fg_color="white")
        self.root.title("BACKUP MAXIMUS")
        self.root.geometry("800x600+450+200")
        self.root.resizable(False, False)  # Impedir redimensionamento manual
        self.labels = []  # Inicialização da lista de labels
        self.config_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registros.conf")  # Inicialização do caminho do arquivo de configuração
        
        # Definir o caminho das imagens
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bg_image_path = os.path.join(script_dir, "bglogin.png")
        eye_open_path = os.path.join(script_dir, "open.png")
        eye_closed_path = os.path.join(script_dir, "closed.png")

        # Carregar imagem de fundo
        self.bg_image = ctk.CTkImage(Image.open(bg_image_path), size=(800, 600))

        self.background_label = ctk.CTkLabel(root, image=self.bg_image, text="")
        self.background_label.place(relwidth=1, relheight=1)

        self.title_label = ctk.CTkLabel(root, text_color="black", bg_color="white", text="BACKUP MAXIMUS", font=("Noto Sans", 40), width=400)
        self.title_label.place(x=200, y=100)
        
        # Frame para o formulário de login
        self.login_frame = ctk.CTkFrame(root, fg_color="transparent", corner_radius=0, width=500, height=400, bg_color="transparent")
        self.login_frame.place(x=400, y=350, anchor='center')

        self.user_label = ctk.CTkLabel(self.login_frame, text="Usuário:", text_color="Black", font=("Noto Sans", 20))
        self.user_label.place(x=100, y=120)
        
        self.user_entry = ctk.CTkEntry(self.login_frame, fg_color="white", text_color="black", width=200)
        self.user_entry.place(x=200, y=120)

        # Definir o foco após uma pequena pausa para garantir que a janela esteja completamente renderizada
        self.user_entry.after(100, lambda: self.user_entry.focus_set())
        self.user_entry.bind('<Return>', lambda event: self.pass_entry.focus())  # Mover para o campo de senha ao pressionar Enter

        self.pass_label = ctk.CTkLabel(self.login_frame, text="Senha:", text_color="Black", font=("Noto Sans", 20))
        self.pass_label.place(x=100, y=180)

        self.pass_entry = ctk.CTkEntry(self.login_frame, show='*', fg_color="white", text_color="black", width=160)
        self.pass_entry.place(x=200, y=180)
        self.pass_entry.bind('<Return>', lambda event: self.login())  # Realizar login ao pressionar Enter

        self.show_password = False

        # Carregar imagens dos ícones
        self.eye_open_image = ctk.CTkImage(Image.open(eye_open_path), size=(20, 20))
        self.eye_closed_image = ctk.CTkImage(Image.open(eye_closed_path), size=(20, 20))

        self.show_pass_button = ctk.CTkButton(self.login_frame, image=self.eye_closed_image, text="", command=self.toggle_password, width=40)
        self.show_pass_button.place(x=360, y=180)

        self.login_button = ctk.CTkButton(self.login_frame, text="Continuar", command=self.login, width=200)
        self.login_button.place(x=160, y=240)

    def toggle_password(self):
        if self.show_password:
            self.pass_entry.configure(show='*')
            self.show_pass_button.configure(image=self.eye_closed_image)
        else:
            self.pass_entry.configure(show='')
            self.show_pass_button.configure(image=self.eye_open_image)
        self.show_password = not self.show_password

    def login(self):
        username = self.user_entry.get()
        password = self.pass_entry.get()
        if username == "admin" and password == "admin":
            self.open_second_page()
        else:
            messagebox.showerror("Login", "Usuário ou senha incorretos!")

    def open_second_page(self):
        # Limpar a janela principal
        for widget in self.root.winfo_children():
            widget.destroy()

        # Definir o caminho das imagens
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bg_image_path = os.path.join(script_dir, "bgconfig.png")

        # Carregar imagem de fundo
        self.bg_image = ctk.CTkImage(Image.open(bg_image_path), size=(800, 600))

        self.background_label = ctk.CTkLabel(self.root, image=self.bg_image, text="")
        self.background_label.place(relwidth=1, relheight=1)

        self.title_label = ctk.CTkLabel(self.root, text_color="black", bg_color="white", text="GERENCIADOR DE BACKUP")
        self.title_label.place(x=0.3, y=0.1, relwidth=0.4)

        # Frame para a segunda página
        self.second_page_frame = ctk.CTkFrame(self.root, fg_color='white', corner_radius=0, width=640, height=300)
        self.second_page_frame.place(x=0.5, y=80, anchor='n')

        # Lista suspensa para unidades dos dispositivos externos
        self.device_label = ctk.CTkLabel(self.second_page_frame, text="Selecione a unidade:", text_color="black")
        self.device_label.place(x=0.1, y=0.1)

        self.device_combobox = ctk.CTkComboBox(self.second_page_frame, values=self.get_drives())
        self.device_combobox.place(x=0.4, y=0.1, relwidth=0.5)

        # Frame para mostrar se é arquivo ou pasta
        self.selection_frame = ctk.CTkFrame(self.second_page_frame, fg_color='white', corner_radius=0, width=760, height=200)
        self.selection_frame.place(x=20, y=80)  # Ajuste aqui para altura fixa

        # Label para mostrar se é arquivo ou pasta
        self.selection_label = ctk.CTkLabel(self.selection_frame, text="", fg_color="white", corner_radius=15, text_color="black", width=760, height=200)
        self.selection_label.place(x=0, y=0)

        self.add_button = ctk.CTkButton(self.second_page_frame, text="Adicionar", command=self.open_add_dialog, width=600, height=20)
        self.add_button.place(x=20, y=230)  # Ajuste aqui
        
        # Atualizar as labels com os registros
        self.update_selection_label()  # Adicione esta linha aqui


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

        # Garantir que a janela apareça em primeiro plano
        self.add_dialog.lift()
        self.add_dialog.attributes('-topmost', True)
        self.add_dialog.after_idle(self.add_dialog.attributes, '-topmost', False)

        self.selection_var = tk.StringVar(value="arquivo")

        # Opções de seleção
        self.file_select = ctk.CTkLabel(self.add_dialog, text="Selecione o que deseja adicionar ao backup:", text_color="black")
        self.file_select.place(x=0.1, y=0.02)
        
        self.file_radio = ctk.CTkRadioButton(self.add_dialog, text="Arquivo", variable=self.selection_var, value="arquivo", text_color="black")
        self.file_radio.place(x=0.1, y=0.15)

        self.folder_radio = ctk.CTkRadioButton(self.add_dialog, text="Pasta", variable=self.selection_var, value="pasta", text_color="black")
        self.folder_radio.place(x=0.1, y=0.25)

        self.alias_radio = ctk.CTkRadioButton(self.add_dialog, text="Alias e Servidor", variable=self.selection_var, value="alias", text_color="black")
        self.alias_radio.place(x=0.1, y=0.35)

        # Entradas para alias e local do servidor Firebird
        self.alias_label = ctk.CTkLabel(self.add_dialog, text="Alias:", text_color="black")
        self.alias_label.place(x=0.1, y=0.45)

        self.alias_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black")
        self.alias_entry.place(x=0.35, y=0.45, relwidth=0.5)

        self.server_label = ctk.CTkLabel(self.add_dialog, text="Local do Servidor:", text_color="black")
        self.server_label.place(x=0.1, y=0.6)

        self.server_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black")
        self.server_entry.place(x=0.35, y=0.6, relwidth=0.5)

        self.add_confirm_button = ctk.CTkButton(self.add_dialog, text="Confirmar", command=self.add_selection)
        self.add_confirm_button.place(x=0.3, y=0.8, relwidth=0.4)

    def add_selection(self):
        selection = self.selection_var.get()
        if selection == "arquivo":
            file_path = filedialog.askopenfilename()
            if file_path:
                self.add_record_to_file(f"Arquivo: {file_path}")  # Adiciona registro ao arquivo
                self.update_selection_label()  # Atualiza a label com os registros
        elif selection == "pasta":
            dir_path = filedialog.askdirectory()
            if dir_path:
                self.add_record_to_file(f"Pasta: {dir_path}")  # Adiciona registro ao arquivo
                self.update_selection_label()  # Atualiza a label com os registros
        elif selection == "alias":
            alias = self.alias_entry.get().upper()
            server_location = self.server_entry.get().upper()
            self.add_record_to_file(f"Alias: {alias} Servidor: {server_location}")  # Adiciona registro ao arquivo
            self.update_selection_label()  # Atualiza a label com os registros
        self.add_dialog.destroy()
        
    def add_record_to_file(self, record):
        config = configparser.ConfigParser()
        config.read(self.config_file_path)
        section = 'Registros'
        if section not in config:
            config[section] = {}
        # Adiciona o registro com uma chave única
        key = str(len(config[section]) + 1)
        config[section][key] = record
        with open(self.config_file_path, 'w') as configfile:
            config.write(configfile)
            
    def update_selection_label(self):
        # Limpa todas as labels atuais
        for widget in self.selection_frame.winfo_children():
            widget.destroy()

        # Carrega os registros do arquivo e cria uma label para cada um
        config = configparser.ConfigParser()
        config.read(self.config_file_path)
        section = 'Registros'
        if section in config:
            self.labels = []  # Reseta a lista de labels antes de adicionar novamente
            for index, key in enumerate(config[section], start=1):  # Começa em 1
                record_text = config[section][key]
                record_label = ctk.CTkLabel(self.selection_frame, text=record_text, fg_color="white", bg_color="white", text_color="black", width=720, height=20)
                record_label.place(x=20, y=(index-1) * 25)  # Ajuste para tamanho e posicionamento fixos
                self.labels.append(record_label)
                
    def load_records(self):
        config = configparser.ConfigParser()
        config.read(self.config_file_path)
        section = 'Registros'
        if section in config:
            for key in config[section]:
                self.labels.append(config[section][key])
                

if __name__ == "__main__":
    root = ctk.CTk()
    app = LoginApp(root)
    root.mainloop()
