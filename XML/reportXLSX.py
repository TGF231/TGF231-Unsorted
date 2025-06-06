import customtkinter as ctk
from tkinter import filedialog, messagebox
from lxml import etree
import openpyxl
import os
import sys
import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configurar o logger
logging.basicConfig(filename="processamento.log", level=logging.INFO)

# Conteúdo padrão para xpath_map.txt
DEFAULT_XPATH_MAP = """# Mapa de XPaths para extração de dados
N NF: //ns:infNFe/ns:ide/ns:nNF
Modelo: //ns:infNFe/ns:ide/ns:mod
Serie: //ns:infNFe/ns:ide/ns:serie
NItem: @nItem
Código: ns:prod/ns:cProd
Produto: ns:prod/ns:xProd
NCM: ns:prod/ns:NCM
Quantidade: ns:prod/ns:qCom
Valor Un: ns:prod/ns:vUnCom
Desconto: ns:prod/ns:vDesc
Valor Prod: ns:prod/ns:vProd
Origem ICMS: ns:imposto/ns:ICMS/*/ns:orig
CST ICMS: ns:imposto/ns:ICMS/*/ns:CST
CFOP: ns:prod/ns:CFOP
BC ICMS: ns:imposto/ns:ICMS/*/ns:vBC
Aliq ICMS: ns:imposto/ns:ICMS/*/ns:pICMS
Valor ICMS: ns:imposto/ns:ICMS/*/ns:vICMS
BC ICMS ST: ns:imposto/ns:ICMS/ns:ICMS60/ns:vBCSTRet
ICMS Sub: ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSubstituto
ICMS Ret: ns:imposto/ns:ICMS/ns:ICMS60/ns:vICMSSTRet
CST PIS: ns:imposto/ns:PIS/*/ns:CST
BC PIS: ns:imposto/ns:PIS/*/ns:vBC
VL PIS: ns:imposto/ns:PIS/*/ns:vPIS
CST COFINS: ns:imposto/ns:COFINS/*/ns:CST
BC COFINS: ns:imposto/ns:COFINS/*/ns:vBC
VL COFINS: ns:imposto/ns:COFINS/*/ns:vCOFINS
# Para modelo57: NomeProduto é natOp do cabeçalho
Produto: model(57)?//ns:ide/ns:natOp
# Exemplo imposto CT-e totalizado
CST: model(57)?//ns:imp/ns:ICMS/*/ns:CST
"""


class ReportGenerator:
    def __init__(self):
        self.xpath_map = self.load_xpath_map()

    def load_xpath_map(self):
        # Determina o diretório de aplicação
        if getattr(sys, "frozen", False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))

        xpath_file = os.path.join(application_path, "xpath_map.txt")
        # Se não existir, cria com conteúdo padrão
        if not os.path.isfile(xpath_file):
            with open(xpath_file, "w", encoding="utf-8") as f:
                f.write(DEFAULT_XPATH_MAP)
            messagebox.showinfo(
                "Mapa Padrão Criado",
                f"Arquivo 'xpath_map.txt' não encontrado. Um mapa de XPaths padrão foi criado em {application_path}.",
            )

        raw_map = {}
        with open(xpath_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if ":" not in line:
                    messagebox.showerror("Erro", f"Formato inválido na linha: {line}")
                    sys.exit(1)
                key, expr = map(str.strip, line.split(":", 1))
                raw_map.setdefault(key, []).append(expr)

        # Processa condições e modelos
        xpath_map = {}
        for key, exprs in raw_map.items():
            parsed = []
            for expr in exprs:
                cond = None
                model = None
                path = expr
                if expr.startswith("condition(") and ")?" in expr:
                    cond_part, path = expr.split(")?", 1)
                    cond = cond_part[len("condition(") :]
                if path.startswith("model(") and ")?" in path:
                    model_part, real_path = path.split(")?", 1)
                    model = model_part[len("model(") : -1]
                    path = real_path
                parsed.append({"xpath": path, "cond": cond, "model": model})
            xpath_map[key] = parsed

        return xpath_map

    def extract_fields(self, elem, ns, modelo):
        row = []
        for key, maps in self.xpath_map.items():
            vals = []
            for m in maps:
                if m["model"] and m["model"] != modelo:
                    continue
                if m["cond"]:
                    cv = elem.xpath(m["cond"], namespaces=ns)
                    if not cv or float(cv[0]) <= 0:
                        continue
                out = elem.xpath(m["xpath"], namespaces=ns)
                if out:
                    first = out[0]
                    vals.append(first.text if hasattr(first, "text") else str(first))
            row.append("; ".join(vals))
        return row

    def process_modelo57(self, root, ns, modelo):
        return self.extract_fields(root, ns, modelo)

    def gerar_relatorio_com_xpaths(self, xml_files, xlsx_file, progress_callback=None):
        if not self.xpath_map:
            messagebox.showerror("Erro", "Mapa de XPaths vazio.")
            return

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Relatório de XMLs"

        headers = list(self.xpath_map.keys()) + ["VL Total"]
        ws.append(headers)

        all_rows = []
        data_lock = threading.Lock()
        total_files = len(xml_files)
        processed = 0

        def process_file(xml_file):
            nonlocal processed
            if os.path.getsize(xml_file) == 0:
                logging.info(f"Ignorado vazio: {xml_file}")
                return
            try:
                tree = etree.parse(xml_file)
            except Exception as e:
                logging.error(f"Erro XML {xml_file}: {e}")
                return

            root = tree.getroot()
            ns_uri = root.nsmap.get(None)
            ns = {"ns": ns_uri}

            modelo = root.xpath("//ns:ide/ns:mod/text()", namespaces=ns)
            modelo = modelo[0] if modelo else ""

            if modelo == "57":
                tl = root.xpath("//ns:imp/text()", namespaces=ns)
                vl_total = tl[0] if tl else ""
            else:
                tn = root.xpath("//ns:total//ns:vNF/text()", namespaces=ns)
                vl_total = tn[0] if tn else ""

            dets = root.xpath(".//ns:det", namespaces=ns)
            rows = []
            if dets and modelo != "57":
                for det in dets:
                    row = self.extract_fields(det, ns, modelo)
                    rows.append(row)
            else:
                row = self.process_modelo57(root, ns, modelo)
                rows.append(row)

            for idx, r in enumerate(rows):
                r.append(vl_total if idx == 0 else "")

            with data_lock:
                processed += 1
                if progress_callback:
                    progress_callback(processed / total_files * 100)
                all_rows.extend(rows)

        with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as executor:
            futures = [executor.submit(process_file, f) for f in xml_files]
            for _ in as_completed(futures):
                pass

        if "N NF" in headers:
            idx = headers.index("N NF")
            all_rows.sort(
                key=lambda r: int(r[idx]) if r[idx].isdigit() else float("inf")
            )

        for r in all_rows:
            ws.append([str(c).replace(".", ",") for c in r])
        for col in ws.columns:
            max_len = max(len(str(c.value)) for c in col)
            ws.column_dimensions[
                openpyxl.utils.get_column_letter(col[0].column)
            ].width = (max_len + 2)

        wb.save(xlsx_file)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("XML Report")
        self.geometry("600x380")
        self.report_generator = ReportGenerator()
        self.entrada_path = ctk.StringVar()
        self.saida_path = ctk.StringVar()
        self.progress_var = ctk.DoubleVar(value=0)
        self.create_widgets()

    def create_widgets(self):
        self.selecao_opcao = ctk.StringVar(value="arquivo")
        frame = ctk.CTkFrame(self)
        frame.pack(pady=10)
        ctk.CTkLabel(frame, text="Local do(s) XML(s):").pack()
        f1 = ctk.CTkFrame(self)
        f1.pack(fill="x", padx=20)
        ctk.CTkEntry(f1, textvariable=self.entrada_path).pack(
            side="left", expand=True, fill="x"
        )
        ctk.CTkButton(f1, text="Selecionar", command=self.selecionar_entrada).pack(
            side="right"
        )
        f2 = ctk.CTkFrame(self)
        f2.pack(pady=5)
        ctk.CTkRadioButton(
            f2, text="Arquivo", variable=self.selecao_opcao, value="arquivo"
        ).pack(side="left")
        ctk.CTkRadioButton(
            f2, text="Pasta", variable=self.selecao_opcao, value="pasta"
        ).pack(side="left")
        self.info_label = ctk.CTkLabel(self, text="")
        self.info_label.pack(pady=5)
        ctk.CTkLabel(self, text="Salvar relatório: ").pack()
        f3 = ctk.CTkFrame(self)
        f3.pack(fill="x", padx=20)
        ctk.CTkEntry(f3, textvariable=self.saida_path).pack(
            side="left", expand=True, fill="x"
        )
        ctk.CTkButton(f3, text="Selecionar", command=self.selecionar_saida).pack(
            side="right"
        )
        ctk.CTkButton(self, text="Gerar Relatório", command=self.gerar_relatorio).pack(
            pady=10
        )
        self.progress = ctk.CTkProgressBar(self, variable=self.progress_var)
        self.progress.pack(fill="x", padx=20, pady=10)

    def selecionar_entrada(self):
        if self.selecao_opcao.get() == "arquivo":
            path = filedialog.askopenfilename(filetypes=[("XML Files", "*.xml")])
        else:
            path = filedialog.askdirectory()
        if path:
            self.entrada_path.set(path)
            self.atualizar_info_arquivos()

    def selecionar_saida(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")]
        )
        if path:
            self.saida_path.set(path)

    def atualizar_info_arquivos(self):
        p = self.entrada_path.get()
        if os.path.isdir(p):
            files = [f for f in os.listdir(p) if f.lower().endswith(".xml")]
            self.info_label.configure(text=f"{len(files)} arquivos XML encontrados")
        elif os.path.isfile(p) and p.lower().endswith(".xml"):
            self.info_label.configure(text=f"Arquivo: {os.path.basename(p)}")
        else:
            self.info_label.configure(text="Seleção inválida")

    def gerar_relatorio(self):
        in_path = self.entrada_path.get()
        out_file = self.saida_path.get()
        if not in_path or not out_file:
            messagebox.showerror("Erro", "Selecione entrada e saída")
            return
        if os.path.isdir(in_path):
            xmls = [
                os.path.join(in_path, f)
                for f in os.listdir(in_path)
                if f.lower().endswith(".xml")
            ]
        else:
            xmls = [in_path]
        self.progress_var.set(0)

        def callback(p):
            self.after(0, lambda: self.progress_var.set(p / 100))

        def run():
            try:
                self.report_generator.gerar_relatorio_com_xpaths(
                    xmls, out_file, callback
                )
                self.after(
                    0, lambda: messagebox.showinfo("Sucesso", "Relatório gerado!")
                )
                self.after(0, lambda: self.progress_var.set(1.0))
            except Exception as e:
                logging.error(f"Erro: {e}")
                self.after(
                    0, lambda err=e: messagebox.showerror("Erro ao gerar", str(err))
                )

        threading.Thread(target=run, daemon=True).start()


if __name__ == "__main__":
    app = App()
    app.mainloop()
