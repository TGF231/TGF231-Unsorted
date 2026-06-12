#!/usr/bin/env python3
"""
Modifica SPED ICMS:
- Altera CST, CFOP e natureza da operação nos C170 das notas escolhidas.
- Apaga todos os C190 originais e gera um único C190 com os totais extraídos do C100.
- Interface gráfica com seleção de encoding, múltiplas notas e parâmetros.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import os

# ------------------------------------------------------------
# Índices dos campos no leiaute pipe delimitado
# ------------------------------------------------------------
# C100
C100_VL_DOC = 12  # Valor total do documento
C100_VL_BC_ICMS = 21  # Base de cálculo total do ICMS
C100_VL_ICMS = 22  # Valor total do ICMS

# C170
C170_CST_ICMS = 10
C170_CFOP = 11
C170_COD_NAT = 12

# C190 (campos que serão usados na nova linha única)
C190_CST_ICMS = 2
C190_CFOP = 3
C190_ALIQ_ICMS = 4
C190_VL_OPR = 5
C190_VL_BC_ICMS = 6
C190_VL_ICMS = 7
C190_VL_BC_ICMS_ST = 8
C190_VL_ICMS_ST = 9
C190_VL_RED_BC = 10
C190_VL_IPI = 11
C190_COD_OBS = 12


# ------------------------------------------------------------
def modificar_c170(linha, cst_dest, cfop_dest):
    """Altera C170 com os novos valores e natureza = CFOP + '000'."""
    campos = linha.split("|")
    natureza = cfop_dest + "000"
    if len(campos) > C170_CST_ICMS:
        campos[C170_CST_ICMS] = cst_dest
    if len(campos) > C170_CFOP:
        campos[C170_CFOP] = cfop_dest
    if len(campos) > C170_COD_NAT:
        campos[C170_COD_NAT] = natureza
    return "|".join(campos)


def construir_c190(cst, cfop, vl_opr, vl_bc_icms, vl_icms):
    """
    Cria uma única linha C190 com os totais da nota.
    Demais campos (ST, redução, IPI) são zerados.
    """
    return (
        f"|C190|{cst}|{cfop}|0,00|{vl_opr}|{vl_bc_icms}|{vl_icms}"
        f"|0,00|0,00|0,00|0,00|"
    )


def processar_sped(arquivo_entrada, arquivo_saida, notas_alvo, cst, cfop, encoding):
    """
    Lê o SPED, processa as notas desejadas:
    - C170: altera CST, CFOP e natureza
    - C190: todos removidos, gera um único com totais do C100
    """
    if not os.path.isfile(arquivo_entrada):
        raise FileNotFoundError(f"Arquivo de entrada não encontrado: {arquivo_entrada}")

    notas_set = set(str(n).strip() for n in notas_alvo)
    linhas_mod = 0

    with open(arquivo_entrada, "r", encoding=encoding) as fin, open(
        arquivo_saida, "w", encoding=encoding
    ) as fout:

        buffer = []  # linhas do documento atual (quando é nota alvo)
        dentro_nota = False  # se o documento atual é um dos alvos
        cabecalho_c100 = None  # guarda a linha do C100 para extrair totais

        def processar_buffer():
            nonlocal linhas_mod
            if not buffer:
                return
            # A primeira linha do buffer é obrigatoriamente o C100
            c100 = buffer[0]
            campos_c100 = c100.split("|")
            # Extrai totais (usa string vazia se não existir)
            vl_doc = (
                campos_c100[C100_VL_DOC] if len(campos_c100) > C100_VL_DOC else "0,00"
            )
            vl_bc = (
                campos_c100[C100_VL_BC_ICMS]
                if len(campos_c100) > C100_VL_BC_ICMS
                else "0,00"
            )
            vl_icms = (
                campos_c100[C100_VL_ICMS] if len(campos_c100) > C100_VL_ICMS else "0,00"
            )

            # Escreve o C100 original
            fout.write(c100 + "\n")

            # Processa as linhas filhas, exceto C190
            for linha in buffer[1:]:
                if linha.startswith("|C170|"):
                    nova = modificar_c170(linha, cst, cfop)
                    if nova != linha:
                        linhas_mod += 1
                    fout.write(nova + "\n")
                elif linha.startswith("|C190|"):
                    # Remove todos os C190
                    linhas_mod += 1  # contamos como modificação/remoção
                else:
                    # Mantém outros registros (C105, C110, etc.)
                    fout.write(linha + "\n")

            # Gera o novo C190 único com os totais
            novo_c190 = construir_c190(cst, cfop, vl_doc, vl_bc, vl_icms)
            fout.write(novo_c190 + "\n")
            linhas_mod += 1  # conta a inserção do novo C190
            buffer.clear()

        for linha in fin:
            linha = linha.rstrip("\n\r")
            if not linha:
                fout.write("\n")
                continue

            if linha.startswith("|C100|"):
                # Fecha o documento anterior se estava aberto
                if dentro_nota:
                    processar_buffer()

                # Prepara o novo documento
                campos = linha.split("|")
                num_doc = campos[8].strip() if len(campos) > 8 else ""
                if num_doc in notas_set:
                    dentro_nota = True
                    buffer = [linha]  # começa o buffer
                    cabecalho_c100 = linha
                else:
                    dentro_nota = False
                    fout.write(linha + "\n")
            else:
                if dentro_nota:
                    buffer.append(linha)
                else:
                    fout.write(linha + "\n")

        # Último documento se for alvo
        if dentro_nota:
            processar_buffer()

    return linhas_mod


# ------------------------------------------------------------
class Aplicacao(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Modificador SPED ICMS - Consolida C190")
        self.geometry("650x540")
        self.resizable(False, False)

        # Variáveis
        self.arquivo_entrada = tk.StringVar()
        self.arquivo_saida = tk.StringVar()
        self.notas = tk.StringVar()
        self.cst_dest = tk.StringVar(value="060")
        self.cfop_dest = tk.StringVar(value="1401")
        self.natureza_auto = tk.StringVar(value="1401000")
        self.encoding = tk.StringVar(value="latin-1")

        self.cfop_dest.trace_add("write", self.atualizar_natureza)
        self.criar_widgets()

    def atualizar_natureza(self, *args):
        cfop = self.cfop_dest.get().strip()
        self.natureza_auto.set(
            cfop + "000" if cfop.isdigit() and len(cfop) == 4 else "(inválido)"
        )

    def criar_widgets(self):
        main = tk.Frame(self, padx=10, pady=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Arquivos
        tk.Label(main, text="Arquivo SPED de entrada:").grid(
            row=0, column=0, sticky="w", pady=2
        )
        tk.Entry(main, textvariable=self.arquivo_entrada, width=50).grid(
            row=0, column=1, padx=5, pady=2
        )
        tk.Button(main, text="Selecionar", command=self.selecionar_entrada).grid(
            row=0, column=2, padx=5
        )

        tk.Label(main, text="Arquivo de saída:").grid(
            row=1, column=0, sticky="w", pady=2
        )
        tk.Entry(main, textvariable=self.arquivo_saida, width=50).grid(
            row=1, column=1, padx=5, pady=2
        )
        tk.Button(main, text="Salvar como...", command=self.salvar_saida).grid(
            row=1, column=2, padx=5
        )

        # Notas
        tk.Label(main, text="Números das notas (vírgula):").grid(
            row=2, column=0, sticky="w", pady=2
        )
        tk.Entry(main, textvariable=self.notas, width=60).grid(
            row=2, column=1, padx=5, pady=2, columnspan=2, sticky="w"
        )

        # Encoding
        tk.Label(main, text="Encoding do arquivo:").grid(
            row=3, column=0, sticky="w", pady=2
        )
        enc_combo = ttk.Combobox(
            main,
            textvariable=self.encoding,
            values=["latin-1", "utf-8", "cp1252", "cp1250", "iso-8859-1"],
            width=12,
        )
        enc_combo.grid(row=3, column=1, sticky="w", padx=5, pady=2)
        enc_combo.state(["readonly"])

        # Parâmetros
        tk.Label(main, text="CST destino:", font=("Arial", 10, "bold")).grid(
            row=4, column=0, sticky="w", pady=(10, 0)
        )
        tk.Entry(main, textvariable=self.cst_dest, width=10).grid(
            row=4, column=1, sticky="w", padx=5, pady=(10, 0)
        )

        tk.Label(main, text="CFOP destino:", font=("Arial", 10, "bold")).grid(
            row=5, column=0, sticky="w", pady=2
        )
        tk.Entry(main, textvariable=self.cfop_dest, width=10).grid(
            row=5, column=1, sticky="w", padx=5, pady=2
        )

        # Natureza (automática)
        tk.Label(main, text="Natureza (automático):", font=("Arial", 10, "bold")).grid(
            row=6, column=0, sticky="w", pady=2
        )
        tk.Entry(
            main,
            textvariable=self.natureza_auto,
            width=15,
            state="readonly",
            readonlybackground="lightgray",
        ).grid(row=6, column=1, sticky="w", padx=5, pady=2)

        # Botão
        tk.Button(
            main,
            text="PROCESSAR NOTAS",
            command=self.iniciar_processamento,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
        ).grid(row=7, column=0, columnspan=3, pady=15)

        # Log
        tk.Label(main, text="Log:").grid(row=8, column=0, sticky="nw")
        self.log_area = scrolledtext.ScrolledText(main, width=75, height=10)
        self.log_area.grid(row=9, column=0, columnspan=3, padx=5, pady=5)

    def selecionar_entrada(self):
        arq = filedialog.askopenfilename(
            filetypes=[("Arquivos SPED", "*.txt"), ("Todos", "*.*")]
        )
        if arq:
            self.arquivo_entrada.set(arq)
            nome_base, ext = os.path.splitext(arq)
            self.arquivo_saida.set(f"{nome_base}_modificado{ext}")

    def salvar_saida(self):
        arq = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Arquivos SPED", "*.txt"), ("Todos", "*.*")],
        )
        if arq:
            self.arquivo_saida.set(arq)

    def log(self, msg):
        self.log_area.insert(tk.END, msg + "\n")
        self.log_area.see(tk.END)
        self.update()

    def iniciar_processamento(self):
        entrada = self.arquivo_entrada.get().strip()
        saida = self.arquivo_saida.get().strip()
        notas_str = self.notas.get().strip()
        cst = self.cst_dest.get().strip()
        cfop = self.cfop_dest.get().strip()
        enc = self.encoding.get().strip()

        if not entrada or not saida or not notas_str:
            messagebox.showerror("Erro", "Preencha arquivos e notas.")
            return
        if not cst:
            messagebox.showerror("Erro", "Informe o CST destino.")
            return
        if not cfop or not cfop.isdigit() or len(cfop) != 4:
            messagebox.showerror("Erro", "CFOP deve ter 4 dígitos numéricos.")
            return

        notas = [n.strip() for n in notas_str.split(",") if n.strip()]
        if not notas:
            messagebox.showerror("Erro", "Nenhuma nota válida.")
            return

        self.log_area.delete("1.0", tk.END)
        self.log("Processando...")
        self.log(f"Encoding: {enc}")
        self.log(f"Entrada: {entrada}")
        self.log(f"Saída: {saida}")
        self.log(f"Notas: {', '.join(notas)}")
        self.log(f"CST: {cst}, CFOP: {cfop}, Natureza: {self.natureza_auto.get()}")
        self.log("C190s serão removidos e um único será gerado com os totais do C100.")

        try:
            total_mod = processar_sped(entrada, saida, notas, cst, cfop, enc)
            self.log(
                f"Concluído! Linhas modificadas (inclui remoção de C190 e novo C190): {total_mod}"
            )
            messagebox.showinfo(
                "Sucesso",
                f"Arquivo gerado com sucesso!\n{saida}\nLinhas modificadas: {total_mod}",
            )
        except Exception as e:
            self.log(f"ERRO: {e}")
            messagebox.showerror("Erro", str(e))


if __name__ == "__main__":
    app = Aplicacao()
    app.mainloop()
