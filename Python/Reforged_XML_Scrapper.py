import sys
import os
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QPushButton, QWidget, QFileDialog, QDialog, QComboBox, QLineEdit, QMessageBox, QTextEdit)
from PyQt6.QtCore import Qt, QThreadPool, QRunnable

class XMLProcessor(QRunnable):
    def __init__(self, file_path, tags_or_regexes, is_tag, grouping_tag):
        super().__init__()
        self.file_path = file_path
        self.tags_or_regexes = tags_or_regexes
        self.is_tag = is_tag
        self.grouping_tag = grouping_tag
        self.result = None

    def run(self):
        if self.is_tag:
            self.result = self.process_by_tags()
        else:
            self.result = self.process_by_regexes()

    def process_by_tags(self):
        try:
            tree = ET.parse(self.file_path)
            root = tree.getroot()
            namespace = {'ns': 'http://www.portalfiscal.inf.br/nfe'}
            results = []

            grouping_xpath = './/' + '/'.join([f'ns:{tag}' for tag in self.grouping_tag.split(' > ')])
            grouping_elements = root.findall(grouping_xpath, namespaces=namespace)
            grouping_values = [element.text for element in grouping_elements if element is not None]

            for grouping_value in grouping_values:
                result = {self.grouping_tag: [grouping_value]}  # Agrupamento como lista de um único valor
                for tag_or_path in self.tags_or_regexes:
                    tags = tag_or_path.split(' > ')
                    xpath_expression = './/' + '/'.join([f'ns:{tag}' for tag in tags])
                    elements = root.findall(xpath_expression, namespaces=namespace)
                    result[tag_or_path] = [element.text for element in elements if element is not None]
                results.append(result)
            return results
        except Exception as e:
            return []

    def process_by_regexes(self):
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            results = []
            grouping_matches = re.findall(self.grouping_tag, content)
            for grouping_value in grouping_matches:
                result = {self.grouping_tag: [grouping_value]}
                for regex in self.tags_or_regexes:
                    matches = re.findall(regex, content)
                    result[regex] = matches
                results.append(result)
            return results
        except Exception as e:
            return []

class XMLExtractorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('XML Scrapper')
        self.setGeometry(100, 100, 500, 400)
        
        self.setStyleSheet("""
            QWidget {
                color: white;
                font-size: 14px;
                font-family: Arial, sans-serif;
                background-color: #1f1f1f;
            }
            QPushButton {
                background-color: #7d0e0e;
                color: white;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #ff0000;
            }
            QLabel {
                font-weight: bold;
                margin: 5px 0;
            }
            QLineEdit {
                background-color: #4f4f4f;
                border: 1px solid #BDC3C7;
                border-radius: 5px;
                padding: 5px;
            }
            QTextEdit {
                background-color: #4f4f4f;
                border: 1px solid #BDC3C7;
                border-radius: 5px;
                padding: 5px;
            }
            QComboBox {
                background-color: #303134;
                color: white;
                border-radius: 4px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid darkgray;
                selection-background-color: #7d0e0e;
                background-color: #505154;
                color: white;
                border-radius: 4px;
            }
            QComboBox QAbstractItemView:activated {
                border: 1px solid red;
            }
            QComboBox:hover {
                background-color: #404144;
                color: white;
                border-radius: 4px;
            }
            QComboBox::drop-down:button {
                background-color: #7d0e0e;
                width: 15px;
                border-radius: 4px;
            }
            QComboBox::drop-down:hover {
                background-color: #9d2e2e;
                width: 15px;
                border-radius: 4px;
            }
            QComboBox::down-arrow {
                
            }
        """)

        self.help_button = QPushButton('?', self)
        self.help_button.setFixedSize(30, 30)
        self.help_button.move(450, 20)
        self.help_button.clicked.connect(self.show_help)

        self.select_function_combobox = QComboBox(self)
        self.select_function_combobox.addItems(['Pasta', 'Arquivos'])
        self.select_function_combobox.move(20, 20)
        self.select_function_combobox.setFixedSize(80, 30)

        self.select_button = QPushButton('Selecionar', self)
        self.select_button.move(110, 20)
        self.select_button.setFixedSize(80, 30)
        self.select_button.clicked.connect(self.select_files_or_folder)

        self.file_count_label = QLabel('Arquivos Selecionados: 0', self)
        self.file_count_label.move(200, 20)
        self.file_count_label.setMinimumSize(200, 30)
        self.file_count_label.setMaximumSize(300, 30)

        self.grouping_combobox = QComboBox(self)
        self.grouping_combobox.addItems(['Tag', 'Regex'])
        self.grouping_combobox.move(20, 60)
        self.grouping_combobox.setFixedSize(80, 30)

        self.grouping_input = QLineEdit(self)
        self.grouping_input.move(20, 100)
        self.grouping_input.setFixedSize(460, 30)
        self.grouping_input.setPlaceholderText(' Filtro de agrupamento "Exemplo: nNF"')

        self.grouping_count_button = QPushButton('Verificar', self)
        self.grouping_count_button.move(110, 60)
        self.grouping_count_button.setFixedSize(80, 30)
        self.grouping_count_button.clicked.connect(self.check_grouping_count)

        self.grouping_count_label = QLabel('Tags/Regex Encontrados: 0', self)
        self.grouping_count_label.move(200, 60)
        self.grouping_count_label.setMinimumSize(200, 30)
        self.grouping_count_label.setMaximumSize(300, 30)

        self.content_combobox = QComboBox(self)
        self.content_combobox.addItems(['Tag', 'Regex'])
        self.content_combobox.move(20, 140)
        self.content_combobox.setFixedSize(80, 30)

        self.content_input = QLineEdit(self)
        self.content_input.move(20, 180)
        self.content_input.setFixedSize(370, 30)
        self.content_input.setPlaceholderText(' Filtro de conteúdo "Verifique a janela de ajuda"')

        self.content_check_button = QPushButton('Verificar', self)
        self.content_check_button.move(110, 140)
        self.content_check_button.setFixedSize(80, 30)
        self.content_check_button.clicked.connect(self.check_content_validity)

        self.content_check_label = QLabel('Conteúdo Válido: Não Verificado', self)
        self.content_check_label.move(200, 140)
        self.content_check_label.setFixedSize(300, 30)

        self.extract_button = QPushButton('Iniciar Extração', self)
        self.extract_button.move(20, 300)
        self.extract_button.clicked.connect(self.start_extraction)

        self.save_location_button = QPushButton('Selecionar', self)
        self.save_location_button.move(20, 220)
        self.save_location_button.setFixedSize(80, 30)
        self.save_location_button.clicked.connect(self.select_save_location)

        self.save_location_label = QLabel('Selecione onde salvar o arquivo', self)
        self.save_location_label.setWordWrap(True)
        self.save_location_label.move(110, 220)
        self.save_location_label.setMinimumSize(360, 30)
        self.save_location_label.setMaximumSize(360, 60)
        
        self.edit_content_button = QPushButton('Expandir', self)
        self.edit_content_button.move(400, 180)
        self.edit_content_button.setFixedSize(80, 30)
        self.edit_content_button.clicked.connect(self.open_edit_content_window)

        self.show()

        self.file_paths = []
        self.save_location = ''
        self.thread_pool = QThreadPool()

    def show_help(self):
        QMessageBox.information(self, 'Ajuda', '''Essa ferramenta foi desenvolvida para extrair informações
específicas de arquivos XML e salvar em formato XLSX (Excel).
Funcionamento:
''')
        
    def open_edit_content_window(self):
        edit_window = EditContentWindow(self)
        edit_window.exec()
        
    def process_file(self, file_path, tags_or_regexes, is_tag, grouping_tag):
        processor = XMLProcessor(file_path, tags_or_regexes, is_tag, grouping_tag)
        processor.run()
        return processor.result

    def select_files_or_folder(self):
        if self.select_function_combobox.currentText() == 'Pasta':
            folder_path = QFileDialog.getExistingDirectory(self, 'Selecionar Pasta')
            if folder_path:
                self.file_paths = [
                    os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith('.xml')
                ]
        else:
            self.file_paths, _ = QFileDialog.getOpenFileNames(self, 'Arquivos', '', 'XML Files (*.xml)')

        self.file_count_label.setText(f'Arquivos Selecionados: {len(self.file_paths)}')

    def select_save_location(self):
        save_location = QFileDialog.getSaveFileName(self, 'Selecionar Local de Salvamento', '', 'Excel Files (*.xlsx)')
        if save_location[0]:
            self.save_location = save_location[0]
            self.save_location_label.setText(f'Salvar em: {self.save_location}')

    def start_extraction(self):
        if not self.file_paths:
            QMessageBox.warning(self, 'Aviso', 'Nenhum arquivo selecionado!')
            return

        if not self.save_location:
            QMessageBox.warning(self, 'Aviso', 'Nenhum local de salvamento selecionado!')
            return

        tags_or_regexes = [tag.strip() for tag in self.content_input.text().split(',')]
        grouping_tag = self.grouping_input.text()
        is_tag = self.grouping_combobox.currentText() == 'Tag'

        results = []

        def handle_result(result):
            results.extend(result)

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_file, file_path, tags_or_regexes, is_tag, grouping_tag)
                for file_path in self.file_paths
            ]
            for future in futures:
                future.add_done_callback(lambda fut: handle_result(fut.result()))

        # Save results to XLSX
        self.save_to_xlsx(results)
    
    def save_to_xlsx(self, data):
        all_rows = []

        for result in data:
            grouping_value = result[self.grouping_input.text()][0]  # Pegando o valor do agrupamento
            tags = list(result.keys())
            tags.remove(self.grouping_input.text())  # Remover a tag de agrupamento da lista de tags

            # Determinar o número máximo de valores para qualquer tag, exceto a de agrupamento
            num_values = max(len(result[tag]) for tag in tags)

            for i in range(num_values):
                row = {self.grouping_input.text(): grouping_value}

                for tag in tags:
                    if len(result[tag]) > i:
                        row[tag] = result[tag][i]
                    else:
                        row[tag] = None

                all_rows.append(row)

        try:
            df = pd.DataFrame(all_rows)
            with pd.ExcelWriter(self.save_location, engine='xlsxwriter') as writer:
                df.to_excel(writer, index=False, sheet_name='Data')
            QMessageBox.information(self, 'Concluído', f'A extração foi concluída e os resultados foram salvos em {self.save_location}.')
        except PermissionError:
            QMessageBox.warning(self, 'Erro', 'Não foi possível salvar o arquivo. Verifique se ele está aberto e tente novamente.')
    
    
    def check_grouping_count(self):
        tags_or_regexes = [tag.strip() for tag in self.grouping_input.text().split(',')]
        grouping_tag = self.grouping_input.text()  # Certifique-se de obter o valor do campo de entrada para agrupamento
        is_tag = self.grouping_combobox.currentText() == 'Tag'
        count = 0

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_file, file_path, tags_or_regexes, is_tag, grouping_tag)
                for file_path in self.file_paths
            ]
            for future in futures:
                results = future.result()
                for result in results: # type: ignore
                    for key in result:
                        if result[key]:
                            count += len(result[key])

        self.grouping_count_label.setText(f'Tags/Regex Encontrados: {count}')

    def check_content_validity(self):
        tag_or_regex = self.content_input.text()
        grouping_tag = self.grouping_input.text()
        is_tag = self.content_combobox.currentText() == 'Tag'
        found = False

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_file, file_path, tag_or_regex, is_tag, grouping_tag)
                for file_path in self.file_paths
            ]
            for future in futures:
                result = future.result()
                if result:
                    found = True
                    break

        if found:
            self.content_check_label.setText('Conteúdo Válido: Sim')
        else:
            self.content_check_label.setText('Conteúdo Válido: Não')
            
class EditContentWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Editar Conteúdo')
        self.resize(300, 150)

        self.label = QLabel('Editar Conteúdo:', self)
        self.label.move(20, 20)
        self.label.adjustSize()

        self.edit_text = QTextEdit(self)
        self.edit_text.move(20, 50)
        self.edit_text.resize(260, 30)

        self.save_button = QPushButton('Salvar', self)
        self.save_button.move(100, 100)
        self.save_button.resize(100, 30)
        self.save_button.clicked.connect(self.save_content)

    def save_content(self):
        new_content = self.edit_text.toPlainText()
        parent_app = self.parent()
        if isinstance(parent_app, XMLExtractorApp):
            parent_app.content_input.setText(new_content)  # Atualiza o content_input na janela principal
        self.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = XMLExtractorApp()
    window.show()
    sys.exit(app.exec())
