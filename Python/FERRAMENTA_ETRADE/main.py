import tkinter as tk
from tkinter import messagebox, ttk
import ttkbootstrap as tb
from ttkbootstrap.constants import *
import pyodbc
import configparser
import os
import threading
from datetime import datetime

# =============================================================================
# Configuração do arquivo de conexão
# =============================================================================
CONFIG_DIR = r"C:\MAXIMUS\Ferramenta_Etrade"
CONFIG_FILE = os.path.join(CONFIG_DIR, "conexao.conf")


def ensure_config_dir():
    if not os.path.exists(CONFIG_DIR):
        os.makedirs(CONFIG_DIR)


def load_config():
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE)
    if "CONEXAO" in config:
        return config["CONEXAO"]
    return None


def save_config(server, database, auth_type, user, password):
    ensure_config_dir()
    config = configparser.ConfigParser()
    config["CONEXAO"] = {
        "server": server,
        "database": database,
        "auth_type": auth_type,
        "user": user,
        "password": password,
    }
    with open(CONFIG_FILE, "w") as f:
        config.write(f)


# =============================================================================
# Diálogo de conexão inicial
# =============================================================================
class ConnectionDialog(tb.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Conexão ao SQL Server")
        self.geometry("400x300")
        self.resizable(False, False)
        self.result = None  # (server, database, auth_type, user, password)
        self.grab_set()

        # Tentar carregar configuração salva
        saved = load_config()
        server_val = saved.get("server", "localhost") if saved else "localhost"
        db_val = saved.get("database", "ETRADE") if saved else "ETRADE"
        auth_val = saved.get("auth_type", "windows") if saved else "windows"
        user_val = saved.get("user", "") if saved else ""
        pass_val = saved.get("password", "") if saved else ""

        frame = tb.Frame(self, padding=20)
        frame.pack(fill=BOTH, expand=YES)

        # Server
        tb.Label(frame, text="Servidor:").grid(row=0, column=0, sticky=W, pady=5)
        self.server_entry = tb.Entry(frame, width=30)
        self.server_entry.insert(0, server_val)
        self.server_entry.grid(row=0, column=1, pady=5)

        # Database
        tb.Label(frame, text="Banco de dados:").grid(row=1, column=0, sticky=W, pady=5)
        self.db_entry = tb.Entry(frame, width=30)
        self.db_entry.insert(0, db_val)
        self.db_entry.grid(row=1, column=1, pady=5)

        # Auth type
        tb.Label(frame, text="Autenticação:").grid(row=2, column=0, sticky=W, pady=5)
        self.auth_var = tk.StringVar(value=auth_val)
        rb_win = tb.Radiobutton(
            frame,
            text="Windows",
            variable=self.auth_var,
            value="windows",
            command=self.toggle_auth,
        )
        rb_sql = tb.Radiobutton(
            frame,
            text="SQL Server",
            variable=self.auth_var,
            value="sql",
            command=self.toggle_auth,
        )
        rb_win.grid(row=2, column=1, sticky=W)
        rb_sql.grid(row=3, column=1, sticky=W)

        # Usuário e senha
        self.user_label = tb.Label(frame, text="Usuário:")
        self.user_label.grid(row=4, column=0, sticky=W, pady=5)
        self.user_entry = tb.Entry(frame, width=30)
        self.user_entry.insert(0, user_val)
        self.user_entry.grid(row=4, column=1, pady=5)

        self.pass_label = tb.Label(frame, text="Senha:")
        self.pass_label.grid(row=5, column=0, sticky=W, pady=5)
        self.pass_entry = tb.Entry(frame, width=30, show="*")
        self.pass_entry.insert(0, pass_val)
        self.pass_entry.grid(row=5, column=1, pady=5)

        self.toggle_auth()

        # Botões
        btn_frame = tb.Frame(frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        tb.Button(
            btn_frame, text="Conectar", bootstyle=SUCCESS, command=self.test_and_close
        ).pack(side=LEFT, padx=5)
        tb.Button(
            btn_frame, text="Cancelar", bootstyle=DANGER, command=self.destroy
        ).pack(side=LEFT, padx=5)

    def toggle_auth(self):
        if self.auth_var.get() == "windows":
            self.user_entry.config(state=DISABLED)
            self.pass_entry.config(state=DISABLED)
        else:
            self.user_entry.config(state=NORMAL)
            self.pass_entry.config(state=NORMAL)

    def test_and_close(self):
        server = self.server_entry.get().strip()
        database = self.db_entry.get().strip()
        auth = self.auth_var.get()
        user = self.user_entry.get().strip() if auth == "sql" else ""
        password = self.pass_entry.get().strip() if auth == "sql" else ""

        if not server or not database:
            messagebox.showerror("Erro", "Servidor e banco de dados são obrigatórios.")
            return

        try:
            conn_str = build_connection_string(server, database, auth, user, password)
            conn = pyodbc.connect(conn_str, timeout=5)
            conn.close()
            save_config(server, database, auth, user, password)
            self.result = (server, database, auth, user, password)
            self.destroy()
        except Exception as e:
            messagebox.showerror(
                "Erro de conexão", f"Não foi possível conectar:\n{str(e)}"
            )


def build_connection_string(server, database, auth_type, user, password):
    if auth_type == "windows":
        return f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"
    else:
        return f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server};DATABASE={database};UID={user};PWD={password};"


# =============================================================================
# Janela principal
# =============================================================================
class MainApp(tb.Window):
    def __init__(self):
        super().__init__(themename="darkly")
        self.title("Ferramenta E-Trade - Correção/Relatório Fiscal")
        self.geometry("1200x800")

        self.conn_params = None
        self.connection = None

        # Exibe o diálogo de conexão imediatamente
        self.withdraw()  # esconde a janela principal até conectar
        dialog = ConnectionDialog(self)
        self.wait_window(dialog)

        if not dialog.result:
            self.destroy()
            return

        self.conn_params = dialog.result

        # Tenta conectar
        self.connect_db()
        if not self.connection:
            messagebox.showerror(
                "Erro", "Não foi possível conectar ao banco. O programa será encerrado."
            )
            self.destroy()
            return

        # Agora constrói a interface e exibe a janela
        self.deiconify()

        # Variáveis de filtro
        self.data_inicial = tb.StringVar(value="2026-01-01")
        self.data_final = tb.StringVar(value="2026-01-31")
        self.modo = tb.StringVar(value="R")  # R=Relatório, C=Correção
        self.tipo_mov = tb.StringVar(value="T")  # E, S, T

        # Flags (todas S/N)
        self.filtrar_numero_nota = tb.StringVar(value="N")
        self.numero_nota_filtro = tb.StringVar(value="0")
        self.filtrar_modelo = tb.StringVar(value="N")
        self.filtro_modelo = tb.StringVar(value="55")
        self.filtrar_serie = tb.StringVar(value="N")
        self.filtro_serie = tb.StringVar(value="")

        # CFOP
        self.filtrar_cfop = tb.StringVar(value="N")
        self.cfop_filtro = tb.StringVar(value="1403")
        self.corrigir_cfop = tb.StringVar(value="N")
        self.cfop_destino = tb.StringVar(value="1102")

        # ICMS
        self.filtrar_cst_icms = tb.StringVar(value="N")
        self.cst_icms_filtro = tb.StringVar(value="00,100")
        self.corrigir_cst_icms = tb.StringVar(value="N")
        self.cst_icms_destino = tb.StringVar(value="090")
        self.zerar_icms_normal = tb.StringVar(value="N")
        self.zerar_icms_st = tb.StringVar(value="N")

        # PIS
        self.filtrar_cst_pis = tb.StringVar(value="S")
        self.cst_pis_filtro = tb.StringVar(value="04,06")
        self.corrigir_cst_pis = tb.StringVar(value="N")
        self.cst_pis_destino = tb.StringVar(value="01")
        self.zerar_pis = tb.StringVar(value="N")

        # COFINS
        self.filtrar_cst_cofins = tb.StringVar(value="S")
        self.cst_cofins_filtro = tb.StringVar(value="04,06")
        self.corrigir_cst_cofins = tb.StringVar(value="N")
        self.cst_cofins_destino = tb.StringVar(value="01")
        self.zerar_cofins = tb.StringVar(value="N")

        self.build_ui()

        # Conectar automaticamente
        self.connect_db()
        if not self.connection:
            messagebox.showerror(
                "Erro", "Não foi possível conectar ao banco. O programa será encerrado."
            )
            self.destroy()
            return

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def connect_db(self):
        try:
            server, database, auth, user, password = self.conn_params
            conn_str = build_connection_string(server, database, auth, user, password)
            self.connection = pyodbc.connect(conn_str, timeout=10)
        except Exception as e:
            messagebox.showerror("Erro de conexão", str(e))
            self.connection = None

    def build_ui(self):
        # Barra de status
        self.status_var = tb.StringVar(value="Pronto")
        status_bar = tb.Label(
            self, textvariable=self.status_var, relief=SUNKEN, anchor=W, bootstyle=INFO
        )
        status_bar.pack(side=BOTTOM, fill=X)

        # Notebook (abas)
        notebook = tb.Notebook(self)
        notebook.pack(fill=BOTH, expand=YES, padx=10, pady=10)

        # Aba Geral
        tab_geral = tb.Frame(notebook)
        notebook.add(tab_geral, text="GERAL")
        self.build_aba_geral(tab_geral)

        # Aba CFOP
        tab_cfop = tb.Frame(notebook)
        notebook.add(tab_cfop, text="CFOP")
        self.build_aba_cfop(tab_cfop)

        # Aba ICMS
        tab_icms = tb.Frame(notebook)
        notebook.add(tab_icms, text="ICMS")
        self.build_aba_icms(tab_icms)

        # Aba PIS
        tab_pis = tb.Frame(notebook)
        notebook.add(tab_pis, text="PIS")
        self.build_aba_pis(tab_pis)

        # Aba COFINS
        tab_cofins = tb.Frame(notebook)
        notebook.add(tab_cofins, text="COFINS")
        self.build_aba_cofins(tab_cofins)

        # Frame de execução
        exec_frame = tb.Frame(self)
        exec_frame.pack(fill=X, padx=10, pady=5)
        self.btn_executar = tb.Button(
            exec_frame, text="Executar", bootstyle=PRIMARY, command=self.start_execution
        )
        self.btn_executar.pack(side=LEFT, padx=5)
        self.progress = tb.Progressbar(exec_frame, mode=INDETERMINATE, length=200)
        self.progress.pack(side=LEFT, padx=20)

        # Área de resultados
        result_frame = tb.LabelFrame(self, text="Resultados", padding=5)
        result_frame.pack(fill=BOTH, expand=YES, padx=10, pady=5)

        # Treeview para relatório
        columns = (
            "FILIAL",
            "SEQUENCIA",
            "NOTA_NUMERO",
            "SERIE",
            "MODELO",
            "N_ITEM",
            "PROD_COD",
            "QTDE",
            "VL_UN",
            "VL_SUB",
            "VL_DESC",
            "VL_TOTAL",
            "CFOP",
            "ICMS_CST",
            "ICMS_BC",
            "ICMS_RED",
            "ICMS_ALIQ",
            "ICMS_VL",
            "ICMSST_MVA",
            "ICMSST_BC",
            "ICMSST_ALIQ",
            "ICMSST_VL",
            "PIS_CST",
            "PIS_BC",
            "PIS_ALIQ",
            "PIS_VL",
            "COFINS_CST",
            "COFINS_BC",
            "COFINS_ALIQ",
            "COFINS_VL",
            "CHAVE",
            "TIPO_MOV",
            "CFOP_ORIG_ENTRADA",
            "IDE_ITEM",
        )
        self.tree = tb.Treeview(result_frame, columns=columns, show=HEADINGS, height=15)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor=CENTER)
        scroll_y = tb.Scrollbar(result_frame, orient=VERTICAL, command=self.tree.yview)
        scroll_x = tb.Scrollbar(
            result_frame, orient=HORIZONTAL, command=self.tree.xview
        )
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        self.tree.grid(row=0, column=0, sticky=NSEW)
        scroll_y.grid(row=0, column=1, sticky=NS)
        scroll_x.grid(row=1, column=0, sticky=EW)
        result_frame.grid_rowconfigure(0, weight=1)
        result_frame.grid_columnconfigure(0, weight=1)

        # Texto para log de correção
        self.log_text = tk.Text(result_frame, height=15, wrap=WORD)
        self.log_text.grid(row=0, column=0, sticky=NSEW)
        self.log_text.grid_remove()  # oculto inicialmente

        self.modo.trace("w", self.toggle_result_view)
        self.toggle_result_view()

    def toggle_result_view(self, *args):
        if self.modo.get() == "R":
            self.tree.grid()
            self.log_text.grid_remove()
        else:
            self.tree.grid_remove()
            self.log_text.grid()
            self.log_text.delete(1.0, tk.END)

    # ---- Construtores de abas (simplificado com factory de flags) ----
    def add_flag_row(
        self,
        parent,
        row,
        label_text,
        flag_var,
        entry_var=None,
        entry_state=NORMAL,
        cb=None,
    ):
        tb.Label(parent, text=label_text).grid(
            row=row, column=0, sticky=W, pady=2, padx=5
        )
        frame = tb.Frame(parent)
        frame.grid(row=row, column=1, sticky=W, pady=2)
        rb_sim = tb.Radiobutton(frame, text="Sim", variable=flag_var, value="S")
        rb_nao = tb.Radiobutton(frame, text="Não", variable=flag_var, value="N")
        rb_sim.pack(side=LEFT)
        rb_nao.pack(side=LEFT)
        if entry_var:
            ent = tb.Entry(parent, textvariable=entry_var, state=entry_state, width=15)
            ent.grid(row=row, column=2, padx=5)
            if cb:
                flag_var.trace(
                    "w",
                    lambda *a, v=flag_var, e=ent: e.config(
                        state=NORMAL if v.get() == "S" else DISABLED
                    ),
                )
                ent.config(state=NORMAL if flag_var.get() == "S" else DISABLED)
            return ent
        return None

    def build_aba_geral(self, parent):
        row = 0
        tb.Label(parent, text="Período (AAAA-MM-DD)").grid(
            row=row, column=0, sticky=W, pady=5
        )
        tb.Entry(parent, textvariable=self.data_inicial, width=12).grid(
            row=row, column=1, padx=5
        )
        tb.Label(parent, text="a").grid(row=row, column=2)
        tb.Entry(parent, textvariable=self.data_final, width=12).grid(
            row=row, column=3, padx=5
        )
        row += 1

        tb.Label(parent, text="Modo:").grid(row=row, column=0, sticky=W, pady=5)
        frame = tb.Frame(parent)
        frame.grid(row=row, column=1, sticky=W)
        tb.Radiobutton(frame, text="Relatório", variable=self.modo, value="R").pack(
            side=LEFT
        )
        tb.Radiobutton(frame, text="Correção", variable=self.modo, value="C").pack(
            side=LEFT
        )
        row += 1

        tb.Label(parent, text="Tipo Movimento:").grid(
            row=row, column=0, sticky=W, pady=5
        )
        frame = tb.Frame(parent)
        frame.grid(row=row, column=1, sticky=W)
        tb.Radiobutton(frame, text="Entrada", variable=self.tipo_mov, value="E").pack(
            side=LEFT
        )
        tb.Radiobutton(frame, text="Saída", variable=self.tipo_mov, value="S").pack(
            side=LEFT
        )
        tb.Radiobutton(frame, text="Todos", variable=self.tipo_mov, value="T").pack(
            side=LEFT
        )
        row += 1

        self.add_flag_row(
            parent,
            row,
            "Filtrar Nº Nota:",
            self.filtrar_numero_nota,
            self.numero_nota_filtro,
        )
        row += 1
        self.add_flag_row(
            parent, row, "Filtrar Modelo:", self.filtrar_modelo, self.filtro_modelo
        )
        row += 1
        self.add_flag_row(
            parent, row, "Filtrar Série:", self.filtrar_serie, self.filtro_serie
        )

    def build_aba_cfop(self, parent):
        row = 0
        self.add_flag_row(
            parent, row, "Filtrar CFOP:", self.filtrar_cfop, self.cfop_filtro
        )
        row += 1
        self.add_flag_row(
            parent, row, "Corrigir CFOP:", self.corrigir_cfop, self.cfop_destino
        )

    def build_aba_icms(self, parent):
        row = 0
        self.add_flag_row(
            parent,
            row,
            "Filtrar CST ICMS:",
            self.filtrar_cst_icms,
            self.cst_icms_filtro,
        )
        row += 1
        self.add_flag_row(
            parent,
            row,
            "Corrigir CST ICMS:",
            self.corrigir_cst_icms,
            self.cst_icms_destino,
        )
        row += 1
        self.add_flag_row(parent, row, "Zerar ICMS Normal:", self.zerar_icms_normal)
        row += 1
        self.add_flag_row(parent, row, "Zerar ICMS ST:", self.zerar_icms_st)

    def build_aba_pis(self, parent):
        row = 0
        self.add_flag_row(
            parent, row, "Filtrar CST PIS:", self.filtrar_cst_pis, self.cst_pis_filtro
        )
        row += 1
        self.add_flag_row(
            parent,
            row,
            "Corrigir CST PIS:",
            self.corrigir_cst_pis,
            self.cst_pis_destino,
        )
        row += 1
        self.add_flag_row(parent, row, "Zerar PIS:", self.zerar_pis)

    def build_aba_cofins(self, parent):
        row = 0
        self.add_flag_row(
            parent,
            row,
            "Filtrar CST COFINS:",
            self.filtrar_cst_cofins,
            self.cst_cofins_filtro,
        )
        row += 1
        self.add_flag_row(
            parent,
            row,
            "Corrigir CST COFINS:",
            self.corrigir_cst_cofins,
            self.cst_cofins_destino,
        )
        row += 1
        self.add_flag_row(parent, row, "Zerar COFINS:", self.zerar_cofins)

    # =========================================================================
    # Validação e construção da query
    # =========================================================================
    def validate_inputs(self):
        try:
            datetime.strptime(self.data_inicial.get(), "%Y-%m-%d")
            datetime.strptime(self.data_final.get(), "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Erro", "Datas devem estar no formato AAAA-MM-DD")
            return False

        if self.modo.get() == "C":
            # Pelo menos uma ação de correção deve estar marcada
            if (
                self.corrigir_cfop.get() == "N"
                and self.corrigir_cst_icms.get() == "N"
                and self.zerar_icms_normal.get() == "N"
                and self.zerar_icms_st.get() == "N"
                and self.corrigir_cst_pis.get() == "N"
                and self.corrigir_cst_cofins.get() == "N"
                and self.zerar_pis.get() == "N"
                and self.zerar_cofins.get() == "N"
            ):
                messagebox.showerror("Erro", "Selecione ao menos uma ação de correção.")
                return False

        # Validar listas de CST
        for name, val in [
            ("ICMS", self.cst_icms_filtro.get()),
            ("PIS", self.cst_pis_filtro.get()),
            ("COFINS", self.cst_cofins_filtro.get()),
        ]:
            if self.filtrar_cst_icms.get() == "S" and name == "ICMS":
                if not self.validate_cst_list(val, 2, 3):
                    messagebox.showerror(
                        "Erro",
                        f"CST {name} inválido. Use valores de 2 ou 3 dígitos separados por vírgula.",
                    )
                    return False
            if self.filtrar_cst_pis.get() == "S" and name == "PIS":
                if not self.validate_cst_list(val, 2, 2):
                    messagebox.showerror(
                        "Erro", "CST PIS deve ter exatamente 2 dígitos."
                    )
                    return False
            if self.filtrar_cst_cofins.get() == "S" and name == "COFINS":
                if not self.validate_cst_list(val, 2, 2):
                    messagebox.showerror(
                        "Erro", "CST COFINS deve ter exatamente 2 dígitos."
                    )
                    return False

        # Validar inteiros
        for field, name in [
            (self.numero_nota_filtro.get(), "Número da Nota"),
            (self.filtro_modelo.get(), "Modelo"),
            (self.cfop_filtro.get(), "CFOP filtro"),
            (self.cfop_destino.get(), "CFOP destino"),
        ]:
            if not field.isdigit():
                messagebox.showerror("Erro", f"Campo {name} deve ser numérico.")
                return False

        return True

    def validate_cst_list(self, text, min_len, max_len):
        if not text.strip():
            return False
        items = [x.strip() for x in text.split(",") if x.strip()]
        for item in items:
            if not item.isdigit() or not (min_len <= len(item) <= max_len):
                return False
        return True

    def parse_cst_list(self, text):
        return [x.strip() for x in text.split(",") if x.strip()]

    def build_where_clause(self, include_movimento_join=True):
        """Retorna (where_sql, params) para a cláusula WHERE comum"""
        params = []
        where = "m.Desefetivado = 0 AND m.Efetivado = 1 AND ("
        where += "(mp.Tipo = 'E' AND m.NotaEntradaRecebimento BETWEEN ? AND ?) OR "
        params.append(self.data_inicial.get())
        params.append(self.data_final.get())
        where += "(mp.Tipo = 'S' AND mn.Data_autorizacao BETWEEN ? AND ?) )"
        params.append(self.data_inicial.get())
        params.append(self.data_final.get())

        # Tipo movimento
        if self.tipo_mov.get() != "T":
            where += " AND mp.Tipo = ?"
            params.append(self.tipo_mov.get())

        # Filtro número nota
        if self.filtrar_numero_nota.get() == "S":
            where += " AND m.Nota_Entrada = ?"
            params.append(int(self.numero_nota_filtro.get()))

        # Filtro modelo
        if self.filtrar_modelo.get() == "S":
            where += " AND COALESCE(mn.Modelo, m.Nota_Entrada_Modelo) = ?"
            params.append(int(self.filtro_modelo.get()))

        # Filtro série
        if self.filtrar_serie.get() == "S":
            where += " AND COALESCE(mn.Serie, m.Nota_Entrada_Serie) = ?"
            params.append(self.filtro_serie.get())

        # Filtro CFOP
        if self.filtrar_cfop.get() == "S":
            where += " AND mp.CFOP = ?"
            params.append(int(self.cfop_filtro.get()))

        # Filtro CST ICMS
        if self.filtrar_cst_icms.get() == "S":
            csts = self.parse_cst_list(self.cst_icms_filtro.get())
            placeholders = ",".join("?" for _ in csts)
            where += f" AND mp.ICMS_CST IN ({placeholders})"
            params.extend(csts)

        # Filtro CST PIS
        if self.filtrar_cst_pis.get() == "S":
            csts = self.parse_cst_list(self.cst_pis_filtro.get())
            placeholders = ",".join("?" for _ in csts)
            where += f" AND mp.PIS_CST IN ({placeholders})"
            params.extend(csts)

        # Filtro CST COFINS
        if self.filtrar_cst_cofins.get() == "S":
            csts = self.parse_cst_list(self.cst_cofins_filtro.get())
            placeholders = ",".join("?" for _ in csts)
            where += f" AND mp.COFINS_CST IN ({placeholders})"
            params.extend(csts)

        return where, params

    # =========================================================================
    # Execução em thread
    # =========================================================================
    def start_execution(self):
        if not self.connection:
            messagebox.showerror("Erro", "Sem conexão com o banco.")
            return
        if not self.validate_inputs():
            return

        if self.modo.get() == "C":
            if not messagebox.askyesno(
                "Confirmação",
                "ATENÇÃO! Você está prestes a executar CORREÇÕES no banco de dados.\n\n"
                "As alterações são irreversíveis. Deseja continuar?",
            ):
                return

        self.btn_executar.config(state=DISABLED)
        self.progress.start(10)
        self.status_var.set("Executando...")
        threading.Thread(target=self.execute_sql, daemon=True).start()

    def execute_sql(self):
        try:
            if self.modo.get() == "R":
                self.run_report()
            else:
                self.run_correction()
        except Exception as e:
            self.after(
                0, lambda: messagebox.showerror("Erro", f"Falha na execução:\n{str(e)}")
            )
        finally:
            self.after(0, self.finish_execution)

    def finish_execution(self):
        self.progress.stop()
        self.btn_executar.config(state=NORMAL)
        self.status_var.set("Pronto")

    def run_report(self):
        where, params = self.build_where_clause()
        sql = f"""
        SELECT
            mp.FILIAL__CODIGO, m.SEQUENCIA,
            COALESCE(mn.Numero_Nota, m.Nota_Entrada),
            COALESCE(mn.Serie, m.Nota_Entrada_Serie),
            COALESCE(mn.Modelo, m.Nota_Entrada_Modelo),
            mp.LINHA, mp.PRODUTO__CODIGO,
            CAST(mp.QTDE AS FLOAT), CAST(mp.VALOR_UNIT AS FLOAT),
            CAST(mp.VALOR_TOTAL AS FLOAT), CAST(mp.DESC_VALOR AS FLOAT),
            CAST(mp.VALOR_FINAL AS FLOAT), mp.CFOP,
            mp.ICMS_CST, CAST(mp.BASE_ICMS AS FLOAT),
            CAST(mp.pRedBC AS FLOAT), CAST(mp.ICMS_Perc AS FLOAT),
            CAST(mp.VALOR_ICMS AS FLOAT), CAST(mp.ICMS_BCST_MVA AS FLOAT),
            CAST(mp.BASE_ICMS_ST AS FLOAT), CAST(mp.ICMS_Perc_ST AS FLOAT),
            CAST(mp.VALOR_ICMS_ST AS FLOAT), mp.PIS_CST,
            CAST(mp.Base_PIS AS FLOAT), CAST(mp.PIS_Perc AS FLOAT),
            CAST(mp.Valor_PIS AS FLOAT), mp.COFINS_CST,
            CAST(mp.Base_COFINS AS FLOAT), CAST(mp.COFINS_Perc AS FLOAT),
            CAST(mp.Valor_COFINS AS FLOAT),
            COALESCE(m.Nota_Entrada_Chave_Acesso, mn.Chave_Acesso, NULL),
            mp.TIPO, mp.CFOP_ORIGINAL, mp.ide
        FROM Movimento_Produto mp
        INNER JOIN Movimento m ON m.IDE = mp.Movimento__Ide
        LEFT JOIN Movimento_NFe mn ON m.ide = mn.Movimento__Ide
        WHERE {where}
        ORDER BY m.SEQUENCIA
        """
        cursor = self.connection.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        # Atualizar Treeview na thread principal
        self.after(0, lambda: self.populate_tree(rows))

    def populate_tree(self, rows):
        for i in self.tree.get_children():
            self.tree.delete(i)
        for row in rows:
            self.tree.insert(
                "", END, values=[str(val) if val is not None else "" for val in row]
            )

    def run_correction(self):
        cursor = self.connection.cursor()
        try:
            conn = self.connection
            conn.autocommit = False

            where, params = self.build_where_clause()
            log_msgs = []

            # Função auxiliar para executar update
            def exec_update(set_clause, set_params, action_name):
                sql = f"""
                UPDATE mp SET {set_clause}
                FROM Movimento_Produto mp
                INNER JOIN Movimento m ON m.IDE = mp.Movimento__Ide
                LEFT JOIN Movimento_NFe mn ON m.ide = mn.Movimento__Ide
                WHERE {where}
                """
                full_params = set_params + params
                cursor.execute(sql, full_params)
                affected = cursor.rowcount
                log_msgs.append(f"{action_name}: {affected} linhas afetadas.")

            if self.corrigir_cfop.get() == "S":
                exec_update("CFOP = ?", [int(self.cfop_destino.get())], "Correção CFOP")
            if self.corrigir_cst_icms.get() == "S":
                exec_update(
                    "ICMS_CST = ?", [self.cst_icms_destino.get()], "Correção CST ICMS"
                )
            if self.zerar_icms_normal.get() == "S":
                exec_update(
                    "Base_ICMS = 0, Valor_ICMS = 0, ICMS_Perc = 0, pRedBC = 0",
                    [],
                    "Zerar ICMS Normal",
                )
            if self.zerar_icms_st.get() == "S":
                exec_update(
                    "Base_ICMS_ST = 0, Valor_ICMS_ST = 0, ICMS_Perc_ST = 0, pRedBCST = 0",
                    [],
                    "Zerar ICMS ST",
                )
            if self.corrigir_cst_pis.get() == "S":
                exec_update(
                    "PIS_CST = ?", [self.cst_pis_destino.get()], "Correção CST PIS"
                )
            if self.corrigir_cst_cofins.get() == "S":
                exec_update(
                    "COFINS_CST = ?",
                    [self.cst_cofins_destino.get()],
                    "Correção CST COFINS",
                )
            if self.zerar_pis.get() == "S":
                exec_update(
                    "Base_PIS = 0, Valor_PIS = 0, PIS_Perc = 0", [], "Zerar PIS"
                )
            if self.zerar_cofins.get() == "S":
                exec_update(
                    "Base_COFINS = 0, Valor_COFINS = 0, COFINS_Perc = 0",
                    [],
                    "Zerar COFINS",
                )

            # Recalcular totais (conforme script original)
            recalc_sql = f"""
            UPDATE m
            SET
                Base_ICMS = ISNULL(t.Base_ICMS, 0),
                Valor_ICMS = ISNULL(t.Valor_ICMS, 0),
                Base_ICMS_ST = ISNULL(t.Base_ICMS_ST, 0),
                Valor_ICMS_ST = ISNULL(t.Valor_ICMS_ST, 0),
                Base_PIS = ISNULL(t.Base_PIS, 0),
                Valor_PIS = ISNULL(t.Valor_PIS, 0),
                Base_COFINS = ISNULL(t.Base_COFINS, 0),
                Valor_COFINS = ISNULL(t.Valor_COFINS, 0)
            FROM Movimento m
            INNER JOIN (
                SELECT movimento__ide,
                    SUM(Base_ICMS) AS Base_ICMS,
                    SUM(Valor_ICMS) AS Valor_ICMS,
                    SUM(Base_ICMS_ST) AS Base_ICMS_ST,
                    SUM(Valor_ICMS_ST) AS Valor_ICMS_ST,
                    SUM(Base_PIS) AS Base_PIS,
                    SUM(Valor_PIS) AS Valor_PIS,
                    SUM(Base_COFINS) AS Base_COFINS,
                    SUM(Valor_COFINS) AS Valor_COFINS
                FROM Movimento_Produto
                GROUP BY movimento__ide
            ) t ON t.movimento__ide = m.ide
            LEFT JOIN Movimento_NFe mn ON m.ide = mn.Movimento__Ide
            LEFT JOIN Movimento_Produto mp ON m.Ide = mp.Movimento__Ide
            WHERE m.Desefetivado = 0 AND m.Efetivado = 1
            AND (
                (mp.Tipo = 'E' AND m.NotaEntradaRecebimento BETWEEN ? AND ?)
                OR (mp.Tipo = 'S' AND mn.Data_autorizacao BETWEEN ? AND ?)
            )
            """
            recalc_params = [
                self.data_inicial.get(),
                self.data_final.get(),
                self.data_inicial.get(),
                self.data_final.get(),
            ]
            cursor.execute(recalc_sql, recalc_params)
            affected_recalc = cursor.rowcount
            log_msgs.append(
                f"Recálculo de totais: {affected_recalc} movimentos atualizados."
            )

            conn.commit()
            self.after(
                0,
                lambda: messagebox.showinfo(
                    "Sucesso", "Correção concluída com sucesso!"
                ),
            )
            self.after(0, lambda: self.show_log("\n".join(log_msgs)))
        except Exception as e:
            conn.rollback()
            raise e

    def show_log(self, text):
        self.log_text.delete(1.0, tk.END)
        self.log_text.insert(tk.END, text)

    def on_close(self):
        if self.connection:
            self.connection.close()
        self.destroy()


# =============================================================================
# Ponto de entrada
# =============================================================================
if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
