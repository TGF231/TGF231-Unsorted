import sys
import os
import re
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from bs4 import Stylesheet
import pandas as pd
from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QPushButton, QWidget, QFileDialog, QDialog, QComboBox, QLineEdit, QMessageBox, QTextEdit)
from PyQt6.QtCore import Qt, QThreadPool, QRunnable
from PyQt6.QtGui import QIcon

class XMLProcessor(QRunnable):
    def __init__(self, file_path, content_tags_or_regexes, content_is_tag, grouping_tag_or_regex, grouping_is_tag):
        super().__init__()
        self.file_path = file_path
        self.content_tags_or_regexes = content_tags_or_regexes
        self.content_is_tag = content_is_tag
        self.grouping_tag_or_regex = grouping_tag_or_regex
        self.grouping_is_tag = grouping_is_tag
        self.result = None

    def run(self):
        if self.grouping_is_tag:
            self.result = self.process_by_grouping_tag()
        else:
            self.result = self.process_by_grouping_regex()

    def process_by_grouping_tag(self):
        try:
            tree = ET.parse(self.file_path)
            root = tree.getroot()
            namespace = {'ns': 'http://www.portalfiscal.inf.br/nfe'}
            results = []

            grouping_xpath = './/' + '/'.join([f'ns:{tag}' for tag in self.grouping_tag_or_regex.split(' > ')])
            grouping_elements = root.findall(grouping_xpath, namespaces=namespace)
            grouping_values = [element.text for element in grouping_elements if element is not None]

            for grouping_value in grouping_values:
                result = {self.grouping_tag_or_regex: [grouping_value]}  # Agrupamento como lista de um único valor
                for tag_or_regex in self.content_tags_or_regexes:
                    if self.content_is_tag:
                        tags = tag_or_regex.split(' > ')
                        xpath_expression = './/' + '/'.join([f'ns:{tag}' for tag in tags])
                        elements = root.findall(xpath_expression, namespaces=namespace)
                        result[tag_or_regex] = [element.text for element in elements if element is not None]
                    else:
                        with open(self.file_path, 'r', encoding='utf-8') as file:
                            content = file.read()
                        matches = re.findall(tag_or_regex, content)
                        result[tag_or_regex] = matches
                results.append(result)
            return results
        except Exception as e:
            return []

    def process_by_grouping_regex(self):
        try:
            with open(self.file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            results = []
            grouping_matches = re.findall(self.grouping_tag_or_regex, content)
            for grouping_value in grouping_matches:
                result = {self.grouping_tag_or_regex: [grouping_value]}
                for tag_or_regex in self.content_tags_or_regexes:
                    if self.content_is_tag:
                        tree = ET.ElementTree(ET.fromstring(content))
                        root = tree.getroot()
                        namespace = {'ns': 'http://www.portalfiscal.inf.br/nfe'}
                        tags = tag_or_regex.split(' > ')
                        xpath_expression = './/' + '/'.join([f'ns:{tag}' for tag in tags])
                        elements = root.findall(xpath_expression, namespaces=namespace)
                        result[tag_or_regex] = [element.text for element in elements if element is not None]
                    else:
                        matches = re.findall(tag_or_regex, content)
                        result[tag_or_regex] = matches
                results.append(result)
            return results
        except Exception as e:
            return []

class XMLExtractorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        
    def get_resource_path(self, relative_path):
        if getattr(sys, 'frozen', False):  # check if application is frozen
            base_path = os.path.dirname(sys.executable)  # type: ignore # PyInstaller creates a temp folder and stores path here
        else:
            base_path = os.path.abspath(os.path.dirname(__file__))  # get path of the current script

        real_path = os.path.join(base_path, relative_path)
        
        real_path = os.path.normpath(real_path)
        
        return real_path

    def initUI(self):
        self.setWindowTitle('XML Scrapper')
        self.setGeometry(100, 100, 500, 360)
        self.arrow_down_path = self.get_resource_path(r'icons\arrow-down.svg')
        self.arrow_down_on_path = self.get_resource_path(r'icons\arrow-down-on.svg')
        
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
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #9d0e0e;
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
                padding-left: 10px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid darkgray;
                background-color: #505154;
                color: white;
                border-radius: 4px;
            }
            QAbstractItemView::item {
                border: none;
            }
            QAbstractItemView::item::focus {
                background-color: #9d0e0e;
                color: white;
                border: none;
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
                background-color: #9d0e0e;
                width: 15px;
                border-radius: 4px;
            }
            QComboBox::down-arrow {
                image: url("""+self.arrow_down_path+""");
                width: 10px;
                height: 10px;
            }
            QComboBox::down-arrow:on {
                image: url("""+self.arrow_down_on_path+""");
            }
        """)
        
        print(self.arrow_down_path)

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
        self.file_count_label.setFixedSize(240, 30)

        self.grouping_combobox = QComboBox(self)
        self.grouping_combobox.addItems(['Tag', 'Regex'])
        self.grouping_combobox.move(20, 60)
        self.grouping_combobox.setFixedSize(80, 30)

        self.grouping_input = QLineEdit(self)
        self.grouping_input.move(20, 100)
        self.grouping_input.setFixedSize(460, 30)
        self.grouping_input.setPlaceholderText('Filtro de agrupamento "Exemplo: nNF"')

        self.grouping_count_button = QPushButton('Verificar', self)
        self.grouping_count_button.move(110, 60)
        self.grouping_count_button.setFixedSize(80, 30)
        self.grouping_count_button.clicked.connect(self.check_grouping_count)

        self.grouping_count_label = QLabel('Tags/Regex Encontrados: 0', self)
        self.grouping_count_label.move(200, 60)
        self.grouping_count_label.setFixedSize(300, 30)

        self.content_combobox = QComboBox(self)
        self.content_combobox.addItems(['Tag', 'Regex'])
        self.content_combobox.move(20, 140)
        self.content_combobox.setFixedSize(80, 30)

        self.content_input = QLineEdit(self)
        self.content_input.move(20, 180)
        self.content_input.setFixedSize(370, 30)
        self.content_input.setPlaceholderText('Filtro de conteúdo "Verifique a janela de ajuda"')

        self.content_check_button = QPushButton('Verificar', self)
        self.content_check_button.move(110, 140)
        self.content_check_button.setFixedSize(80, 30)
        self.content_check_button.clicked.connect(self.check_content_validity)
        
        self.edit_content_button = QPushButton('Expandir', self)
        self.edit_content_button.move(400, 180)
        self.edit_content_button.setFixedSize(80, 30)
        self.edit_content_button.clicked.connect(self.open_edit_content_window)

        self.content_check_label = QLabel('Conteúdo Válido: Não Verificado', self)
        self.content_check_label.move(200, 140)
        self.content_check_label.setFixedSize(300, 30)

        self.extract_button = QPushButton('Extrair', self)
        self.extract_button.move(170, 270)
        self.extract_button.setFixedSize(160, 60)
        self.extract_button.setStyleSheet("font-size: 24px")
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

        self.file_paths = []
        self.save_location = ''
        self.thread_pool = QThreadPool()

    def show_help(self):
        help_message = QMessageBox(self)
        help_message.setWindowTitle('Ajuda')
        help_message.setGeometry(100, 100, 600, 400)
        help_message.setText('''Essa ferramenta foi desenvolvida para extrair informações
específicas de arquivos XML e salvar em XLSX (Excel).

Funcionamento:
• O filtro de agrupamento tem a função de indicador de origem do conteúdo extraído.
  Exemplo: Selecionar o modo Tag e inserir a tag "nNF" irá agrupar os conteúdos baseado no número da nota fiscal.

• O filtro de conteúdo tem a função de selecionar quais informações serão extraídas dos arquivos.
  Esse filtro aceita algumas condicionais para tratar as Tags.
  
  Condicional de SubTag ' > ' (Espaço, Maior Que, Espaço):
Essa condicional determina o caminho exato para a Tag. Exemplo: "dest > xNome" resultará na extração da Tag 'xNome' apenas se ela estiver dentro da Tag 'dest' ou seja, o resultado da extração será a Tag 'xNome' dentro da Tag do destinatário
  
  Condicional de MultiTag ',' (Vírgula):
Para extrair mais de uma Tag, basta separá-las por vírgula. Exemplo: 'vBC, vICMS, vNF'
''')
        help_message.exec()
        
    def open_edit_content_window(self):
        edit_window = EditContentWindow(self)
        edit_window.exec()
        
    def process_file(self, file_path, content_tags_or_regexes, content_is_tag, grouping_tag_or_regex, grouping_is_tag):
        processor = XMLProcessor(file_path, content_tags_or_regexes, content_is_tag, grouping_tag_or_regex, grouping_is_tag)
        processor.run()
        return processor.result

    def select_files_or_folder(self):
        if self.select_function_combobox.currentText() == 'Pasta':
            folder_path = QFileDialog.getExistingDirectory(self, 'Selecionar Pasta')
            if folder_path:
                self.file_paths = [
                    os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.endswith('.xml') or f.endswith('.Xml')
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

        content_tags_or_regexes = [tag.strip() for tag in self.content_input.text().split(',')]
        grouping_tag_or_regex = self.grouping_input.text()
        content_is_tag = self.content_combobox.currentText() == 'Tag'
        grouping_is_tag = self.grouping_combobox.currentText() == 'Tag'

        results = []

        def handle_result(result):
            results.extend(result)

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_file, file_path, content_tags_or_regexes, content_is_tag, grouping_tag_or_regex, grouping_is_tag)
                for file_path in self.file_paths
            ]
            for future in futures:
                future.add_done_callback(lambda fut: handle_result(fut.result()))

        # Save results to XLSX
        self.save_to_xlsx(results)
    
    def save_to_xlsx(self, data):
        all_rows = []

        for result in data:
            if not result:
                continue
    
            # Pegando o valor do agrupamento
            grouping_value = result[self.grouping_input.text()][0] if result[self.grouping_input.text()] else None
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
        grouping_tag_or_regex = self.grouping_input.text()
        content_tags_or_regexes = [tag.strip() for tag in self.content_input.text().split(',')]
        grouping_is_tag = self.grouping_combobox.currentText() == 'Tag'
        content_is_tag = self.content_combobox.currentText() == 'Tag'
        unique_grouping_values = set()

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_file, file_path, content_tags_or_regexes, content_is_tag, grouping_tag_or_regex, grouping_is_tag)
                for file_path in self.file_paths
            ]
            for future in futures:
                results = future.result()
                for result in results: # type: ignore
                    grouping_value = result.get(grouping_tag_or_regex)
                    if grouping_value:
                        unique_grouping_values.update(grouping_value)

        self.grouping_count_label.setText(f'Tags/Regex Encontrados: {len(unique_grouping_values)}')

    def check_content_validity(self):
        content_tags_or_regexes = [tag.strip() for tag in self.content_input.text().split(',')]
        grouping_tag_or_regex = self.grouping_input.text()
        content_is_tag = self.content_combobox.currentText() == 'Tag'
        grouping_is_tag = self.grouping_combobox.currentText() == 'Tag'
        found = False

        with ThreadPoolExecutor() as executor:
            futures = [
                executor.submit(self.process_file, file_path, content_tags_or_regexes, content_is_tag, grouping_tag_or_regex, grouping_is_tag)
                for file_path in self.file_paths
            ]
            for future in futures:
                results = future.result()
                for result in results: # type: ignore
                    if any(result.values()):
                        found = True
                        break

        self.content_check_label.setText('Conteúdo Válido: Sim' if found else 'Conteúdo Válido: Não')
            
class EditContentWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Editar Conteúdo')
        self.resize(500, 400)

        self.label = QLabel('Editar Conteúdo:', self)
        self.label.move(20, 20)
        self.label.adjustSize()

        self.edit_text = QTextEdit(self)
        self.edit_text.move(20, 50)
        self.edit_text.resize(460, 300)

        self.save_button = QPushButton('Salvar', self)
        self.save_button.move(200, 360)
        self.save_button.resize(100, 30)
        self.save_button.clicked.connect(self.save_content)

    def save_content(self):
        new_content = self.edit_text.toPlainText()
        parent_app = self.parent()
        if isinstance(parent_app, XMLExtractorApp):
            parent_app.content_input.setText(new_content)  # Atualiza o content_input na janela principal
        self.close()

def main():
    applicationPath = ""
    if hasattr(sys, 'frozen'):
        applicationPath = os.path.dirname(sys.executable)
    else:
        applicationPath = os.path.dirname(__file__)

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(os.path.join(applicationPath, 'icons/icon.ico')))
    window = XMLExtractorApp()
    window.setWindowIcon(QIcon(os.path.join(applicationPath, 'icons/icon.ico')))
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()