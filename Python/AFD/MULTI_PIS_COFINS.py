import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

# Tentar importar calendário (opcional)
try:
    from tkcalendar import DateEntry

    HAS_CALENDAR = True
except ImportError:
    HAS_CALENDAR = False


# ============================================================
# FUNÇÕES AUXILIARES
# ============================================================
def to_float(text):
    """Converte string com ponto ou vírgula decimal para float."""
    if text is None or str(text).strip() == "":
        return 0.0
    return float(str(text).replace(",", "."))


def parse_number_pattern(text):
    """Interpreta padrões como '1-200,300' e retorna set de inteiros."""
    if not text.strip():
        return set()
    numbers = set()
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            try:
                start, end = part.split("-")
                numbers.update(range(int(start), int(end) + 1))
            except ValueError:
                pass
        else:
            try:
                numbers.add(int(part))
            except ValueError:
                pass
    return numbers


def parse_comma_separated(text):
    """Retorna set de strings não vazias."""
    if not text.strip():
        return set()
    return {s.strip() for s in text.split(",") if s.strip()}


def parse_float_list(text):
    """Retorna set de floats (aceita vírgula ou ponto)."""
    if not text.strip():
        return set()
    vals = set()
    for s in text.split(","):
        s = s.strip()
        try:
            vals.add(to_float(s))
        except ValueError:
            pass
    return vals


def date_from_sped(sped_date):
    """Converte data ddmmaaaa para datetime."""
    try:
        return datetime.strptime(sped_date, "%d%m%Y")
    except (ValueError, TypeError):
        return None


# ============================================================
# CLASSE PRINCIPAL
# ============================================================
class SPEDEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Corretor PIS/COFINS - SPED")
        self.root.geometry("1150x750")
        self.root.minsize(1000, 650)

        self.records = []  # (linha, campos)
        self.docs = []  # hierarquia dos documentos
        self.file_loaded = False
        self.origin_path = ""
        self.dest_path = ""

        # ---------- variáveis dos filtros ----------
        self.var_tipo_mov = tk.StringVar(value="Ambos")
        self.var_tipo_data = tk.StringVar(value="Emissão")
        self.var_periodo = tk.StringVar(value="especifica")
        self.var_data_especifica = tk.StringVar()
        self.var_data_inicio = tk.StringVar()
        self.var_data_fim = tk.StringVar()
        self.var_num_doc = tk.StringVar()
        self.var_modelo_55 = tk.BooleanVar(value=False)
        self.var_modelo_65 = tk.BooleanVar(value=False)
        self.var_serie = tk.StringVar()
        self.var_cfop = tk.StringVar()
        self.var_cod_prod = tk.StringVar()
        self.var_ncm = tk.StringVar()

        # ---------- variáveis de correção ----------
        self.var_cst_filtro = tk.StringVar()
        self.var_cst_destino = tk.StringVar()

        self.var_aliq_pis_filtro = tk.StringVar()
        self.var_aliq_pis_destino = tk.StringVar()
        self.var_aliq_cofins_filtro = tk.StringVar()
        self.var_aliq_cofins_destino = tk.StringVar()

        self.var_recalc_c190 = tk.BooleanVar(value=True)

        self.create_widgets()

    # ============================================================
    # INTERFACE GRÁFICA
    # ============================================================
    def create_widgets(self):
        # ----- Frame superior: caminhos de arquivo -----
        file_frame = ttk.LabelFrame(self.root, text="Arquivos", padding="10")
        file_frame.pack(fill=tk.X, padx=10, pady=5)

        # Origem
        ttk.Label(file_frame, text="Origem:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.origin_entry = ttk.Entry(file_frame, width=70)
        self.origin_entry.grid(row=0, column=1, padx=5)
        ttk.Button(file_frame, text="Procurar...", command=self.browse_origin).grid(
            row=0, column=2, padx=5
        )
        ttk.Button(file_frame, text="Carregar", command=self.load_origin).grid(
            row=0, column=3, padx=10
        )

        # Destino
        ttk.Label(file_frame, text="Destino:").grid(
            row=1, column=0, sticky=tk.W, padx=5, pady=5
        )
        self.dest_entry = ttk.Entry(file_frame, width=70)
        self.dest_entry.grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(file_frame, text="Procurar...", command=self.browse_dest).grid(
            row=1, column=2, padx=5, pady=5
        )

        # ----- Frame principal (filtros + correções) -----
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Painel esquerdo: filtros do documento
        left_frame = ttk.LabelFrame(
            main_frame, text="Filtros do Documento (C100)", padding="10"
        )
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Tipo de movimento
        frm_mov = ttk.Frame(left_frame)
        frm_mov.pack(fill=tk.X, pady=2)
        ttk.Label(frm_mov, text="Tipo Mov.:").pack(side=tk.LEFT)
        for text, val in [
            ("Entrada", "Entrada"),
            ("Saída", "Saída"),
            ("Ambos", "Ambos"),
        ]:
            ttk.Radiobutton(
                frm_mov, text=text, variable=self.var_tipo_mov, value=val
            ).pack(side=tk.LEFT)

        # Filtro por data
        frm_data = ttk.LabelFrame(left_frame, text="Data", padding="5")
        frm_data.pack(fill=tk.X, pady=5)

        frm_tipo_data = ttk.Frame(frm_data)
        frm_tipo_data.pack(fill=tk.X)
        ttk.Label(frm_tipo_data, text="Tipo:").pack(side=tk.LEFT)
        ttk.Radiobutton(
            frm_tipo_data, text="Emissão", variable=self.var_tipo_data, value="Emissão"
        ).pack(side=tk.LEFT)
        ttk.Radiobutton(
            frm_tipo_data,
            text="Entrada/Saída",
            variable=self.var_tipo_data,
            value="Entrada/Saída",
        ).pack(side=tk.LEFT)

        frm_periodo = ttk.Frame(frm_data)
        frm_periodo.pack(fill=tk.X)
        ttk.Label(frm_periodo, text="Período:").pack(side=tk.LEFT)
        ttk.Radiobutton(
            frm_periodo,
            text="Específica",
            variable=self.var_periodo,
            value="especifica",
            command=self.toggle_date_mode,
        ).pack(side=tk.LEFT)
        ttk.Radiobutton(
            frm_periodo,
            text="Período",
            variable=self.var_periodo,
            value="periodo",
            command=self.toggle_date_mode,
        ).pack(side=tk.LEFT)

        # Data específica
        self.frm_data_especifica = ttk.Frame(frm_data)
        self.frm_data_especifica.pack(fill=tk.X, pady=2)
        if HAS_CALENDAR:
            self.cal_data_esp = DateEntry(
                self.frm_data_especifica, date_pattern="dd/MM/yyyy", locale="pt_BR"
            )
            self.cal_data_esp.pack(side=tk.LEFT)
        else:
            self.ent_data_esp = ttk.Entry(
                self.frm_data_especifica,
                textvariable=self.var_data_especifica,
                width=12,
            )
            self.ent_data_esp.pack(side=tk.LEFT)
            ttk.Label(self.frm_data_especifica, text="dd/mm/aaaa").pack(side=tk.LEFT)

        # Período
        self.frm_data_periodo = ttk.Frame(frm_data)
        ttk.Label(self.frm_data_periodo, text="De:").pack(side=tk.LEFT)
        if HAS_CALENDAR:
            self.cal_data_ini = DateEntry(
                self.frm_data_periodo, date_pattern="dd/MM/yyyy", locale="pt_BR"
            )
            self.cal_data_ini.pack(side=tk.LEFT, padx=2)
        else:
            self.ent_data_ini = ttk.Entry(
                self.frm_data_periodo, textvariable=self.var_data_inicio, width=12
            )
            self.ent_data_ini.pack(side=tk.LEFT)
        ttk.Label(self.frm_data_periodo, text="Até:").pack(side=tk.LEFT, padx=(5, 0))
        if HAS_CALENDAR:
            self.cal_data_fim = DateEntry(
                self.frm_data_periodo, date_pattern="dd/MM/yyyy", locale="pt_BR"
            )
            self.cal_data_fim.pack(side=tk.LEFT)
        else:
            self.ent_data_fim = ttk.Entry(
                self.frm_data_periodo, textvariable=self.var_data_fim, width=12
            )
            self.ent_data_fim.pack(side=tk.LEFT)

        self.toggle_date_mode()  # inicializa exibição correta

        # Número do documento
        frm_num = ttk.Frame(left_frame)
        frm_num.pack(fill=tk.X, pady=2)
        ttk.Label(frm_num, text="Nº Doc:").pack(side=tk.LEFT)
        ttk.Entry(frm_num, textvariable=self.var_num_doc, width=30).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Label(frm_num, text="(ex: 1-200,300)").pack(side=tk.LEFT)

        # Modelo
        frm_mod = ttk.Frame(left_frame)
        frm_mod.pack(fill=tk.X, pady=2)
        ttk.Label(frm_mod, text="Modelo:").pack(side=tk.LEFT)
        ttk.Checkbutton(frm_mod, text="55 (NF-e)", variable=self.var_modelo_55).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Checkbutton(frm_mod, text="65 (NFC-e)", variable=self.var_modelo_65).pack(
            side=tk.LEFT
        )

        # Série
        frm_serie = ttk.Frame(left_frame)
        frm_serie.pack(fill=tk.X, pady=2)
        ttk.Label(frm_serie, text="Série:").pack(side=tk.LEFT)
        ttk.Entry(frm_serie, textvariable=self.var_serie, width=30).pack(
            side=tk.LEFT, padx=5
        )
        ttk.Label(frm_serie, text="(ex: 001,002,4)").pack(side=tk.LEFT)

        # CFOP
        frm_cfop = ttk.Frame(left_frame)
        frm_cfop.pack(fill=tk.X, pady=2)
        ttk.Label(frm_cfop, text="CFOP:").pack(side=tk.LEFT)
        ttk.Entry(frm_cfop, textvariable=self.var_cfop, width=30).pack(
            side=tk.LEFT, padx=5
        )

        # Código do produto
        frm_cod = ttk.Frame(left_frame)
        frm_cod.pack(fill=tk.X, pady=2)
        ttk.Label(frm_cod, text="Cód. Produto:").pack(side=tk.LEFT)
        ttk.Entry(frm_cod, textvariable=self.var_cod_prod, width=30).pack(
            side=tk.LEFT, padx=5
        )

        # NCM
        frm_ncm = ttk.Frame(left_frame)
        frm_ncm.pack(fill=tk.X, pady=2)
        ttk.Label(frm_ncm, text="NCM:").pack(side=tk.LEFT)
        ttk.Entry(frm_ncm, textvariable=self.var_ncm, width=30).pack(
            side=tk.LEFT, padx=5
        )

        # ----- Painel direito: correções -----
        right_frame = ttk.LabelFrame(
            main_frame, text="Correções PIS/COFINS", padding="10"
        )
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # CST
        frm_cst = ttk.Frame(right_frame)
        frm_cst.pack(fill=tk.X, pady=5)
        ttk.Label(frm_cst, text="CST Filtro:").grid(
            row=0, column=0, sticky=tk.W, padx=5
        )
        self.ent_cst_filtro = ttk.Entry(
            frm_cst, textvariable=self.var_cst_filtro, width=12
        )
        self.ent_cst_filtro.grid(row=0, column=1, padx=5)
        ttk.Label(frm_cst, text="CST Destino:").grid(
            row=0, column=2, sticky=tk.W, padx=5
        )
        vcmd_cst = (self.root.register(self.validate_cst), "%P")
        self.ent_cst_destino = ttk.Entry(
            frm_cst,
            textvariable=self.var_cst_destino,
            width=5,
            validate="key",
            validatecommand=vcmd_cst,
        )
        self.ent_cst_destino.grid(row=0, column=3, padx=5)

        # Alíquota PIS
        frm_aliq_pis = ttk.Frame(right_frame)
        frm_aliq_pis.pack(fill=tk.X, pady=5)
        ttk.Label(frm_aliq_pis, text="Alíquota PIS Filtro:").grid(
            row=0, column=0, sticky=tk.W, padx=5
        )
        self.ent_aliq_pis_filtro = ttk.Entry(
            frm_aliq_pis, textvariable=self.var_aliq_pis_filtro, width=12
        )
        self.ent_aliq_pis_filtro.grid(row=0, column=1, padx=5)
        ttk.Label(frm_aliq_pis, text="Alíquota PIS Destino:").grid(
            row=0, column=2, sticky=tk.W, padx=5
        )
        self.ent_aliq_pis_destino = ttk.Entry(
            frm_aliq_pis, textvariable=self.var_aliq_pis_destino, width=10
        )
        self.ent_aliq_pis_destino.grid(row=0, column=3, padx=5)

        # Alíquota COFINS
        frm_aliq_cofins = ttk.Frame(right_frame)
        frm_aliq_cofins.pack(fill=tk.X, pady=5)
        ttk.Label(frm_aliq_cofins, text="Alíquota COFINS Filtro:").grid(
            row=0, column=0, sticky=tk.W, padx=5
        )
        self.ent_aliq_cofins_filtro = ttk.Entry(
            frm_aliq_cofins, textvariable=self.var_aliq_cofins_filtro, width=12
        )
        self.ent_aliq_cofins_filtro.grid(row=0, column=1, padx=5)
        ttk.Label(frm_aliq_cofins, text="Alíquota COFINS Destino:").grid(
            row=0, column=2, sticky=tk.W, padx=5
        )
        self.ent_aliq_cofins_destino = ttk.Entry(
            frm_aliq_cofins, textvariable=self.var_aliq_cofins_destino, width=10
        )
        self.ent_aliq_cofins_destino.grid(row=0, column=3, padx=5)

        # Botão Ajustar Base de Cálculo
        self.btn_ajuste_base = ttk.Button(
            right_frame,
            text="Ajustar Base de Cálculo",
            command=self.ajustar_base_calculo,
        )
        self.btn_ajuste_base.pack(pady=10, fill=tk.X)

        # Check recálculo C190
        ttk.Checkbutton(
            right_frame,
            text="Recalcular C190 automaticamente",
            variable=self.var_recalc_c190,
        ).pack(anchor=tk.W, pady=5)

        # Botão Executar Correções
        self.btn_corrigir = ttk.Button(
            right_frame, text="Executar Correções", command=self.executar_correcoes
        )
        self.btn_corrigir.pack(pady=5, fill=tk.X)

        # Botão Recalcular C190 manual
        self.btn_recalc = ttk.Button(
            right_frame,
            text="Recalcular C190 Manualmente",
            command=self.recalc_c190_all,
        )
        self.btn_recalc.pack(pady=5, fill=tk.X)

    # Validação CST destino: no máximo 2 dígitos
    def validate_cst(self, value):
        if value == "":
            return True
        return len(value) <= 2 and value.isdigit()

    def toggle_date_mode(self):
        if self.var_periodo.get() == "especifica":
            self.frm_data_especifica.pack(fill=tk.X, pady=2)
            self.frm_data_periodo.pack_forget()
        else:
            self.frm_data_especifica.pack_forget()
            self.frm_data_periodo.pack(fill=tk.X, pady=2)

    def browse_origin(self):
        path = filedialog.askopenfilename(
            title="Selecione o arquivo SPED de origem",
            filetypes=[("Arquivos SPED", "*.txt *.sped"), ("Todos", "*.*")],
        )
        if path:
            self.origin_entry.delete(0, tk.END)
            self.origin_entry.insert(0, path)

    def browse_dest(self):
        path = filedialog.asksaveasfilename(
            title="Selecione o arquivo de destino",
            defaultextension=".txt",
            filetypes=[("Arquivos SPED", "*.txt"), ("Todos", "*.*")],
        )
        if path:
            self.dest_entry.delete(0, tk.END)
            self.dest_entry.insert(0, path)

    def load_origin(self):
        path = self.origin_entry.get().strip()
        if not path:
            messagebox.showwarning(
                "Aviso", "Selecione ou digite o caminho do arquivo de origem."
            )
            return
        try:
            with open(path, "r", encoding="latin-1") as f:
                lines = f.readlines()
        except UnicodeDecodeError:
            with open(path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível ler o arquivo:\n{e}")
            return
        self.records = []
        self.docs = []
        for line in lines:
            line = line.strip()
            if not line.startswith("|"):
                continue
            parts = line.split("|")
            fields = parts[1:-1]  # remove delimitadores vazios
            self.records.append((line, fields))
        self.build_hierarchy()
        self.file_loaded = True
        self.origin_path = path
        messagebox.showinfo(
            "Sucesso", f"Arquivo carregado: {len(self.records)} registros"
        )

    def build_hierarchy(self):
        self.docs = []
        i = 0
        while i < len(self.records):
            line, fields = self.records[i]
            if fields[0] == "C100":
                doc = {
                    "c100": (i, fields),
                    "c170": [],
                    "c175": [],
                    "c190": [],
                    "others": [],
                }
                i += 1
                while i < len(self.records):
                    nxt_fields = self.records[i][1]
                    reg = nxt_fields[0]
                    if reg == "C100":
                        break
                    if reg == "C170":
                        doc["c170"].append(i)
                    elif reg == "C175":
                        doc["c175"].append(i)
                    elif reg == "C190":
                        doc["c190"].append(i)
                    else:
                        doc["others"].append(i)
                    i += 1
                self.docs.append(doc)
            else:
                i += 1

    # ============================================================
    # FILTROS
    # ============================================================
    def doc_passes_filter(self, doc):
        _, c100_fields = self.records[doc["c100"][0]]
        # IND_OPER (campo 1) 0=Entrada, 1=Saída
        ind_oper = c100_fields[1]
        if self.var_tipo_mov.get() == "Entrada" and ind_oper != "0":
            return False
        if self.var_tipo_mov.get() == "Saída" and ind_oper != "1":
            return False

        # Data
        dt_doc = date_from_sped(c100_fields[9]) if c100_fields[9] else None
        dt_es = date_from_sped(c100_fields[10]) if len(c100_fields) > 10 else None
        tipo_data = self.var_tipo_data.get()
        dt_ref = dt_doc if tipo_data == "Emissão" else dt_es

        if self.var_periodo.get() == "especifica":
            if HAS_CALENDAR:
                target = self.cal_data_esp.get_date()
            else:
                target = datetime.strptime(self.var_data_especifica.get(), "%d/%m/%Y") if self.var_data_especifica.get() else None
            if target and (dt_ref is None or dt_ref.date() != target):
                return False
        else:
            if HAS_CALENDAR:
                ini = self.cal_data_ini.get_date()
                fim = self.cal_data_fim.get_date()
            else:
                ini = datetime.strptime(self.var_data_inicio.get(), "%d/%m/%Y") if self.var_data_inicio.get() else None
                fim = datetime.strptime(self.var_data_fim.get(), "%d/%m/%Y") if self.var_data_fim.get() else None
            if ini and (dt_ref is None or dt_ref.date() < ini):
                return False
            if fim and dt_ref and dt_ref.date() > fim:
                return False

        # Número documento
        num_pattern = self.var_num_doc.get().strip()
        if num_pattern:
            nums = parse_number_pattern(num_pattern)
            if nums:
                try:
                    if int(c100_fields[7]) not in nums:
                        return False
                except (ValueError, IndexError):
                    return False

        # Modelo
        mod_filters = []
        if self.var_modelo_55.get():
            mod_filters.append("55")
        if self.var_modelo_65.get():
            mod_filters.append("65")
        if mod_filters and c100_fields[4] not in mod_filters:
            return False

        # Série
        serie_pattern = self.var_serie.get().strip()
        if serie_pattern:
            series = parse_number_pattern(serie_pattern)
            if series:
                try:
                    if int(c100_fields[6]) not in series:
                        return False
                except ValueError:
                    # compara como string (zeros à esquerda)
                    if c100_fields[6] not in {
                        str(s).zfill(len(c100_fields[6])) for s in series
                    }:
                        return False

        # Filtros por item: CFOP, Código Produto, NCM (simplificado)
        cfop_filter = parse_comma_separated(self.var_cfop.get())
        cod_prod_filter = parse_comma_separated(self.var_cod_prod.get())
        ncm_filter = parse_comma_separated(self.var_ncm.get())
        if cfop_filter or cod_prod_filter or ncm_filter:
            has_cfop = not cfop_filter
            has_cod = not cod_prod_filter
            # NCM não está no C170, então ignoramos ou poderíamos buscar em 0200; aqui mantemos a interface
            for idx in doc["c170"]:
                _, c170_fields = self.records[idx]
                if cfop_filter and c170_fields[4] in cfop_filter:
                    has_cfop = True
                if cod_prod_filter and c170_fields[2] in cod_prod_filter:
                    has_cod = True
            if not (has_cfop and has_cod):
                return False

        return True

    def get_filtered_docs(self):
        return [doc for doc in self.docs if self.doc_passes_filter(doc)]

    # ============================================================
    # CORREÇÕES
    # ============================================================

    def executar_correcoes(self):
        if not self.file_loaded:
            messagebox.showwarning("Aviso", "Carregue um arquivo de origem primeiro.")
            return

        cst_filtro = parse_comma_separated(self.var_cst_filtro.get())
        cst_destino = self.var_cst_destino.get().strip()

        pis_filtro = parse_float_list(self.var_aliq_pis_filtro.get())
        pis_dest = self.var_aliq_pis_destino.get().strip()
        pis_dest = to_float(pis_dest) if pis_dest else None

        cofins_filtro = parse_float_list(self.var_aliq_cofins_filtro.get())
        cofins_dest = self.var_aliq_cofins_destino.get().strip()
        cofins_dest = to_float(cofins_dest) if cofins_dest else None

        if not any(
            [
                cst_filtro and cst_destino,
                pis_filtro and pis_dest is not None,
                cofins_filtro and cofins_dest is not None,
            ]
        ):
            messagebox.showinfo(
                "Aviso",
                "Preencha ao menos um conjunto de correção (CST, PIS ou COFINS).",
            )
            return

        docs = self.get_filtered_docs()
        if not docs:
            messagebox.showinfo("Aviso", "Nenhum documento corresponde aos filtros.")
            return

        modified = False
        for doc in reversed(docs):
            # --------------------------------------------------------
            # 1. Corrigir itens (C170)
            # --------------------------------------------------------
            for idx in doc["c170"]:
                _, fields = self.records[idx]
                changed = False

                # CST
                if cst_filtro and cst_destino:
                    if fields[5] in cst_filtro:
                        fields[5] = cst_destino
                        changed = True
                    if fields[10] in cst_filtro:
                        fields[10] = cst_destino
                        changed = True

                # Alíquota PIS
                if pis_filtro and pis_dest is not None:
                    try:
                        aliq_pis = float(fields[7]) if fields[7] else 0.0
                        if aliq_pis in pis_filtro:
                            fields[7] = f"{pis_dest:.4f}"
                            changed = True
                    except (ValueError, IndexError):
                        pass

                # Alíquota COFINS
                if cofins_filtro and cofins_dest is not None:
                    try:
                        aliq_cof = float(fields[12]) if fields[12] else 0.0
                        if aliq_cof in cofins_filtro:
                            fields[12] = f"{cofins_dest:.4f}"
                            changed = True
                    except (ValueError, IndexError):
                        pass

                # Recalcular valores se algo mudou
                if changed:
                    try:
                        vl_bc_pis = float(fields[6]) if fields[6] else 0.0
                        aliq_pis = float(fields[7]) if fields[7] else 0.0
                        fields[9] = f"{vl_bc_pis * aliq_pis / 100.0:.2f}"
                    except (ValueError, IndexError):
                        pass
                    try:
                        vl_bc_cof = float(fields[11]) if fields[11] else 0.0
                        aliq_cof = float(fields[12]) if fields[12] else 0.0
                        fields[14] = f"{vl_bc_cof * aliq_cof / 100.0:.2f}"
                    except (ValueError, IndexError):
                        pass
                    self.records[idx] = (self.fields_to_line(fields), fields)
                    modified = True

            # --------------------------------------------------------
            # 2. Regenerar C175 a partir dos C170 (se existiam originalmente)
            # --------------------------------------------------------
            if doc["c175"]:
                self.recalc_c175_for_doc(doc)

            # --------------------------------------------------------
            # 3. Regenerar C190, se solicitado e existente
            # --------------------------------------------------------
            if self.var_recalc_c190.get() and doc["c190"]:
                self.recalc_c190_for_doc(doc)

        # Reconstruir a hierarquia apenas uma vez, após todas as alterações
        self.rebuild_hierarchy_after_changes()

        if modified:
            messagebox.showinfo("Concluído", "Correções aplicadas. Use o campo Destino para salvar.")
        else:
            messagebox.showinfo("Aviso", "Nenhum registro modificado.")

    def ajustar_base_calculo(self):
        if not self.file_loaded:
            messagebox.showwarning("Aviso", "Carregue um arquivo primeiro.")
            return
        docs = self.get_filtered_docs()
        if not docs:
            messagebox.showinfo("Aviso", "Nenhum documento corresponde aos filtros.")
            return
        modified = False
        for doc in docs:
            for idx in doc["c170"]:
                _, fields = self.records[idx]
                try:
                    vl_opr = float(fields[16]) if fields[16] else 0.0
                    vl_icms = float(fields[19]) if fields[19] else 0.0
                except (ValueError, IndexError):
                    continue
                if vl_icms != 0:
                    new_base = vl_opr - vl_icms
                else:
                    new_base = vl_opr
                fields[6] = f"{new_base:.2f}"
                fields[11] = f"{new_base:.2f}"
                try:
                    aliq_pis = float(fields[7]) if fields[7] else 0.0
                    fields[9] = f"{new_base * aliq_pis / 100.0:.2f}"
                except (ValueError, IndexError):
                    pass
                try:
                    aliq_cof = float(fields[12]) if fields[12] else 0.0
                    fields[14] = f"{new_base * aliq_cof / 100.0:.2f}"
                except (ValueError, IndexError):
                    pass
                self.records[idx] = (self.fields_to_line(fields), fields)
                modified = True
            if self.var_recalc_c190.get() and doc["c190"]:
                self.recalc_c190_for_doc(doc)
        if modified:
            messagebox.showinfo("Concluído", "Base de cálculo ajustada.")
        else:
            messagebox.showinfo("Aviso", "Nenhum ajuste necessário.")

    def recalc_c175_for_doc(self, doc):
        """Regenera os registros C175 de um documento a partir dos C170.
        Agrupamento: CFOP, CST_PIS, CST_COFINS, ALIQ_PIS, ALIQ_COFINS.
        """
        groups = {}
        for idx in doc['c170']:
            _, fields = self.records[idx]
            try:
                cfop = fields[4]
                cst_pis = fields[5]
                cst_cof = fields[10]
                aliq_pis = fields[7]
                aliq_cof = fields[12]
                key = (cfop, cst_pis, cst_cof, aliq_pis, aliq_cof)
            except IndexError:
                continue

            if key not in groups:
                groups[key] = {
                    'vl_opr': 0.0, 'vl_desc': 0.0,
                    'vl_bc_pis': 0.0, 'vl_pis': 0.0,
                    'vl_bc_cof': 0.0, 'vl_cof': 0.0,
                    'quant_bc_pis': 0.0, 'quant_bc_cof': 0.0,
                    'cod_cta': fields[15] if len(fields) > 15 else ''
                }

            def add_float(field_val, default=0.0):
                try:
                    return float(field_val) if field_val else default
                except ValueError:
                    return default

            groups[key]['vl_opr']        += add_float(fields[16])
            groups[key]['vl_desc']       += add_float(fields[17])
            groups[key]['vl_bc_pis']     += add_float(fields[6])
            groups[key]['vl_pis']        += add_float(fields[9])
            groups[key]['vl_bc_cof']     += add_float(fields[11])
            groups[key]['vl_cof']        += add_float(fields[14])
            groups[key]['quant_bc_pis']  += add_float(fields[8])
            groups[key]['quant_bc_cof']  += add_float(fields[13])

        # Remove os C175 existentes
        old_indices = sorted(doc['c175'], reverse=True)
        for idx in old_indices:
            del self.records[idx]

        # Ponto de inserção: logo após o último C170 (ou após C100 se não houver C170)
        last_child = doc['c100'][0]  # assume que C100 é a linha inicial do documento
        # Ajusta para o último índice ocupado antes dos C175 originais
        last_child = max(doc['c170'] + doc['others'], default=doc['c100'][0])

        doc['c175'] = []
        new_lines = []
        for key, vals in groups.items():
            cfop, cst_pis, cst_cof, aliq_pis, aliq_cof = key
            fields = [
                'C175',
                cst_pis,
                cst_cof,
                cfop,
                f"{vals['vl_opr']:.2f}",
                f"{vals['vl_desc']:.2f}",
                f"{vals['vl_bc_pis']:.2f}",
                aliq_pis,                         # já formatado pelo C170
                f"{vals['quant_bc_pis']:.6f}" if vals['quant_bc_pis'] != 0 else '0',
                f"{vals['vl_pis']:.2f}",
                f"{vals['vl_bc_cof']:.2f}",
                aliq_cof,
                f"{vals['quant_bc_cof']:.6f}" if vals['quant_bc_cof'] != 0 else '0',
                f"{vals['vl_cof']:.2f}",
                vals['cod_cta']
            ]
            line = '|' + '|'.join(fields) + '|'
            new_lines.append((line, fields))

        # Insere os novos registros na posição correta
        for i, (line, fields) in enumerate(new_lines):
            insert_pos = last_child + 1 + i
            self.records.insert(insert_pos, (line, fields))
            doc['c175'].append(insert_pos)

    def recalc_c190_for_doc(self, doc):
        groups = {}
        for idx in doc["c170"]:
            _, fields = self.records[idx]
            try:
                key = (fields[5], fields[10], fields[4], fields[7], fields[12])
            except IndexError:
                continue
            if key not in groups:
                groups[key] = {
                    "vl_opr": 0.0,
                    "vl_desc": 0.0,
                    "vl_bc_pis": 0.0,
                    "vl_pis": 0.0,
                    "vl_bc_cof": 0.0,
                    "vl_cof": 0.0,
                    "cod_cta": fields[15] if len(fields) > 15 else "",
                }
            try:
                groups[key]["vl_opr"] += float(fields[16]) if fields[16] else 0.0
                groups[key]["vl_desc"] += float(fields[17]) if fields[17] else 0.0
                groups[key]["vl_bc_pis"] += float(fields[6]) if fields[6] else 0.0
                groups[key]["vl_pis"] += float(fields[9]) if fields[9] else 0.0
                groups[key]["vl_bc_cof"] += float(fields[11]) if fields[11] else 0.0
                groups[key]["vl_cof"] += float(fields[14]) if fields[14] else 0.0
            except (ValueError, IndexError):
                continue

        new_c190 = []
        for (cst_pis, cst_cof, cfop, aliq_pis, aliq_cof), vals in groups.items():
            fields = [
                "C190",
                cst_pis,
                cst_cof,
                cfop,
                f"{vals['vl_opr']:.2f}",
                f"{vals['vl_desc']:.2f}",
                f"{vals['vl_bc_pis']:.2f}",
                aliq_pis,
                f"{vals['vl_pis']:.2f}",
                f"{vals['vl_bc_cof']:.2f}",
                aliq_cof,
                f"{vals['vl_cof']:.2f}",
                vals["cod_cta"],
            ]
            new_c190.append(("|" + "|".join(fields) + "|", fields))

        # Remover C190 antigos (de trás para frente)
        old_indices = sorted(doc["c190"], reverse=True)
        for idx in old_indices:
            del self.records[idx]
        # Inserir novos após o último filho
        last_child = max(
            doc["c170"] + doc["c175"] + doc["others"], default=doc["c100"][0]
        )
        doc["c190"] = []
        for i, (line, fields) in enumerate(new_c190):
            insert_pos = last_child + 1 + i
            self.records.insert(insert_pos, (line, fields))
            doc["c190"].append(insert_pos)
        self.rebuild_hierarchy_after_changes()

    def recalc_c190_all(self):
        if not self.file_loaded:
            return
        docs = self.get_filtered_docs()
        for doc in docs:
            if doc["c190"]:
                self.recalc_c190_for_doc(doc)
        messagebox.showinfo(
            "Concluído", "C190 recalculado para os documentos selecionados."
        )

    def rebuild_hierarchy_after_changes(self):
        # Atualiza a hierarquia interna após inserções/remoções
        self.docs = []
        i = 0
        while i < len(self.records):
            fields = self.records[i][1]
            if fields[0] == "C100":
                doc = {
                    "c100": (i, fields),
                    "c170": [],
                    "c175": [],
                    "c190": [],
                    "others": [],
                }
                i += 1
                while i < len(self.records):
                    nxt = self.records[i][1]
                    reg = nxt[0]
                    if reg == "C100":
                        break
                    if reg == "C170":
                        doc["c170"].append(i)
                    elif reg == "C175":
                        doc["c175"].append(i)
                    elif reg == "C190":
                        doc["c190"].append(i)
                    else:
                        doc["others"].append(i)
                    i += 1
                self.docs.append(doc)
            else:
                i += 1

    def fields_to_line(self, fields):
        return "|" + "|".join(fields) + "|"

    # Salvar para o caminho de destino
    def save_to_destination(self):
        path = self.dest_entry.get().strip()
        if not path:
            path = filedialog.asksaveasfilename(
                title="Salvar arquivo corrigido",
                defaultextension=".txt",
                filetypes=[("Arquivos SPED", "*.txt"), ("Todos", "*.*")],
            )
            if not path:
                return False
            self.dest_entry.delete(0, tk.END)
            self.dest_entry.insert(0, path)
        try:
            with open(path, "w", encoding="latin-1") as f:
                for line, _ in self.records:
                    f.write(line + "\n")
            return True
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))
            return False


# ============================================================
# INICIALIZAÇÃO
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = SPEDEditor(root)
    # Botão adicional para salvar explicitamente (já incluso na interface?)
    # Podemos adicionar um botão "Salvar Destino" no file_frame
    save_btn = ttk.Button(
        root, text="Salvar no Destino", command=app.save_to_destination
    )
    save_btn.pack(pady=5)
    root.mainloop()
