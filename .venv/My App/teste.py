import os
import tkinter as tk
import customtkinter as ctk
from tkinter import *
from customtkinter import *

root = Tk()

script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)


bg = PhotoImage(file = "BKPMAX.gif")

class App():
    def __init__(self):
        self.root = root
        self.tela()
        self.frames()
        self.wgt_frame1()
        root.mainloop()

    def login(self):
        print("click")

    def tela(self):
        self.root.title("teste")
        self.root.geometry("800x400")
        self.root.maxsize(width= 1063,
                          height= 700)
        self.root.minsize(width= 800,
                          height= 400)
        self.back = Label(root, image= bg)
        self.back.place(relx= 0,
                        rely= 0,
                        relwidth= 1,
                        relheight= 1)

    def frames(self):
        self.frame1 = CTkFrame(self.root,
                               fg_color= 'transparent')
        self.frame1.place(relx= 0,
                          rely= 0,
                          relwidth= 1,
                          relheight= 1)

    def wgt_frame1(self):
        self.lb_titulo = CTkLabel(self.frame1,
                                  text="Backup Maximus",
                                  text_color="black",
                                  font=("Noto Sans", 36, "bold"))
        self.lb_titulo.place(relx= 0.32,
                             rely= 0.1)

        self.acesso_entry = CTkEntry(self.frame1,
                                     placeholder_text= "Acesso",
                                     placeholder_text_color= "#828282",
                                     text_color= "black",
                                     fg_color= "#eaeaea",
                                     corner_radius= 5,
                                     font=("Noto Sans", 20),
                                     justify= "center")
        self.acesso_entry.place(relx= 0.2,
                                rely= 0.4,
                                relwidth= 0.6,
                                relheight= 0.1)
        
        self.senha_entry = CTkEntry(self.frame1,
                                     placeholder_text= "Senha",
                                     placeholder_text_color= "#828282",
                                     text_color= "black",
                                     fg_color= "#eaeaea",
                                     corner_radius= 5,
                                     font=("Noto Sans", 20),
                                     show="*",
                                     justify= "center")
        self.senha_entry.place(relx= 0.2,
                                rely= 0.55,
                                relwidth= 0.6,
                                relheight= 0.1)
        
        self.bt_continuar = CTkButton(self.frame1,
                                 fg_color=("black", "black"),
                                 hover_color=("darkgray", "darkgray"),
                                 text="Continuar",
                                 font=("Noto Sans", 20),
                                 corner_radius= 5,
                                 command= self.login)
        self.bt_continuar.place(relx= 0.4,
                                rely= 0.7,
                                relwidth= 0.2,
                                relheight= 0.08)
        
    



App()