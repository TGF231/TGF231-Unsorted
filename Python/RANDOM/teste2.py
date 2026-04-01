import sys
import pandas as pd
import os
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QPushButton,
    QLabel,
    QFileDialog,
    QTextEdit,
    QProgressBar,
    QMessageBox,
    QGroupBox,
)
from PySide6.QtCore import QThread, Signal
import re


class ExcelToVCFConverter(QThread):
    progress = Signal(int)
    message = Signal(str)
    finished = Signal(bool)

    def __init__(self, excel_file, vcf_file):
        super().__init__()
        self.excel_file = excel_file
        self.vcf_file = vcf_file

    def clean_phone(self, phone):
        """Limpa e formata números de telefone"""
        if pd.isna(phone):
            return ""

        phone_str = str(phone)
        # Remove caracteres não numéricos, exceto +
        cleaned = re.sub(r"[^\d+]", "", phone_str)

        # Se não começar com +, assume Brasil
        if not cleaned.startswith("+"):
            if len(cleaned) == 11:  # Formato: 11987654321
                cleaned = f"+55{cleaned}"
            elif len(cleaned) == 10:  # Formato: 1187654321
                cleaned = f"+55{cleaned}"
            elif len(cleaned) == 8:  # Formato: 87654321
                cleaned = f"+5511{cleaned}"

        return cleaned

    def run(self):
        try:
            self.message.emit("Lendo arquivo Excel...")

            # Lê o arquivo Excel
            df = pd.read_excel(self.excel_file)

            self.message.emit(f"Encontradas {len(df)} linhas no Excel")

            # Mapeamento de colunas (pode ser ajustado conforme necessário)
            column_mapping = {
                "nome": ["nome", "name", "contato", "contact"],
                "telefone": ["telefone", "phone", "celular", "mobile"],
                "email": ["email", "e-mail"],
                "empresa": ["empresa", "company", "organização", "organization"],
                "cargo": ["cargo", "title", "posição", "position"],
            }

            # Encontra as colunas correspondentes
            actual_columns = {}
            for field, possible_names in column_mapping.items():
                for possible in possible_names:
                    if possible.lower() in [col.lower() for col in df.columns]:
                        matching_col = [
                            col for col in df.columns if col.lower() == possible.lower()
                        ][0]
                        actual_columns[field] = matching_col
                        break

            self.message.emit(f"Colunas mapeadas: {actual_columns}")

            # Cria arquivo VCF
            with open(self.vcf_file, "w", encoding="utf-8") as vcf_file:
                total_contacts = len(df)

                for index, row in df.iterrows():
                    # Progresso
                    progress = int((index + 1) / total_contacts * 100)
                    self.progress.emit(progress)

                    # Extrai dados
                    nome = (
                        row[actual_columns.get("nome", df.columns[0])]
                        if "nome" in actual_columns
                        else ""
                    )
                    telefone = (
                        row[actual_columns.get("telefone", "")]
                        if "telefone" in actual_columns
                        else ""
                    )
                    email = (
                        row[actual_columns.get("email", "")]
                        if "email" in actual_columns
                        else ""
                    )
                    empresa = (
                        row[actual_columns.get("empresa", "")]
                        if "empresa" in actual_columns
                        else ""
                    )
                    cargo = (
                        row[actual_columns.get("cargo", "")]
                        if "cargo" in actual_columns
                        else ""
                    )

                    # Limpa dados
                    if pd.isna(nome):
                        nome = f"Contato_{index + 1}"

                    telefone_clean = self.clean_phone(telefone)
                    if pd.isna(email):
                        email = ""
                    if pd.isna(empresa):
                        empresa = ""
                    if pd.isna(cargo):
                        cargo = ""

                    # Escreve no formato VCF
                    vcf_file.write("BEGIN:VCARD\n")
                    vcf_file.write("VERSION:3.0\n")
                    vcf_file.write(f"FN:{nome}\n")
                    vcf_file.write(f"N:{nome};;;\n")

                    if telefone_clean:
                        vcf_file.write(f"TEL;TYPE=CELL:{telefone_clean}\n")

                    if email:
                        vcf_file.write(f"EMAIL;TYPE=INTERNET:{email}\n")

                    if empresa:
                        vcf_file.write(f"ORG:{empresa}\n")

                    if cargo:
                        vcf_file.write(f"TITLE:{cargo}\n")

                    vcf_file.write("END:VCARD\n")

                    self.message.emit(f"Processando: {nome}")

            self.progress.emit(100)
            self.message.emit(f"Conversão concluída! Arquivo salvo em: {self.vcf_file}")
            self.finished.emit(True)

        except Exception as e:
            self.message.emit(f"Erro durante a conversão: {str(e)}")
            self.finished.emit(False)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Conversor Excel para VCF")
        self.setGeometry(100, 100, 600, 500)

        # Variáveis para armazenar caminhos dos arquivos
        self.excel_file = ""
        self.vcf_file = ""

        self.init_ui()

    def init_ui(self):
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        layout = QVBoxLayout(central_widget)

        # Grupo de seleção de arquivos
        file_group = QGroupBox("Seleção de Arquivos")
        file_layout = QVBoxLayout(file_group)

        # Seleção do arquivo Excel
        excel_layout = QHBoxLayout()
        self.excel_label = QLabel("Nenhum arquivo Excel selecionado")
        excel_btn = QPushButton("Selecionar Excel")
        excel_btn.clicked.connect(self.select_excel_file)
        excel_layout.addWidget(self.excel_label)
        excel_layout.addWidget(excel_btn)
        file_layout.addLayout(excel_layout)

        # Seleção do local para salvar VCF
        vcf_layout = QHBoxLayout()
        self.vcf_label = QLabel("Local de salvamento do VCF não definido")
        vcf_btn = QPushButton("Salvar VCF como...")
        vcf_btn.clicked.connect(self.select_vcf_file)
        vcf_layout.addWidget(self.vcf_label)
        vcf_layout.addWidget(vcf_btn)
        file_layout.addLayout(vcf_layout)

        layout.addWidget(file_group)

        # Botão de conversão
        self.convert_btn = QPushButton("Converter Excel para VCF")
        self.convert_btn.clicked.connect(self.start_conversion)
        self.convert_btn.setEnabled(False)
        layout.addWidget(self.convert_btn)

        # Barra de progresso
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # Área de log
        log_group = QGroupBox("Log de Execução")
        log_layout = QVBoxLayout(log_group)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        layout.addWidget(log_group)

        # Thread de conversão
        self.converter_thread = None

    def select_excel_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecionar arquivo Excel",
            "",
            "Excel Files (*.xlsx *.xls);;All Files (*)",
        )

        if file_path:
            self.excel_file = file_path
            self.excel_label.setText(os.path.basename(file_path))
            self.update_convert_button()
            self.log_text.append(f"Arquivo Excel selecionado: {file_path}")

    def select_vcf_file(self):
        if not self.excel_file:
            QMessageBox.warning(self, "Aviso", "Selecione primeiro o arquivo Excel!")
            return

        default_name = os.path.splitext(os.path.basename(self.excel_file))[0] + ".vcf"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Salvar arquivo VCF", default_name, "VCF Files (*.vcf);;All Files (*)"
        )

        if file_path:
            self.vcf_file = file_path
            self.vcf_label.setText(os.path.basename(file_path))
            self.update_convert_button()
            self.log_text.append(f"Arquivo VCF será salvo em: {file_path}")

    def update_convert_button(self):
        self.convert_btn.setEnabled(bool(self.excel_file and self.vcf_file))

    def start_conversion(self):
        if not self.excel_file or not self.vcf_file:
            QMessageBox.warning(self, "Aviso", "Selecione ambos os arquivos!")
            return

        self.convert_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.log_text.clear()
        self.log_text.append("Iniciando conversão...")

        # Inicia a thread de conversão
        self.converter_thread = ExcelToVCFConverter(self.excel_file, self.vcf_file)
        self.converter_thread.progress.connect(self.update_progress)
        self.converter_thread.message.connect(self.update_log)
        self.converter_thread.finished.connect(self.conversion_finished)
        self.converter_thread.start()

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def update_log(self, message):
        self.log_text.append(message)

    def conversion_finished(self, success):
        self.progress_bar.setVisible(False)
        self.convert_btn.setEnabled(True)

        if success:
            QMessageBox.information(self, "Sucesso", "Conversão concluída com sucesso!")
        else:
            QMessageBox.critical(self, "Erro", "Ocorreu um erro durante a conversão!")


def main():
    app = QApplication(sys.argv)

    # Verifica se pandas está instalado
    try:
        import pandas as pd
    except ImportError:
        QMessageBox.critical(
            None,
            "Erro",
            "A biblioteca pandas não está instalada!\n"
            "Instale com: pip install pandas openpyxl",
        )
        sys.exit(1)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
