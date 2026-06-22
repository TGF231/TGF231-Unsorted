import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import pandas as pd
import threading


class SpedApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analisador SPED Fiscal/Contribuições - C100/C170/C190")
        self.root.geometry("620x520")
        self.root.resizable(True, True)

        # Variáveis
        self.arquivo_sped = tk.StringVar()
        self.filtro = tk.StringVar(value="todas")  # entrada, saida, todas
        self.tipo_sped = tk.StringVar(value="Fiscal")  # Fiscal ou Contribuições

        # Interface
        self.criar_widgets()

    def criar_widgets(self):
        # Frame de seleção de arquivo
        frame_arquivo = ttk.LabelFrame(self.root, text="Arquivo SPED", padding=10)
        frame_arquivo.pack(fill="x", padx=10, pady=5)

        ttk.Entry(frame_arquivo, textvariable=self.arquivo_sped, width=60).pack(
            side="left", padx=5
        )
        ttk.Button(
            frame_arquivo, text="Procurar...", command=self.selecionar_arquivo
        ).pack(side="left", padx=5)

        # Frame de tipo de SPED
        frame_tipo = ttk.LabelFrame(self.root, text="Tipo de SPED", padding=10)
        frame_tipo.pack(fill="x", padx=10, pady=5)

        ttk.Radiobutton(
            frame_tipo, text="Fiscal", variable=self.tipo_sped, value="Fiscal"
        ).pack(side="left", padx=10)
        ttk.Radiobutton(
            frame_tipo, text="Contribuições", variable=self.tipo_sped, value="Contribuições"
        ).pack(side="left", padx=10)

        # Frame de filtro
        frame_filtro = ttk.LabelFrame(
            self.root, text="Filtro para Exportação", padding=10
        )
        frame_filtro.pack(fill="x", padx=10, pady=5)

        ttk.Radiobutton(
            frame_filtro, text="Todas as operações", variable=self.filtro, value="todas"
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame_filtro,
            text="Apenas Entradas (IND_OPER=0)",
            variable=self.filtro,
            value="entrada",
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame_filtro,
            text="Apenas Saídas (IND_OPER=1)",
            variable=self.filtro,
            value="saida",
        ).pack(anchor="w")

        # Frame de ações
        frame_acoes = ttk.Frame(self.root, padding=10)
        frame_acoes.pack(fill="x", padx=10, pady=5)

        self.btn_contar = ttk.Button(
            frame_acoes, text="Contar Documentos (C100)", command=self.contar_c100
        )
        self.btn_contar.pack(side="left", padx=5)

        self.btn_exportar_c170 = ttk.Button(
            frame_acoes, text="Exportar Itens (C170) Excel", command=self.exportar_c170
        )
        self.btn_exportar_c170.pack(side="left", padx=5)

        self.btn_exportar_c190 = ttk.Button(
            frame_acoes, text="Exportar Totais (C190) Excel", command=self.exportar_c190
        )
        self.btn_exportar_c190.pack(side="left", padx=5)

        # Área de resultado (contagem)
        frame_resultado = ttk.LabelFrame(
            self.root, text="Resultado da Contagem", padding=10
        )
        frame_resultado.pack(fill="both", expand=True, padx=10, pady=5)

        self.text_resultado = tk.Text(
            frame_resultado, height=8, wrap="word", state="disabled"
        )
        self.text_resultado.pack(fill="both", expand=True)

        # Barra de status
        self.status = ttk.Label(self.root, text="Pronto.", relief="sunken", anchor="w")
        self.status.pack(fill="x", padx=10, pady=2)

    def selecionar_arquivo(self):
        filename = filedialog.askopenfilename(
            title="Selecione o arquivo SPED Fiscal",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if filename:
            self.arquivo_sped.set(filename)
            self.status.config(text=f"Arquivo selecionado: {filename}")

    def log(self, mensagem):
        self.text_resultado.config(state="normal")
        self.text_resultado.insert("end", mensagem + "\n")
        self.text_resultado.see("end")
        self.text_resultado.config(state="disabled")

    def _validar_arquivo(self):
        arquivo = self.arquivo_sped.get()
        if not arquivo:
            messagebox.showwarning("Aviso", "Selecione um arquivo SPED primeiro.")
            return None
        if not os.path.exists(arquivo):
            messagebox.showerror("Erro", "Arquivo não encontrado.")
            return None
        return arquivo

    def _mapear_filtro(self):
        """Converte o filtro da interface para código SPED (0, 1 ou None)."""
        f = self.filtro.get()
        if f == "entrada":
            return "0"
        elif f == "saida":
            return "1"
        else:
            return None

    # ---------- CONTAGEM C100 ----------
    def contar_c100(self):
        arquivo = self._validar_arquivo()
        if not arquivo:
            return

        self.btn_contar.config(state="disabled")
        self.status.config(text="Contando registros C100...")
        self.text_resultado.config(state="normal")
        self.text_resultado.delete("1.0", "end")
        self.text_resultado.config(state="disabled")

        threading.Thread(
            target=self._processar_contagem, args=(arquivo,), daemon=True
        ).start()

    def _processar_contagem(self, caminho):
        try:
            entradas = 0
            saidas = 0
            with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                for linha in f:
                    if linha.startswith("|C100|"):
                        campos = linha.strip().split("|")
                        if len(campos) > 2:
                            ind_oper = campos[2]  # IND_OPER na posição 2 (após REG)
                            if ind_oper == "0":
                                entradas += 1
                            elif ind_oper == "1":
                                saidas += 1
            total = entradas + saidas
            self.root.after(0, self._exibir_contagem, total, entradas, saidas)
        except Exception as e:
            self.root.after(0, self._erro_contagem, str(e))

    def _exibir_contagem(self, total, entradas, saidas):
        self.log("--- Contagem de Documentos Fiscais (C100) ---")
        self.log(f"Total de documentos: {total}")
        self.log(f"Entradas (IND_OPER=0): {entradas}")
        self.log(f"Saídas   (IND_OPER=1): {saidas}")
        self.btn_contar.config(state="normal")
        self.status.config(text="Contagem concluída.")

    def _erro_contagem(self, mensagem):
        self.log(f"Erro ao contar: {mensagem}")
        self.btn_contar.config(state="normal")
        self.status.config(text="Erro na contagem.")

    # ---------- EXPORTAÇÃO C170 ----------
    def exportar_c170(self):
        arquivo = self._validar_arquivo()
        if not arquivo:
            return

        cod_filtro = self._mapear_filtro()
        tipo = self.tipo_sped.get()

        arquivo_saida = filedialog.asksaveasfilename(
            title="Salvar C170 como",
            defaultextension=".xlsx",
            filetypes=[("Planilha Excel", "*.xlsx"), ("Todos os arquivos", "*.*")],
        )
        if not arquivo_saida:
            return

        self.btn_exportar_c170.config(state="disabled")
        self.status.config(text=f"Exportando itens C170 ({tipo})...")
        threading.Thread(
            target=self._processar_c170,
            args=(arquivo, cod_filtro, arquivo_saida, tipo),
            daemon=True,
        ).start()

    def _processar_c170(self, caminho, cod_filtro, saida, tipo):
        try:
            dados = []
            doc_atual = None
            oper_atual = None

            # Define os nomes das colunas extras conforme o tipo
            if tipo == "Contribuições":
                # Layout C170 Contribuições: campos após COD_ITEM (índice 3) até o final
                extra_cols = [
                    'DESCR_COMPL', 'QTD', 'UNID', 'VL_ITEM', 'VL_DESC',
                    'IND_MOV', 'CST_ICMS', 'CFOP', 'COD_NAT',
                    'VL_BC_ICMS', 'ALIQ_ICMS', 'VL_ICMS',
                    'VL_BC_ICMS_ST', 'ALIQ_ST', 'VL_ICMS_ST',
                    'IND_APUR', 'CST_IPI', 'COD_ENQ',
                    'VL_BC_IPI', 'ALIQ_IPI', 'VL_IPI',
                    'CST_PIS', 'VL_BC_PIS', 'ALIQ_PIS',
                    'QUANT_BC_PIS', 'ALIQ_PIS_QUANT', 'VL_PIS',
                    'CST_COFINS', 'VL_BC_COFINS', 'ALIQ_COFINS',
                    'QUANT_BC_COFINS', 'ALIQ_COFINS_QUANT', 'VL_COFINS',
                    'COD_CTA'
                ]
            else:  # Fiscal - mantém genérico
                extra_cols = None

            with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                for linha in f:
                    linha = linha.strip()
                    if not linha.startswith("|C"):
                        continue
                    campos = linha.split("|")
                    # Remove possíveis campos vazios no início/fim
                    if campos and campos[0] == "":
                        campos = campos[1:]
                    if campos and campos[-1] == "":
                        campos = campos[:-1]
                    if not campos:
                        continue

                    registro = campos[0]
                    if registro == "C100":
                        if len(campos) >= 8:
                            oper_atual = campos[1]   # IND_OPER
                            doc_atual = campos[7]    # NUM_DOC
                        else:
                            oper_atual = None
                            doc_atual = None
                    elif registro == "C170":
                        if doc_atual is None or oper_atual is None:
                            continue
                        if cod_filtro is not None and oper_atual != cod_filtro:
                            continue
                        if len(campos) >= 3:
                            num_item = campos[1]
                            cod_item = campos[2]
                            restante = campos[3:]  # todos os campos após COD_ITEM
                            linha_dados = [doc_atual, num_item, cod_item] + restante
                            dados.append(linha_dados)

            if not dados:
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "Aviso", "Nenhum C170 encontrado com o filtro."
                    ),
                )
                self.root.after(0, self._finalizar_exportacao_c170)
                return

            # Monta DataFrame com colunas adequadas
            if extra_cols is not None:
                # Para Contribuições: usamos os nomes definidos
                colunas = ['NUM_DOC', 'NUM_ITEM', 'COD_ITEM'] + extra_cols
                # Ajusta cada linha para ter o número exato de colunas
                for linha in dados:
                    while len(linha) < len(colunas):
                        linha.append("")
                df = pd.DataFrame(dados, columns=colunas)
            else:
                # Fiscal: mantém colunas genéricas
                max_rest = max(len(linha) - 3 for linha in dados)
                colunas = ["NUM_DOC", "NUM_ITEM", "COD_ITEM"] + [
                    f"CAMPO_{i+4}" for i in range(max_rest)
                ]
                for linha in dados:
                    while len(linha) < len(colunas):
                        linha.append("")
                df = pd.DataFrame(dados, columns=colunas)

            df.to_excel(saida, index=False)
            self.root.after(
                0,
                lambda: messagebox.showinfo(
                    "Sucesso", f"Arquivo salvo:\n{saida}\nItens: {len(df)}"
                ),
            )
            self.root.after(0, self.log, f"C170 exportado: {saida} ({len(df)} linhas)")
            self.root.after(0, self._finalizar_exportacao_c170)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro", str(e)))
            self.root.after(0, self._finalizar_exportacao_c170)

    def _finalizar_exportacao_c170(self):
        self.btn_exportar_c170.config(state="normal")
        self.status.config(text="Pronto.")

    # ---------- EXPORTAÇÃO C190 ----------
    def exportar_c190(self):
        arquivo = self._validar_arquivo()
        if not arquivo:
            return

        cod_filtro = self._mapear_filtro()
        tipo = self.tipo_sped.get()

        arquivo_saida = filedialog.asksaveasfilename(
            title="Salvar C190 como",
            defaultextension=".xlsx",
            filetypes=[("Planilha Excel", "*.xlsx"), ("Todos os arquivos", "*.*")],
        )
        if not arquivo_saida:
            return

        self.btn_exportar_c190.config(state="disabled")
        self.status.config(text=f"Exportando totais C190 ({tipo})...")
        threading.Thread(
            target=self._processar_c190,
            args=(arquivo, cod_filtro, arquivo_saida, tipo),
            daemon=True,
        ).start()

    def _processar_c190(self, caminho, cod_filtro, saida, tipo):
        try:
            dados = []
            doc_atual = None
            oper_atual = None

            with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                for linha in f:
                    linha = linha.strip()
                    if not linha.startswith("|C"):
                        continue
                    campos = linha.split("|")
                    if campos and campos[0] == "":
                        campos = campos[1:]
                    if campos and campos[-1] == "":
                        campos = campos[:-1]
                    if not campos:
                        continue

                    registro = campos[0]
                    if registro == "C100":
                        if len(campos) >= 8:
                            oper_atual = campos[1]
                            doc_atual = campos[7]
                        else:
                            oper_atual = None
                            doc_atual = None
                    elif registro == "C190":
                        if doc_atual is None or oper_atual is None:
                            continue
                        if cod_filtro is not None and oper_atual != cod_filtro:
                            continue

                        if tipo == "Contribuições":
                            # Layout C190 Contribuições: REG, COD_MOD, DT_REF_INI, DT_REF_FIN,
                            # COD_ITEM, COD_NCM, EX_IPI, VL_TOT_ITEM
                            if len(campos) >= 8:
                                cod_mod = campos[1]
                                dt_ini = campos[2]
                                dt_fin = campos[3]
                                cod_item = campos[4]
                                cod_ncm = campos[5]
                                ex_ipi = campos[6]
                                vl_tot = campos[7]
                                linha_dados = [
                                    doc_atual, cod_mod, dt_ini, dt_fin,
                                    cod_item, cod_ncm, ex_ipi, vl_tot
                                ]
                                dados.append(linha_dados)
                        else:
                            # Fiscal: layout original (CST_ICMS, CFOP, etc.)
                            if len(campos) >= 12:
                                cst_icms = campos[1] if len(campos) > 1 else ""
                                cfop = campos[2] if len(campos) > 2 else ""
                                aliq_icms = campos[3] if len(campos) > 3 else ""
                                vl_opr = campos[4] if len(campos) > 4 else ""
                                vl_bc_icms = campos[5] if len(campos) > 5 else ""
                                vl_icms = campos[6] if len(campos) > 6 else ""
                                vl_bc_icms_st = campos[7] if len(campos) > 7 else ""
                                vl_icms_st = campos[8] if len(campos) > 8 else ""
                                vl_red_bc = campos[9] if len(campos) > 9 else ""
                                vl_ipi = campos[10] if len(campos) > 10 else ""
                                cod_obs = campos[11] if len(campos) > 11 else ""
                                linha_dados = [
                                    doc_atual, cst_icms, cfop, aliq_icms,
                                    vl_opr, vl_bc_icms, vl_icms,
                                    vl_bc_icms_st, vl_icms_st,
                                    vl_red_bc, vl_ipi, cod_obs
                                ]
                                dados.append(linha_dados)

            if not dados:
                self.root.after(
                    0,
                    lambda: messagebox.showwarning(
                        "Aviso", "Nenhum C190 encontrado com o filtro."
                    ),
                )
                self.root.after(0, self._finalizar_exportacao_c190)
                return

            # Define colunas conforme o tipo
            if tipo == "Contribuições":
                colunas = [
                    "NUM_DOC", "COD_MOD", "DT_REF_INI", "DT_REF_FIN",
                    "COD_ITEM", "COD_NCM", "EX_IPI", "VL_TOT_ITEM"
                ]
            else:
                colunas = [
                    "NUM_DOC", "CST_ICMS", "CFOP", "ALIQ_ICMS",
                    "VL_OPR", "VL_BC_ICMS", "VL_ICMS",
                    "VL_BC_ICMS_ST", "VL_ICMS_ST",
                    "VL_RED_BC", "VL_IPI", "COD_OBS"
                ]

            df = pd.DataFrame(dados, columns=colunas)
            df.to_excel(saida, index=False)
            self.root.after(
                0,
                lambda: messagebox.showinfo(
                    "Sucesso", f"Arquivo salvo:\n{saida}\nLinhas: {len(df)}"
                ),
            )
            self.root.after(0, self.log, f"C190 exportado: {saida} ({len(df)} linhas)")
            self.root.after(0, self._finalizar_exportacao_c190)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro", str(e)))
            self.root.after(0, self._finalizar_exportacao_c190)

    def _finalizar_exportacao_c190(self):
        self.btn_exportar_c190.config(state="normal")
        self.status.config(text="Pronto.")


if __name__ == "__main__":
    root = tk.Tk()
    app = SpedApp(root)
    root.mainloop()