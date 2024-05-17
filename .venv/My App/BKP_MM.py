import tkinter as tk
import customtkinter as ctk
from tkinter import messagebox, filedialog
from tkinter import ttk
from PIL import Image, ImageTk
import os

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tela de Login")
        self.root.geometry("800x400")

        # Definir o caminho das imagens
        script_dir = os.path.dirname(os.path.abspath(__file__))
        bg_image_path = os.path.join(script_dir, "bglogin.png")
        eye_open_path = os.path.join(script_dir, "open.png")
        eye_closed_path = os.path.join(script_dir, "closed.png")

        # Carregar imagem de fundo
        self.bg_image = ctk.CTkImage(Image.open(bg_image_path), size=(800, 400))

        self.background_label = ctk.CTkLabel(root, image=self.bg_image, text="")
        self.background_label.place(relwidth=1, relheight=1)

        self.title_label = ctk.CTkLabel(root, text_color="black", bg_color="white", text="BACKUP MAXIMUS")
        self.title_label.place(relx=0.3, rely=0.1, relwidth=0.4)
        # Frame para o formulário de login
        self.login_frame = ctk.CTkFrame(root, fg_color='white', corner_radius=0)
        self.login_frame.place(relx=0.5, rely=0.5, anchor='center', relwidth=0.5, relheight=0.5)

        self.user_label = ctk.CTkLabel(self.login_frame, text="Usuário:", text_color="Black")
        self.user_label.place(relx=0.05, rely=0.15)
        
        self.user_entry = ctk.CTkEntry(self.login_frame, fg_color="white", text_color="black")
        self.user_entry.place(relx=0.2, rely=0.15, relwidth=0.6)

        # Definir o foco após uma pequena pausa para garantir que a janela esteja completamente renderizada
        self.user_entry.after(100, lambda: self.user_entry.focus_set())
        self.user_entry.bind('<Return>', lambda event: self.pass_entry.focus())  # Mover para o campo de senha ao pressionar Enter

        self.pass_label = ctk.CTkLabel(self.login_frame, text="Senha:", text_color="Black")
        self.pass_label.place(relx=0.05, rely=0.4)

        self.pass_entry = ctk.CTkEntry(self.login_frame, show='*', fg_color="white", text_color="black")
        self.pass_entry.place(relx=0.2, rely=0.4, relwidth=0.6)
        self.pass_entry.bind('<Return>', lambda event: self.login())  # Realizar login ao pressionar Enter


        self.show_password = False

        # Carregar imagens dos ícones
        self.eye_open_image = ctk.CTkImage(Image.open(eye_open_path), size=(20, 20))
        self.eye_closed_image = ctk.CTkImage(Image.open(eye_closed_path), size=(20, 20))

        self.show_pass_button = ctk.CTkButton(self.login_frame, image=self.eye_closed_image, text="", command=self.toggle_password)
        self.show_pass_button.place(relx=0.9, rely=0.4, relwidth=0.1)

        self.login_button = ctk.CTkButton(self.login_frame, text="Continuar", command=self.login)
        self.login_button.place(relx=0.3, rely=0.65, relwidth=0.4)

    def toggle_password(self):
        if self.show_password:
            self.pass_entry.configure(show='*')
            self.show_pass_button.configure(image=self.eye_closed_photo)
        else:
            self.pass_entry.configure(show='')
            self.show_pass_button.configure(image=self.eye_open_photo)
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
        self.bg_image = ctk.CTkImage(Image.open(bg_image_path), size=(800, 400))

        self.background_label = ctk.CTkLabel(self.root, image=self.bg_image, text="")
        self.background_label.place(relwidth=1, relheight=1)

        self.title_label = ctk.CTkLabel(self.root, text_color="black", bg_color="white", text="GERENCIADOR DE BACKUP")
        self.title_label.place(relx=0.3, rely=0.1, relwidth=0.4)

        # Frame para a segunda página
        self.second_page_frame = ctk.CTkFrame(self.root, fg_color='white', corner_radius=0)
        self.second_page_frame.place(relx=0.5, rely=0.55, anchor='center', relwidth=0.8, relheight=0.6)

        # Lista suspensa para unidades dos dispositivos externos
        self.device_label = ctk.CTkLabel(self.second_page_frame, text="Selecione a unidade:", text_color="black")
        self.device_label.place(relx=0.1, rely=0.1)

        self.device_combobox = ctk.CTkComboBox(self.second_page_frame, values=self.get_drives())
        self.device_combobox.place(relx=0.4, rely=0.1, relwidth=0.5)

        # Label para mostrar se é arquivo ou pasta
        self.selection_label = ctk.CTkLabel(self.second_page_frame, text="", fg_color="white", corner_radius=15, text_color="black")
        self.selection_label.place(relx=0.1, rely=0.2, relwidth=0.6, relheight=0.1)

        self.add_button = ctk.CTkButton(self.second_page_frame, text="Adicionar", command=self.open_add_dialog)
        self.add_button.place(relx=0.75, rely=0.2, relwidth=0.2)

    def get_drives(self):
        if os.name == 'nt':  # Windows
            drives = [f'{d}:' for d in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if os.path.exists(f'{d}:')]
        else:  # Unix-based systems
            drives = ['/mnt', '/media']  # Exemplo de pontos de montagem
        return drives

    def open_add_dialog(self):
        # Criar uma nova janela para adicionar seleção
        self.add_dialog = ctk.CTkToplevel(self.root)
        self.add_dialog.title("Adicionar")
        self.add_dialog.geometry("400x300")

        self.selection_var = tk.StringVar(value="arquivo")

        # Opções de seleção
        self.file_radio = ctk.CTkRadioButton(self.add_dialog, text="Arquivo", variable=self.selection_var, value="arquivo")
        self.file_radio.place(relx=0.3, rely=0.1)

        self.folder_radio = ctk.CTkRadioButton(self.add_dialog, text="Pasta", variable=self.selection_var, value="pasta")
        self.folder_radio.place(relx=0.3, rely=0.2)

        self.alias_radio = ctk.CTkRadioButton(self.add_dialog, text="Alias e Servidor", variable=self.selection_var, value="alias")
        self.alias_radio.place(relx=0.3, rely=0.3)

        # Entradas para alias e local do servidor Firebird
        self.alias_label = ctk.CTkLabel(self.add_dialog, text="Alias:", text_color="black")
        self.alias_label.place(relx=0.1, rely=0.5)
        
        self.alias_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black")
        self.alias_entry.place(relx=0.3, rely=0.5, relwidth=0.6)

        self.server_label = ctk.CTkLabel(self.add_dialog, text="Local do Servidor:", text_color="black")
        self.server_label.place(relx=0.1, rely=0.6)
        
        self.server_entry = ctk.CTkEntry(self.add_dialog, fg_color="white", text_color="black")
        self.server_entry.place(relx=0.3, rely=0.6, relwidth=0.6)

        self.add_confirm_button = ctk.CTkButton(self.add_dialog, text="Confirmar", command=self.add_selection)
        self.add_confirm_button.place(relx=0.3, rely=0.8, relwidth=0.4)

    def add_selection(self):
        selection = self.selection_var.get()
        if selection == "arquivo":
            file_path = filedialog.askopenfilename()
            if file_path:
                self.selection_label.configure(text=f"Arquivo: {file_path}")
        elif selection == "pasta":
            dir_path = filedialog.askdirectory()
            if dir_path:
                self.selection_label.configure(text=f"Pasta: {dir_path}")
        elif selection == "alias":
            alias = self.alias_entry.get()
            server_location = self.server_entry.get()
            self.selection_label.configure(text=f"Alias: {alias}\nLocal do Servidor: {server_location}")
        self.add_dialog.destroy()

if __name__ == "__main__":
    root = ctk.CTk()
    app = LoginApp(root)
    root.mainloop()