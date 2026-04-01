import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import subprocess
import os


class IsqlExecutor:
    def __init__(self):
        self.root = ttk.Window(themename="darkly")
        self.root.title("Executor Isql Firebird 2.5")
        # Tamanhos fixos para cada aba (largura x altura)
        # Ajustei esses valores empiricamente; você pode modificá-los conforme necessário
        self.size_basicas = "800x450"  # Largura 800, Altura 450
        self.size_param = "800x750"  # Para comportar mais linhas de parâmetros
        self.root.geometry(self.size_basicas)
        self.root.resizable(False, False)  # Impede redimensionamento manual

        # Caminhos padrão
        self.isql_path = r"C:\Program Files\Firebird\Firebird_2_5\bin\isql.exe"
        self.default_db_folder = r"C:\Program Files (x86)\Eagle\Eagle Gestao\Data"

        # Variáveis de controle para cada flag
        self.arquivo_sql = tk.StringVar()
        self.conexao_db = tk.StringVar()

        # Flags (checkboxes e entradas associadas)
        self.flag_a = tk.BooleanVar()  # -a
        self.flag_b = tk.BooleanVar()  # -b
        self.flag_cache = tk.BooleanVar()
        self.cache_valor = tk.StringVar(value="")
        self.flag_charset = tk.BooleanVar()
        self.charset_valor = tk.StringVar(value="")
        self.flag_database = tk.BooleanVar()
        self.database_valor = tk.StringVar(value="")
        self.flag_e = tk.BooleanVar()  # -e
        self.flag_ex = tk.BooleanVar()  # -ex
        self.flag_f = tk.BooleanVar()  # -f (fetch password, mas manteremos fixo)
        self.f_valor = tk.StringVar(value="")  # arquivo de senha
        self.flag_m = tk.BooleanVar()  # -m
        self.flag_m2 = tk.BooleanVar()  # -m2
        self.flag_n = tk.BooleanVar()  # -n (no autocommit)
        self.flag_nod = tk.BooleanVar()  # -nod
        self.flag_now = tk.BooleanVar()  # -now
        self.flag_output = tk.BooleanVar()
        self.output_valor = tk.StringVar(value="")
        self.flag_pagelength = tk.BooleanVar()
        self.pagelength_valor = tk.StringVar(value="")
        self.flag_q = tk.BooleanVar()  # -q
        self.flag_role = tk.BooleanVar()
        self.role_valor = tk.StringVar(value="")
        self.flag_r2 = tk.BooleanVar()
        self.r2_valor = tk.StringVar(value="")
        self.flag_sqldialect = tk.BooleanVar()
        self.sqldialect_valor = tk.StringVar(value="3")
        self.flag_terminator = tk.BooleanVar()
        self.terminator_valor = tk.StringVar(value=";")
        self.flag_tr = tk.BooleanVar()  # -tr (trusted)
        self.flag_x = tk.BooleanVar()  # -x (extract)
        self.flag_z = tk.BooleanVar()  # -z (show version)

        self.criar_widgets()

    def criar_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=BOTH, expand=True)

        # Frame superior com seleção de arquivo SQL e conexão
        top_frame = ttk.LabelFrame(main_frame, text="Arquivo e Conexão", padding=10)
        top_frame.pack(fill=X, pady=5)

        ttk.Label(top_frame, text="Arquivo SQL:").grid(
            row=0, column=0, sticky=W, pady=5
        )
        self.entry_sql = ttk.Entry(
            top_frame, textvariable=self.arquivo_sql, state="readonly"
        )
        self.entry_sql.grid(row=0, column=1, padx=5, sticky=EW)
        ttk.Button(
            top_frame, text="Procurar", command=self.selecionar_sql, bootstyle="primary"
        ).grid(row=0, column=2, padx=5)

        ttk.Label(top_frame, text="Conexão (alias ou .fdb):").grid(
            row=1, column=0, sticky=W, pady=5
        )
        self.entry_conexao = ttk.Entry(top_frame, textvariable=self.conexao_db)
        self.entry_conexao.grid(row=1, column=1, padx=5, sticky=EW)
        ttk.Button(
            top_frame,
            text="Selecionar .fdb",
            command=self.selecionar_fdb,
            bootstyle="primary",
        ).grid(row=1, column=2, padx=5)

        top_frame.columnconfigure(1, weight=1)

        # Frame para flags (Notebook)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=BOTH, expand=True, pady=10)
        # Vincula evento de troca de aba para redimensionar a janela
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

        # Aba 1: Flags básicas
        self.frame_basicas = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.frame_basicas, text="Básicas")

        # Preenche a aba básicas
        self.criar_aba_basicas()

        # Aba 2: Flags com parâmetros
        self.frame_param = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.frame_param, text="Com parâmetros")

        # Preenche a aba de parâmetros
        self.criar_aba_param()

        # Botão executar
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=X, pady=5)
        ttk.Button(
            btn_frame,
            text="Executar",
            command=self.executar,
            bootstyle="success",
            width=20,
        ).pack()

        # Área de saída (com altura fixa)
        output_frame = ttk.LabelFrame(main_frame, text="Saída do isql", padding=5)
        output_frame.pack(fill=BOTH, expand=True, pady=5)
        # Define altura mínima para a área de saída (pode ser ajustada)
        output_frame.grid_propagate(False)
        output_frame.config(height=200)  # Altura fixa em pixels

        self.output_text = tk.Text(
            output_frame,
            height=8,
            width=80,
            state=DISABLED,
            bg="#2b2b2b",
            fg="#ffffff",
            insertbackground="white",
            font=("Consolas", 10),
        )
        self.output_text.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar = ttk.Scrollbar(
            output_frame, orient=VERTICAL, command=self.output_text.yview
        )
        scrollbar.pack(side=RIGHT, fill=Y)
        self.output_text["yscrollcommand"] = scrollbar.set

    def criar_aba_basicas(self):
        # Linha 0
        row = 0
        ttk.Checkbutton(
            self.frame_basicas,
            text="-a (all)",
            variable=self.flag_a,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-b (bail)",
            variable=self.flag_b,
            bootstyle="primary",
        ).grid(row=row, column=1, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-e (echo)",
            variable=self.flag_e,
            bootstyle="primary",
        ).grid(row=row, column=2, sticky=W, padx=5, pady=2)
        row += 1

        ttk.Checkbutton(
            self.frame_basicas,
            text="-ex (extract)",
            variable=self.flag_ex,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-m (merge stderr)",
            variable=self.flag_m,
            bootstyle="primary",
        ).grid(row=row, column=1, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-m2 (merge diagnostic)",
            variable=self.flag_m2,
            bootstyle="primary",
        ).grid(row=row, column=2, sticky=W, padx=5, pady=2)
        row += 1

        ttk.Checkbutton(
            self.frame_basicas,
            text="-n (no autocommit DDL)",
            variable=self.flag_n,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-nod (no db triggers)",
            variable=self.flag_nod,
            bootstyle="primary",
        ).grid(row=row, column=1, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-now (no warnings)",
            variable=self.flag_now,
            bootstyle="primary",
        ).grid(row=row, column=2, sticky=W, padx=5, pady=2)
        row += 1

        ttk.Checkbutton(
            self.frame_basicas,
            text="-q (quiet)",
            variable=self.flag_q,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-tr (trusted auth)",
            variable=self.flag_tr,
            bootstyle="primary",
        ).grid(row=row, column=1, sticky=W, padx=5, pady=2)
        ttk.Checkbutton(
            self.frame_basicas,
            text="-x (extract)",
            variable=self.flag_x,
            bootstyle="primary",
        ).grid(row=row, column=2, sticky=W, padx=5, pady=2)
        row += 1

        ttk.Checkbutton(
            self.frame_basicas,
            text="-z (show version)",
            variable=self.flag_z,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)

    def criar_aba_param(self):
        # Cache
        row = 0
        ttk.Checkbutton(
            self.frame_param,
            text="-c (cache)",
            variable=self.flag_cache,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.cache_valor, width=10).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="número de buffers").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Charset
        ttk.Checkbutton(
            self.frame_param,
            text="-ch (charset)",
            variable=self.flag_charset,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.charset_valor, width=15).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="ex: WIN1252, UTF8").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Database name for script
        ttk.Checkbutton(
            self.frame_param,
            text="-d (database)",
            variable=self.flag_database,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.database_valor, width=20).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="nome do banco p/ script").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Fetch password from file
        ttk.Checkbutton(
            self.frame_param,
            text="-f (fetch password)",
            variable=self.flag_f,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.f_valor, width=20).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="arquivo de senha").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Output file
        ttk.Checkbutton(
            self.frame_param,
            text="-o (output)",
            variable=self.flag_output,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.output_valor, width=20).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Button(
            self.frame_param,
            text="Procurar",
            command=self.selecionar_output,
            bootstyle="secondary",
        ).grid(row=row, column=2, padx=5, pady=2)
        row += 1

        # Page length
        ttk.Checkbutton(
            self.frame_param,
            text="-pag (page length)",
            variable=self.flag_pagelength,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.pagelength_valor, width=10).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="tamanho da página").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Role
        ttk.Checkbutton(
            self.frame_param,
            text="-r (role)",
            variable=self.flag_role,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.role_valor, width=15).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="nome da role").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Role quoted
        ttk.Checkbutton(
            self.frame_param,
            text="-r2 (role quoted)",
            variable=self.flag_r2,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.r2_valor, width=15).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="role com identificador quoted").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # SQL dialect
        ttk.Checkbutton(
            self.frame_param,
            text="-s (sqldialect)",
            variable=self.flag_sqldialect,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Combobox(
            self.frame_param,
            textvariable=self.sqldialect_valor,
            values=["1", "2", "3"],
            width=5,
            state="readonly",
        ).grid(row=row, column=1, sticky=W, padx=5, pady=2)
        ttk.Label(self.frame_param, text="dialeto SQL").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

        # Terminator
        ttk.Checkbutton(
            self.frame_param,
            text="-t (terminator)",
            variable=self.flag_terminator,
            bootstyle="primary",
        ).grid(row=row, column=0, sticky=W, padx=5, pady=2)
        ttk.Entry(self.frame_param, textvariable=self.terminator_valor, width=5).grid(
            row=row, column=1, sticky=W, padx=5, pady=2
        )
        ttk.Label(self.frame_param, text="terminador de comando (ex: ;)").grid(
            row=row, column=2, sticky=W, padx=5, pady=2
        )
        row += 1

    def on_tab_changed(self, event):
        """Redimensiona a janela conforme a aba selecionada."""
        current_tab = self.notebook.index(self.notebook.select())
        if current_tab == 0:  # Básicas
            self.root.geometry(self.size_basicas)
        else:  # Parâmetros
            self.root.geometry(self.size_param)

    def log_output(self, mensagem):
        self.output_text.config(state=NORMAL)
        self.output_text.insert(END, mensagem + "\n")
        self.output_text.see(END)
        self.output_text.config(state=DISABLED)
        self.root.update()

    def selecionar_sql(self):
        arquivo = filedialog.askopenfilename(
            title="Selecione o arquivo SQL",
            filetypes=[("Arquivos SQL", "*.sql"), ("Todos os arquivos", "*.*")],
        )
        if arquivo:
            self.arquivo_sql.set(arquivo)
            self.log_output(f"Arquivo SQL: {arquivo}")

    def selecionar_fdb(self):
        initial_dir = (
            self.default_db_folder if os.path.exists(self.default_db_folder) else None
        )
        arquivo = filedialog.askopenfilename(
            title="Selecione o arquivo .fdb",
            filetypes=[("Arquivos Firebird", "*.fdb"), ("Todos os arquivos", "*.*")],
            initialdir=initial_dir,
        )
        if arquivo:
            self.conexao_db.set(arquivo)
            self.log_output(f"Banco: {arquivo}")

    def selecionar_output(self):
        arquivo = filedialog.asksaveasfilename(
            title="Arquivo de saída",
            defaultextension=".txt",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if arquivo:
            self.output_valor.set(arquivo)

    def montar_comando(self):
        cmd = [self.isql_path]

        # Flags sem parâmetro
        if self.flag_a.get():
            cmd.append("-a")
        if self.flag_b.get():
            cmd.append("-b")
        if self.flag_e.get():
            cmd.append("-e")
        if self.flag_ex.get():
            cmd.append("-ex")
        if self.flag_m.get():
            cmd.append("-m")
        if self.flag_m2.get():
            cmd.append("-m2")
        if self.flag_n.get():
            cmd.append("-n")
        if self.flag_nod.get():
            cmd.append("-nod")
        if self.flag_now.get():
            cmd.append("-now")
        if self.flag_q.get():
            cmd.append("-q")
        if self.flag_tr.get():
            cmd.append("-tr")
        if self.flag_x.get():
            cmd.append("-x")
        if self.flag_z.get():
            cmd.append("-z")

        # Flags com parâmetro
        if self.flag_cache.get() and self.cache_valor.get().strip():
            cmd.append("-c")
            cmd.append(self.cache_valor.get().strip())
        if self.flag_charset.get() and self.charset_valor.get().strip():
            cmd.append("-ch")
            cmd.append(self.charset_valor.get().strip())
        if self.flag_database.get() and self.database_valor.get().strip():
            cmd.append("-d")
            cmd.append(self.database_valor.get().strip())
        if self.flag_f.get() and self.f_valor.get().strip():
            cmd.append("-f")
            cmd.append(self.f_valor.get().strip())
        if self.flag_output.get() and self.output_valor.get().strip():
            cmd.append("-o")
            cmd.append(self.output_valor.get().strip())
        if self.flag_pagelength.get() and self.pagelength_valor.get().strip():
            cmd.append("-pag")
            cmd.append(self.pagelength_valor.get().strip())
        if self.flag_role.get() and self.role_valor.get().strip():
            cmd.append("-r")
            cmd.append(self.role_valor.get().strip())
        if self.flag_r2.get() and self.r2_valor.get().strip():
            cmd.append("-r2")
            cmd.append(self.r2_valor.get().strip())
        if self.flag_sqldialect.get() and self.sqldialect_valor.get().strip():
            cmd.append("-s")
            cmd.append(self.sqldialect_valor.get().strip())
        if self.flag_terminator.get() and self.terminator_valor.get().strip():
            cmd.append("-t")
            cmd.append(self.terminator_valor.get().strip())

        # Usuário e senha fixos
        cmd.append("-u")
        cmd.append("SYSDBA")
        cmd.append("-p")
        cmd.append("masterkey")

        # Conexão
        cmd.append(self.conexao_db.get().strip())

        # Arquivo de entrada
        cmd.append("-i")
        cmd.append(self.arquivo_sql.get())

        return cmd

    def executar(self):
        # Validações básicas
        if not self.arquivo_sql.get():
            messagebox.showerror("Erro", "Selecione o arquivo SQL.")
            return
        if not os.path.exists(self.arquivo_sql.get()):
            messagebox.showerror("Erro", "Arquivo SQL não encontrado.")
            return
        if not self.conexao_db.get().strip():
            messagebox.showerror("Erro", "Informe a conexão com o banco.")
            return
        if not os.path.exists(self.isql_path):
            messagebox.showerror(
                "Erro", f"isql.exe não encontrado em:\n{self.isql_path}"
            )
            return

        cmd = self.montar_comando()
        self.log_output("Comando: " + " ".join(cmd))
        self.log_output("Executando...")

        try:
            processo = subprocess.run(
                cmd, capture_output=True, text=True, encoding="cp850", errors="replace"
            )
            if processo.stdout:
                self.log_output("--- SAÍDA ---")
                self.log_output(processo.stdout)
            if processo.stderr:
                self.log_output("--- ERROS ---")
                self.log_output(processo.stderr)
            self.log_output(f"Código de retorno: {processo.returncode}")
        except Exception as e:
            self.log_output(f"Erro na execução: {str(e)}")


if __name__ == "__main__":
    app = IsqlExecutor()
    app.root.mainloop()
