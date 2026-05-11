import os
import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox

# Mapeamentos CST de PIS/COFINS
CST_MAP_PRESUMIDO = {
    "01": "70",
    "02": "70",
    "03": "70",
    "04": "73",
    "05": "75",
    "06": "73",
    "07": "71",
    "08": "74",
    "09": "72",
    "49": "98",
}

CST_MAP_REAL = {
    "01": "50",
    "02": "50",
    "03": "50",
    "04": "73",
    "05": "75",
    "06": "73",
    "07": "71",
    "08": "74",
    "09": "72",
    "49": "98",
}


def transformar_csts(entrada, saida, cst_map, status_callback=None):
    """
    Processa o arquivo SPED Contribuições (pipe-delimited).
    Para cada registro C100 com IND_OPER == "0" (entrada),
    altera os CSTs dos registros C170 filhos conforme o mapa fornecido.
    """
    dentro_c100_entrada = False
    total_linhas = 0
    alteracoes = 0

    try:
        with open(entrada, "r", encoding="latin-1") as fin:
            linhas = fin.readlines()
    except Exception as e:
        raise IOError(f"Erro ao ler arquivo de entrada: {e}")

    total_linhas = len(linhas)

    try:
        with open(saida, "w", encoding="latin-1") as fout:
            for idx, linha_original in enumerate(linhas, start=1):
                linha = linha_original.rstrip("\n").rstrip("\r")

                if linha.startswith("|C100|"):
                    campos = linha.split("|")
                    if len(campos) > 2 and campos[2] == "0":
                        dentro_c100_entrada = True
                    else:
                        dentro_c100_entrada = False
                    fout.write(linha_original)
                    continue

                if dentro_c100_entrada and linha.startswith("|C170|"):
                    campos = linha.split("|")
                    modificado = False

                    # CST PIS – campo 25 (índice 25)
                    if len(campos) > 25 and campos[25] in cst_map:
                        campos[25] = cst_map[campos[25]]
                        modificado = True

                    # CST COFINS – campo 31 (índice 31)
                    if len(campos) > 31 and campos[31] in cst_map:
                        campos[31] = cst_map[campos[31]]
                        modificado = True

                    if modificado:
                        alteracoes += 1
                        linha = "|".join(campos)
                        # preserva a quebra de linha original
                        if linha_original.endswith("\n"):
                            linha += "\n"
                        elif linha_original.endswith("\r"):
                            linha += "\r"
                        elif linha_original.endswith("\r\n"):
                            linha += "\r\n"
                        fout.write(linha)
                    else:
                        fout.write(linha_original)
                else:
                    fout.write(linha_original)

                if status_callback and idx % 1000 == 0:
                    status_callback(f"Processando linha {idx}/{total_linhas}...")

    except Exception as e:
        raise IOError(f"Erro ao escrever arquivo de saída: {e}")

    return total_linhas, alteracoes


class App:
    def __init__(self, root):
        self.root = root
        root.title("Conversor CST SPED Contribuições")
        root.geometry("650x300")
        root.resizable(False, False)

        # Variáveis de interface
        self.regime = tk.StringVar(value="presumido")
        self.entrada_path = tk.StringVar()
        self.saida_path = tk.StringVar()
        self.status_text = tk.StringVar(value="Pronto")

        # Layout
        self._criar_widgets()

    def _criar_widgets(self):
        # Frame do regime
        regime_frame = ttk.Labelframe(self.root, text="Regime da empresa", padding=10)
        regime_frame.pack(fill=X, padx=10, pady=5)

        ttk.Radiobutton(
            regime_frame,
            text="Lucro Presumido",
            variable=self.regime,
            value="presumido",
            bootstyle="info",
        ).pack(side=LEFT, padx=(0, 20))

        ttk.Radiobutton(
            regime_frame,
            text="Lucro Real",
            variable=self.regime,
            value="real",
            bootstyle="info",
        ).pack(side=LEFT)

        # Frame arquivo entrada
        entrada_frame = ttk.Labelframe(
            self.root, text="Arquivo SPED original", padding=10
        )
        entrada_frame.pack(fill=X, padx=10, pady=5)

        self.entrada_entry = ttk.Entry(
            entrada_frame, textvariable=self.entrada_path, state="readonly"
        )
        self.entrada_entry.pack(side=LEFT, fill=X, expand=YES, padx=(0, 5))

        ttk.Button(
            entrada_frame,
            text="Procurar...",
            command=self._selecionar_entrada,
            bootstyle="secondary",
        ).pack(side=RIGHT)

        # Frame arquivo saída
        saida_frame = ttk.Labelframe(
            self.root, text="Salvar resultado como", padding=10
        )
        saida_frame.pack(fill=X, padx=10, pady=5)

        self.saida_entry = ttk.Entry(
            saida_frame, textvariable=self.saida_path, state="readonly"
        )
        self.saida_entry.pack(side=LEFT, fill=X, expand=YES, padx=(0, 5))

        ttk.Button(
            saida_frame,
            text="Salvar em...",
            command=self._selecionar_saida,
            bootstyle="secondary",
        ).pack(side=RIGHT)

        # Botão de conversão
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill=X, padx=10, pady=10)

        self.btn_converter = ttk.Button(
            btn_frame,
            text="Converter CSTs",
            command=self._executar_conversao,
            bootstyle="success",
            width=20,
        )
        self.btn_converter.pack(side=LEFT)

        # Barra de status
        status_bar = ttk.Label(
            self.root, textvariable=self.status_text, relief=SUNKEN, anchor=W, padding=5
        )
        status_bar.pack(fill=X, side=BOTTOM, padx=10, pady=5)

    def _selecionar_entrada(self):
        filename = filedialog.askopenfilename(
            title="Selecione o arquivo SPED",
            filetypes=[("Arquivos texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if filename:
            self.entrada_path.set(filename)
            # Sugere nome de saída automaticamente
            base, ext = os.path.splitext(filename)
            self.saida_path.set(f"{base}_csts_corrigido{ext}")

    def _selecionar_saida(self):
        filename = filedialog.asksaveasfilename(
            title="Salvar arquivo corrigido como",
            defaultextension=".txt",
            filetypes=[("Arquivos texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if filename:
            self.saida_path.set(filename)

    def _atualizar_status(self, msg):
        self.status_text.set(msg)
        self.root.update_idletasks()

    def _executar_conversao(self):
        entrada = self.entrada_path.get()
        saida = self.saida_path.get()

        if not entrada:
            messagebox.showerror("Erro", "Selecione o arquivo de entrada.")
            return
        if not saida:
            messagebox.showerror("Erro", "Defina o local para salvar o resultado.")
            return
        if not os.path.isfile(entrada):
            messagebox.showerror("Erro", "Arquivo de entrada não encontrado.")
            return

        # Define o mapa a ser usado
        if self.regime.get() == "presumido":
            cst_map = CST_MAP_PRESUMIDO
            regime_nome = "Lucro Presumido"
        else:
            cst_map = CST_MAP_REAL
            regime_nome = "Lucro Real"

        self.btn_converter.configure(state="disabled")
        self._atualizar_status("Iniciando conversão...")

        try:
            total, alteracoes = transformar_csts(
                entrada,
                saida,
                cst_map,
                status_callback=lambda msg: self._atualizar_status(msg),
            )
            messagebox.showinfo(
                "Concluído",
                f"Conversão finalizada com sucesso!\n\n"
                f"Regime: {regime_nome}\n"
                f"Linhas processadas: {total}\n"
                f"Registros C170 alterados: {alteracoes}\n"
                f"Arquivo salvo em:\n{saida}",
            )
            self._atualizar_status("Pronto")

        except Exception as e:
            messagebox.showerror("Erro", f"Falha na conversão:\n{e}")
            self._atualizar_status("Erro na conversão")

        finally:
            self.btn_converter.configure(state="normal")


if __name__ == "__main__":
    # Cria a janela principal com o tema darkly
    root = ttk.Window(themename="darkly")
    app = App(root)
    root.mainloop()
