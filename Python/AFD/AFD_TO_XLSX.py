import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
from datetime import datetime, date
import ttkbootstrap as tb
from ttkbootstrap.scrolled import ScrolledText

# ------------------------------------------------------------
# Definição dos campos por tipo de registro
# (mesmo código original, apenas copiado)
# ------------------------------------------------------------
CAMPOS_TIPO1 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("tipo_ident_empregador", 11, 1, "int"),
    ("cnpj_cpf_empregador", 12, 14, "str"),
    ("cno_caepf", 26, 14, "str"),
    ("razao_social", 40, 150, "str"),
    ("num_fabricacao_processo_registro", 190, 17, "str"),
    ("data_inicial", 207, 10, "date"),
    ("data_final", 217, 10, "date"),
    ("data_hora_geracao", 227, 24, "datetime"),
    ("versao_leiaute", 251, 3, "int"),
    ("tipo_ident_fabricante", 254, 1, "int"),
    ("cnpj_cpf_fabricante", 255, 14, "str"),
    ("modelo", 269, 30, "str"),
    ("crc16", 299, 4, "str"),
]

CAMPOS_TIPO2 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("data_hora_gravacao", 11, 24, "datetime"),
    ("cpf_responsavel", 35, 14, "str"),
    ("tipo_ident_empregador", 49, 1, "int"),
    ("cnpj_cpf_empregador", 50, 14, "str"),
    ("cno_caepf", 64, 14, "str"),
    ("razao_social", 78, 150, "str"),
    ("local_prestacao_servicos", 228, 100, "str"),
    ("crc16", 328, 4, "str"),
]

CAMPOS_TIPO3 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("data_hora_marcacao", 11, 24, "datetime"),
    ("cpf_empregado", 35, 12, "str"),
    ("crc16", 47, 4, "str"),
]

CAMPOS_TIPO4 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("data_hora_antes", 11, 24, "datetime"),
    ("data_hora_ajustada", 35, 24, "datetime"),
    ("cpf_responsavel", 59, 11, "str"),
    ("crc16", 70, 4, "str"),
]

CAMPOS_TIPO5 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("data_hora_gravacao", 11, 24, "datetime"),
    ("operacao", 35, 1, "str"),
    ("cpf_empregado", 36, 12, "str"),
    ("nome_empregado", 48, 52, "str"),
    ("demais_dados", 100, 4, "str"),
    ("cpf_responsavel", 104, 11, "str"),
    ("crc16", 115, 4, "str"),
]

CAMPOS_TIPO6 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("data_hora_gravacao", 11, 24, "datetime"),
    ("tipo_evento", 35, 2, "int"),
]

CAMPOS_TIPO7 = [
    ("NSR", 1, 9, "int"),
    ("tipo_registro", 10, 1, "int"),
    ("data_hora_marcacao", 11, 24, "datetime"),
    ("cpf_empregado", 35, 12, "str"),
    ("data_hora_gravacao", 47, 24, "datetime"),
    ("id_coletor", 71, 2, "int"),
    ("offline", 73, 1, "int"),
    ("codigo_hash", 74, 64, "str"),
]

CAMPOS_TIPO9 = [
    ("NSR", 1, 9, "int"),
    ("qtd_tipo2", 10, 9, "int"),
    ("qtd_tipo3", 19, 9, "int"),
    ("qtd_tipo4", 28, 9, "int"),
    ("qtd_tipo5", 37, 9, "int"),
    ("qtd_tipo6", 46, 9, "int"),
    ("qtd_tipo7", 55, 9, "int"),
    ("tipo_registro", 64, 1, "int"),
    ("assinatura_digital", 65, 100, "str"),
]

CAMPOS_POR_TIPO = {
    1: CAMPOS_TIPO1,
    2: CAMPOS_TIPO2,
    3: CAMPOS_TIPO3,
    4: CAMPOS_TIPO4,
    5: CAMPOS_TIPO5,
    6: CAMPOS_TIPO6,
    7: CAMPOS_TIPO7,
    9: CAMPOS_TIPO9,
}


def converter_valor(valor, tipo):
    if not valor.strip():
        return None
    if tipo == "int":
        try:
            return int(valor.strip())
        except:
            return None
    elif tipo == "date":
        try:
            return datetime.strptime(valor.strip(), "%Y-%m-%d").date()
        except:
            return None
    elif tipo == "datetime":
        return valor.strip()
    else:
        return valor.strip() if valor.strip() else None


def extrair_registro(linha, tipo):
    campos_def = CAMPOS_POR_TIPO.get(tipo)
    if not campos_def:
        return None
    registro = {}
    for nome, inicio, tamanho, tipo_conv in campos_def:
        inicio_idx = inicio - 1
        fim_idx = inicio_idx + tamanho
        valor_raw = linha[inicio_idx:fim_idx] if len(linha) >= fim_idx else ""
        valor_conv = converter_valor(valor_raw, tipo_conv)
        registro[nome] = valor_conv
    return registro


def ler_afd(arquivo_txt, callback_log):
    dados = {tipo: [] for tipo in CAMPOS_POR_TIPO.keys()}
    try:
        with open(arquivo_txt, "r", encoding="iso-8859-1") as f:
            for linha_num, linha in enumerate(f, start=1):
                linha = linha.rstrip("\r\n")
                if not linha or len(linha) < 10:
                    continue
                try:
                    tipo_str = linha[9]
                    tipo = int(tipo_str)
                except:
                    continue
                if tipo not in dados:
                    continue
                registro = extrair_registro(linha, tipo)
                if registro:
                    dados[tipo].append(registro)
                # Log a cada 10k linhas para não sobrecarregar
                if linha_num % 10000 == 0:
                    callback_log(f"Processadas {linha_num} linhas...")
    except Exception as e:
        callback_log(f"ERRO na leitura: {e}")
        return None
    return dados


def salvar_em_excel(dados, arquivo_saida, callback_log):
    try:
        with pd.ExcelWriter(arquivo_saida, engine="openpyxl") as writer:
            for tipo, registros in dados.items():
                if not registros:
                    callback_log(
                        f"Tipo {tipo}: nenhum registro encontrado. Aba não criada."
                    )
                    continue
                try:
                    df = pd.DataFrame(registros)
                    # Converte colunas date para string (opcional)
                    for col in df.columns:
                        if (
                            df[col].dtype == "object"
                            and df[col].apply(lambda x: isinstance(x, date)).any()
                        ):
                            df[col] = df[col].astype(str)
                    df = df[sorted(df.columns)]
                    sheet_name = f"Tipo_{tipo}"
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
                    callback_log(
                        f"Tipo {tipo}: {len(registros)} registros escritos na aba '{sheet_name}'."
                    )
                except Exception as e:
                    callback_log(f"ERRO ao escrever aba Tipo_{tipo}: {e}")
        callback_log(f"Arquivo Excel salvo em: {arquivo_saida}")
        return True
    except Exception as e:
        callback_log(f"ERRO ao criar arquivo Excel: {e}")
        return False


# ------------------------------------------------------------
# Interface gráfica com ttkbootstrap
# ------------------------------------------------------------
class AfdConverterApp:
    def __init__(self):
        self.root = tb.Window(
            themename="darkly"
        )  # Escolha um tema: "darkly", "superhero", "flatly", etc.
        self.root.title("Conversor AFD para Excel")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Variáveis
        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()

        # Widgets
        self.create_widgets()

    def create_widgets(self):
        # Frame principal
        main_frame = tb.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        tb.Label(
            main_frame,
            text="Conversor de Arquivo AFD (.txt) para Excel (.xlsx)",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=(0, 20))

        # Seleção do arquivo de entrada
        input_frame = tb.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=5)
        tb.Label(input_frame, text="Arquivo AFD (entrada):").pack(side=tk.LEFT)
        tb.Entry(input_frame, textvariable=self.input_file, width=60).pack(
            side=tk.LEFT, padx=5, fill=tk.X, expand=True
        )
        tb.Button(input_frame, text="Selecionar", command=self.select_input).pack(
            side=tk.RIGHT
        )

        # Seleção do arquivo de saída
        output_frame = tb.Frame(main_frame)
        output_frame.pack(fill=tk.X, pady=5)
        tb.Label(output_frame, text="Arquivo Excel (saída):").pack(side=tk.LEFT)
        tb.Entry(output_frame, textvariable=self.output_file, width=60).pack(
            side=tk.LEFT, padx=5, fill=tk.X, expand=True
        )
        tb.Button(output_frame, text="Selecionar", command=self.select_output).pack(
            side=tk.RIGHT
        )

        # Botão converter
        self.btn_convert = tb.Button(
            main_frame,
            text="Converter",
            command=self.start_conversion,
            bootstyle="success",
        )
        self.btn_convert.pack(pady=20)

        # Barra de progresso
        self.progress = tb.Progressbar(main_frame, mode="indeterminate")
        self.progress.pack(fill=tk.X, pady=5)

        # Área de log (ScrolledText)
        log_frame = tb.LabelFrame(main_frame, text="Log de execução", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.log_text = ScrolledText(
            log_frame, height=15, wrap=tk.WORD, font=("Consolas", 9)
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Inicializa com mensagem
        self.log("Aguardando seleção de arquivos...")

    def select_input(self):
        filename = filedialog.askopenfilename(
            title="Selecione o arquivo AFD",
            filetypes=[
                ("Arquivos texto", "*.txt"),
                ("Arquivos AFD", "*.AFD"),
                ("Todos os arquivos", "*.*"),
            ],
        )
        if filename:
            self.input_file.set(filename)
            self.log(f"Arquivo de entrada: {filename}")
            # Se o arquivo de saída não foi definido, sugerir um nome baseado no entrada
            if not self.output_file.get():
                base = filename.rsplit(".", 1)[0]
                self.output_file.set(base + ".xlsx")

    def select_output(self):
        filename = filedialog.asksaveasfilename(
            title="Salvar arquivo Excel como",
            defaultextension=".xlsx",
            filetypes=[("Arquivos Excel", "*.xlsx")],
        )
        if filename:
            self.output_file.set(filename)
            self.log(f"Arquivo de saída: {filename}")

    def log(self, message):
        """Adiciona mensagem ao log com timestamp."""
        from datetime import datetime

        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def start_conversion(self):
        # Validação
        if not self.input_file.get():
            messagebox.showerror("Erro", "Selecione um arquivo de entrada.")
            return
        if not self.output_file.get():
            messagebox.showerror("Erro", "Defina o arquivo de saída.")
            return

        # Desabilita botão durante a conversão
        self.btn_convert.config(state=tk.DISABLED)
        self.progress.start(10)  # animação

        # Limpa log
        self.log_text.delete(1.0, tk.END)
        self.log("Iniciando conversão...")

        # Executa em thread separada para não travar a interface
        thread = threading.Thread(target=self.run_conversion, daemon=True)
        thread.start()

    def run_conversion(self):
        """Função que roda a conversão (em thread)."""
        try:
            # Ler AFD
            self.log("Lendo arquivo AFD...")
            dados = ler_afd(self.input_file.get(), self.log)
            if dados is None:
                self.log("Falha na leitura do arquivo.")
                return

            # Exibir contagens
            for tipo, regs in dados.items():
                self.log(f"Tipo {tipo}: {len(regs)} registros lidos")
            total = sum(len(r) for r in dados.values())
            self.log(f"Total de registros: {total}")

            # Salvar em Excel
            self.log("Salvando em Excel...")
            sucesso = salvar_em_excel(dados, self.output_file.get(), self.log)
            if sucesso:
                self.log("Conversão concluída com sucesso!")
                # Opcional: abrir pasta?
                # messagebox.showinfo("Concluído", f"Arquivo salvo em:\n{self.output_file.get()}")
            else:
                self.log("Ocorreram erros durante a conversão.")

        except Exception as e:
            self.log(f"Erro inesperado: {e}")
        finally:
            # Reativa botão e para barra de progresso
            self.root.after(0, self.conversion_finished)

    def conversion_finished(self):
        self.progress.stop()
        self.btn_convert.config(state=tk.NORMAL)
        self.log("Pronto.")


if __name__ == "__main__":
    app = AfdConverterApp()
    app.root.mainloop()
