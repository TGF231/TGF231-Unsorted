import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime, timedelta
import threading
import os


class SPEDDateCorrector:
    def __init__(self, root):
        self.root = root
        self.root.title("Corretor de Data de Saída - SPED C100")
        self.root.geometry("680x560")
        self.root.resizable(False, False)

        # Variáveis de controle
        self.source_file = tk.StringVar()
        self.dest_file = tk.StringVar()
        self.input_type = tk.StringVar(value="specific")  # "specific" ou "period"
        self.dest_type = tk.StringVar(value="specific")  # "specific" ou "add_days"

        # Variáveis para modelos de documento
        self.mod_55 = tk.BooleanVar(value=False)
        self.mod_57 = tk.BooleanVar(value=False)
        self.mod_65 = tk.BooleanVar(value=False)

        self.create_widgets()

    def create_widgets(self):
        # Frame para arquivo de origem
        frame_source = ttk.LabelFrame(
            self.root, text="Arquivo de Origem (SPED)", padding=5
        )
        frame_source.pack(fill="x", padx=10, pady=5)
        ttk.Entry(frame_source, textvariable=self.source_file, width=60).pack(
            side="left", padx=5
        )
        ttk.Button(frame_source, text="Procurar...", command=self.select_source).pack(
            side="left"
        )

        # Frame para arquivo de destino
        frame_dest = ttk.LabelFrame(self.root, text="Arquivo de Destino", padding=5)
        frame_dest.pack(fill="x", padx=10, pady=5)
        ttk.Entry(frame_dest, textvariable=self.dest_file, width=60).pack(
            side="left", padx=5
        )
        ttk.Button(frame_dest, text="Procurar...", command=self.select_dest).pack(
            side="left"
        )

        # Frame para tipo de data de entrada (filtro)
        frame_input_type = ttk.LabelFrame(
            self.root,
            text="Filtro: selecionar registros com data de saída (DT_SAI)",
            padding=5,
        )
        frame_input_type.pack(fill="x", padx=10, pady=5)

        ttk.Radiobutton(
            frame_input_type,
            text="Dia específico",
            variable=self.input_type,
            value="specific",
            command=self.toggle_input_fields,
        ).grid(row=0, column=0, padx=5, pady=2, sticky="w")
        ttk.Radiobutton(
            frame_input_type,
            text="Período (início a fim)",
            variable=self.input_type,
            value="period",
            command=self.toggle_input_fields,
        ).grid(row=0, column=1, padx=5, pady=2, sticky="w")

        # Container para entrada de data (dia específico)
        self.specific_frame = ttk.Frame(frame_input_type)
        self.specific_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky="w")
        ttk.Label(self.specific_frame, text="Data (DDMMAAAA):").pack(side="left")
        self.specific_date_entry = ttk.Entry(self.specific_frame, width=15)
        self.specific_date_entry.pack(side="left", padx=5)

        # Container para período (início e fim)
        self.period_frame = ttk.Frame(frame_input_type)
        ttk.Label(self.period_frame, text="Data inicial (DDMMAAAA):").pack(side="left")
        self.start_date_entry = ttk.Entry(self.period_frame, width=15)
        self.start_date_entry.pack(side="left", padx=5)
        ttk.Label(self.period_frame, text="Data final (DDMMAAAA):").pack(side="left")
        self.end_date_entry = ttk.Entry(self.period_frame, width=15)
        self.end_date_entry.pack(side="left", padx=5)

        # Inicialmente apenas specific_frame visível
        self.period_frame.grid_forget()

        # Frame para filtro de modelo de documento (opcional)
        frame_mod_filter = ttk.LabelFrame(
            self.root,
            text="Ignorar registros por modelo de documento (opcional)",
            padding=5,
        )
        frame_mod_filter.pack(fill="x", padx=10, pady=5)

        ttk.Checkbutton(
            frame_mod_filter, text="Ignorar 55 - NF-e", variable=self.mod_55
        ).pack(side="left", padx=10)
        ttk.Checkbutton(
            frame_mod_filter, text="Ignorar 57 - CT-e", variable=self.mod_57
        ).pack(side="left", padx=10)
        ttk.Checkbutton(frame_mod_filter, text="Ignorar 65 - NFC-e", variable=self.mod_65).pack(
            side="left", padx=10
        )

        # Frame para tipo de data de destino (correção)
        frame_dest_type = ttk.LabelFrame(
            self.root, text="Correção: alterar data de saída para", padding=5
        )
        frame_dest_type.pack(fill="x", padx=10, pady=5)

        ttk.Radiobutton(
            frame_dest_type,
            text="Dia específico",
            variable=self.dest_type,
            value="specific",
            command=self.toggle_dest_fields,
        ).grid(row=0, column=0, padx=5, pady=2, sticky="w")
        ttk.Radiobutton(
            frame_dest_type,
            text="Adicionar dias",
            variable=self.dest_type,
            value="add_days",
            command=self.toggle_dest_fields,
        ).grid(row=0, column=1, padx=5, pady=2, sticky="w")

        # Container para destino específico
        self.dest_specific_frame = ttk.Frame(frame_dest_type)
        self.dest_specific_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky="w")
        ttk.Label(self.dest_specific_frame, text="Nova data (DDMMAAAA):").pack(
            side="left"
        )
        self.dest_date_entry = ttk.Entry(self.dest_specific_frame, width=15)
        self.dest_date_entry.pack(side="left", padx=5)

        # Container para adicionar dias
        self.dest_add_frame = ttk.Frame(frame_dest_type)
        ttk.Label(self.dest_add_frame, text="Quantidade de dias a adicionar:").pack(
            side="left"
        )
        self.days_entry = ttk.Entry(self.dest_add_frame, width=10)
        self.days_entry.pack(side="left", padx=5)
        self.dest_add_frame.grid_forget()

        # Botão processar
        self.process_button = ttk.Button(
            self.root, text="Processar Arquivo", command=self.start_processing
        )
        self.process_button.pack(pady=20)

        # Barra de progresso (simples)
        self.progress = ttk.Progressbar(self.root, mode="indeterminate")
        self.progress.pack(fill="x", padx=10, pady=5)

        # Label de status
        self.status_label = ttk.Label(self.root, text="Aguardando...")
        self.status_label.pack(pady=5)

        # Inicializa visibilidade dos campos
        self.toggle_input_fields()
        self.toggle_dest_fields()

    def select_source(self):
        filename = filedialog.askopenfilename(
            title="Selecione o arquivo SPED de origem",
            filetypes=[("Arquivos SPED", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if filename:
            self.source_file.set(filename)

    def select_dest(self):
        filename = filedialog.asksaveasfilename(
            title="Salvar arquivo de destino",
            defaultextension=".txt",
            filetypes=[("Arquivos SPED", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if filename:
            self.dest_file.set(filename)

    def toggle_input_fields(self):
        if self.input_type.get() == "specific":
            self.specific_frame.grid()
            self.period_frame.grid_forget()
        else:
            self.specific_frame.grid_forget()
            self.period_frame.grid()

    def toggle_dest_fields(self):
        if self.dest_type.get() == "specific":
            self.dest_specific_frame.grid()
            self.dest_add_frame.grid_forget()
        else:
            self.dest_specific_frame.grid_forget()
            self.dest_add_frame.grid()

    def validate_date(self, date_str, field_name):
        """Valida string no formato DDMMAAAA e retorna objeto date"""
        try:
            return datetime.strptime(date_str, "%d%m%Y").date()
        except ValueError:
            messagebox.showerror(
                "Erro",
                f"{field_name} deve estar no formato DDMMAAAA (ex: 31122024). Valor informado: {date_str}",
            )
            return None

    def get_selected_models(self):
        """Retorna lista de modelos selecionados"""
        models = []
        if self.mod_55.get():
            models.append("55")
        if self.mod_57.get():
            models.append("57")
        if self.mod_65.get():
            models.append("65")
        return models

    def start_processing(self):
        # Verifica se os arquivos foram selecionados
        if not self.source_file.get() or not self.dest_file.get():
            messagebox.showerror("Erro", "Selecione o arquivo de origem e o destino.")
            return

        # Valida entradas conforme tipo
        if self.input_type.get() == "specific":
            date_str = self.specific_date_entry.get().strip()
            if not date_str:
                messagebox.showerror("Erro", "Informe a data específica para o filtro.")
                return
            input_date = self.validate_date(date_str, "Data do filtro (dia específico)")
            if input_date is None:
                return
            input_start = input_end = input_date
        else:  # período
            start_str = self.start_date_entry.get().strip()
            end_str = self.end_date_entry.get().strip()
            if not start_str or not end_str:
                messagebox.showerror(
                    "Erro", "Informe a data inicial e final do período."
                )
                return
            input_start = self.validate_date(start_str, "Data inicial")
            input_end = self.validate_date(end_str, "Data final")
            if input_start is None or input_end is None:
                return
            if input_start > input_end:
                messagebox.showerror(
                    "Erro", "Data inicial não pode ser maior que a data final."
                )
                return

        # Valida destino
        if self.dest_type.get() == "specific":
            new_date_str = self.dest_date_entry.get().strip()
            if not new_date_str:
                messagebox.showerror("Erro", "Informe a nova data de saída.")
                return
            new_date = self.validate_date(new_date_str, "Nova data")
            if new_date is None:
                return
            dest_value = new_date
            dest_is_specific = True
        else:  # adicionar dias
            days_str = self.days_entry.get().strip()
            if not days_str:
                messagebox.showerror(
                    "Erro", "Informe a quantidade de dias a adicionar."
                )
                return
            try:
                days = int(days_str)
            except ValueError:
                messagebox.showerror(
                    "Erro", "A quantidade de dias deve ser um número inteiro."
                )
                return
            dest_value = days
            dest_is_specific = False

        # Obtém modelos selecionados
        selected_models = self.get_selected_models()

        # Desabilita botão e inicia processamento em thread separada
        self.process_button.config(state="disabled")
        self.progress.start()
        self.status_label.config(text="Processando...")

        thread = threading.Thread(
            target=self.process_file,
            args=(
                self.source_file.get(),
                self.dest_file.get(),
                input_start,
                input_end,
                dest_is_specific,
                dest_value,
                selected_models,
            ),
        )
        thread.daemon = True
        thread.start()

    def process_file(
        self,
        source_path,
        dest_path,
        input_start,
        input_end,
        dest_is_specific,
        dest_value,
        selected_models,
    ):
        """Lê arquivo linha a linha, modifica C100 conforme filtros e escreve destino"""
        try:
            total_c100 = 0
            modified = 0
            errors = 0
            filtered_by_model = (
                0  # registros C100 que não passaram pelo filtro de modelo
            )

            # Determina codificação
            encodings = ["latin-1"]
            src_encoding = None
            for enc in encodings:
                try:
                    with open(source_path, "r", encoding=enc) as f:
                        f.read(1024)
                    src_encoding = enc
                    break
                except UnicodeDecodeError:
                    continue
            if src_encoding is None:
                raise Exception(
                    "Não foi possível determinar a codificação do arquivo de origem."
                )

            with open(source_path, "r", encoding=src_encoding) as infile, open(
                dest_path, "w", encoding=src_encoding, newline=""
            ) as outfile:

                for line in infile:
                    if line.startswith("|C100|"):
                        total_c100 += 1
                        fields = line.split("|")
                        # fields[0] vazio, fields[1]='C100', fields[2]=indice1, ...
                        # CAMPO MOD é índice 3 (quarto campo)
                        mod = fields[3].strip() if len(fields) > 3 else ""
                        # Data de saída é índice 11 (campo 12)
                        dt_sai_str = fields[11].strip() if len(fields) > 11 else ""

                        # Aplica filtro de modelo, se houver modelos selecionados
                        if selected_models:
                            if mod not in selected_models:
                                filtered_by_model += 1
                                outfile.write(line)
                                continue

                        if dt_sai_str:
                            try:
                                dt_sai = datetime.strptime(dt_sai_str, "%d%m%Y").date()
                                if input_start <= dt_sai <= input_end:
                                    # Aplica correção
                                    if dest_is_specific:
                                        new_dt = dest_value
                                    else:
                                        new_dt = dt_sai + timedelta(days=dest_value)
                                    fields[11] = new_dt.strftime("%d%m%Y")
                                    modified += 1
                                    line = "|".join(fields)
                            except ValueError:
                                errors += 1
                    outfile.write(line)

            self.root.after(
                0,
                self.finish_processing,
                total_c100,
                modified,
                errors,
                filtered_by_model,
                selected_models,
            )
        except Exception as e:
            self.root.after(0, self.show_error, str(e))

    def finish_processing(
        self, total_c100, modified, errors, filtered_by_model, selected_models
    ):
        self.progress.stop()
        self.process_button.config(state="normal")

        msg = f"Processamento concluído!\n\nTotal de registros C100 encontrados: {total_c100}\n"
        if selected_models:
            msg += f"Registros ignorados por modelo: {filtered_by_model}\n"
        msg += f"Registros modificados: {modified}\n"
        msg += f"Erros de data inválida: {errors}"

        self.status_label.config(text="Concluído.")
        messagebox.showinfo("Sucesso", msg)

    def show_error(self, error_msg):
        self.progress.stop()
        self.process_button.config(state="normal")
        self.status_label.config(text="Erro.")
        messagebox.showerror("Erro durante processamento", error_msg)


if __name__ == "__main__":
    root = tk.Tk()
    app = SPEDDateCorrector(root)
    root.mainloop()
