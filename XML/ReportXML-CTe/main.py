import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from lxml import etree
import openpyxl
import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as tb

# 1) CONFIGURAÇÃO DE CAMPOS a extrair: HEADER → XPath
FIELD_MAP = {
    "Número": "//ns:ide/ns:nCT/text()",
    "Data Emissão": "//ns:ide/ns:dhEmi/text()",
    "Valor Total": "//ns:vTPrest/text()",
    "Valor Recebido": "//ns:vPrest/ns:vRec/text()",
    "CST ICMS": "//ns:ICMS/*/ns:CST/text()",
    "Simples Nacional": "//ns:ICMS/*/ns:indSN/text()",
    "Emitente": "//ns:emit/ns:xNome/text()",
    "Remetente": "//ns:rem/ns:xNome/text()",
    "Expedidor": "//ns:exped/ns:xNome/text()",
    "Recebedor": "//ns:receb/ns:xNome/text()",
    "Destinatário": "//ns:dest/ns:xNome/text()",
    "Natureza Op": "//ns:ide/ns:natOp/text()",
    "Municipio Inicio": "//ns:ide/ns:xMunIni/text()",
    "Municipio Destino": "//ns:ide/ns:xMunFim/text()",
    "RNTRC": "//ns:InfCTeNorm/ns:infModal/ns:rodo/ns:RNTRC/text()",
    "Valor da Carga": "//ns:InfCTeNorm/ns:infCarga/ns:vCarga/text()",
    "Produto Predominante": "//ns:InfCTeNorm/ns:infCarga/proPred/text()",
    "Tipo de Medida": "//ns:InfCTeNorm/ns:infCarga/ns:infQ/tpMed/text()",
    "Quantidade Carga": "//ns:InfCTeNorm/ns:infCarga/ns:infQ/ns:qCarga/text()",
    "Chave CTe": "//ns:infProt/ns:chCTe/text()"
}

NUMERIC_FIELDS = [
    "Valor Total",
    "Valor Recebido"
]

def is_cte_model_57(xml_path):
    """Retorna True se <mod> for '57'."""
    try:
        tree = etree.parse(xml_path)
        root = tree.getroot()
        ns = {"ns": root.nsmap.get(None)} if root.nsmap.get(None) else {}
        mod = root.xpath("//ns:ide/ns:mod/text()", namespaces=ns)
        return bool(mod and mod[0] == "57")
    except:
        return False


def extract_cte_fields(xml_path, field_map):
    """Extrai os campos configurados em FIELD_MAP."""
    tree = etree.parse(xml_path)
    root = tree.getroot()
    ns = {"ns": root.nsmap.get(None)} if root.nsmap.get(None) else {}
    data = {}
    for header, xp in field_map.items():
        res = root.xpath(xp, namespaces=ns)
        data[header] = res[0] if res else ""
    return data


def gerar_relatorio(xml_files, output_xlsx, progress_callback=None):
    # Workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Relatório CTe"
    headers = list(FIELD_MAP.keys())
    ws.append(headers)

    total = len(xml_files)
    processed = 0
    lock = threading.Lock()

    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as exec:
        futures = {exec.submit(extract_cte_fields, f, FIELD_MAP): f for f in xml_files}
        for future in as_completed(futures):
            data = future.result()
            row = []
            for h in headers:
                raw = str(data.get(h, "")).strip()
                if h in NUMERIC_FIELDS and raw:
                    # 1) padroniza para 1234.56
                    num = float(raw.replace(',', '.').replace('.', '', raw.count('.')-1))
                    # 2) anexa como número
                    row.append(num)
                else:
                    row.append(raw)
            ws.append(row)
            for idx, h in enumerate(headers, 1):
                if h in NUMERIC_FIELDS:
                    for r in range(2, ws.max_row+1):
                        cell = ws.cell(row=r, column=idx)
                        cell.number_format = '#,##0.00'
            with lock:
                processed += 1
                if progress_callback:
                    progress_callback(processed / total * 100)

    # Ajusta largura de colunas
    for col in ws.columns:
        max_len = max(len(str(cell.value)) for cell in col)
        ws.column_dimensions[openpyxl.utils.get_column_letter(col[0].column)].width = (
            max_len + 2
        )

    wb.save(output_xlsx)


class App(tb.Window):
    def __init__(self):
        super().__init__(themename="darkly")
        self.title("Gerador de Relatório CTe")
        self.geometry("400x250")

        # Variables
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.progress = tk.DoubleVar(value=0.0)

        # Layout
        tb.Label(self, text="Pasta de XMLs de CTe:").pack(pady=(20, 5))
        inp_frame = tb.Frame(self)
        inp_frame.pack(fill="x", padx=20)
        tb.Entry(inp_frame, textvariable=self.input_path).pack(
            side="left", fill="x", expand=True
        )
        tb.Button(inp_frame, text="Selecionar...", command=self.select_input).pack(
            side="right", padx=5
        )

        tb.Label(self, text="Arquivo de saída (.xlsx):").pack(pady=(15, 5))
        out_frame = tb.Frame(self)
        out_frame.pack(fill="x", padx=20)
        tb.Entry(out_frame, textvariable=self.output_path).pack(
            side="left", fill="x", expand=True
        )
        tb.Button(out_frame, text="Selecionar...", command=self.select_output).pack(
            side="right", padx=5
        )

        tb.Button(self, text="Gerar Relatório", command=self.on_generate).pack(pady=20)
        self.pb = tb.Progressbar(self, variable=self.progress, length=300)
        self.pb.pack()

    def select_input(self):
        path = filedialog.askdirectory(title="Selecione a pasta de XMLs")
        if path:
            self.input_path.set(path)

    def select_output(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Salvar relatório como",
        )
        if path:
            self.output_path.set(path)

    def on_generate(self):
        inp = self.input_path.get()
        out = self.output_path.get()
        if not os.path.isdir(inp):
            messagebox.showerror("Erro", "Selecione uma pasta válida de XMLs")
            return
        if not out.lower().endswith(".xlsx"):
            messagebox.showerror("Erro", "Informe um arquivo .xlsx de saída")
            return

        # Lista todos os XMLs e filtra só modelo 57
        all_xmls = [
            os.path.join(inp, f) for f in os.listdir(inp) if f.lower().endswith(".xml")
        ]
        xmls = [f for f in all_xmls if is_cte_model_57(f)]

        if not xmls:
            messagebox.showwarning(
                "Aviso", "Não há CT-e modelo 57 na pasta selecionada"
            )
            return

        self.progress.set(0.0)
        threading.Thread(target=self.run_report, args=(xmls, out), daemon=True).start()

    def run_report(self, xmls, out):
        try:
            gerar_relatorio(xmls, out, progress_callback=lambda p: self.set_progress(p))
            self.after(
                0,
                lambda: messagebox.showinfo("Sucesso", f"Relatório gerado em:\n{out}"),
            )
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Erro", str(e)))

    def set_progress(self, percent):
        # chamada a partir da thread de trabalho
        self.after(0, lambda: self.progress.set(percent / 100))


if __name__ == "__main__":
    app = App()
    app.mainloop()
