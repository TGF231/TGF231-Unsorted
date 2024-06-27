from PyQt5 import QtWidgets, QtGui, QtCore
import sys
import xml.etree.ElementTree as ET
import re
from openpyxl import Workbook

class XMLToXLSXConverter(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        layout = QtWidgets.QVBoxLayout(self)

        # StyleSheet for the whole application
        self.setStyleSheet("""
            QWidget {
                font-size: 12px;
                font-family: Arial, sans-serif;
            }
            QPushButton {
                background-color: #5DADE2;
                color: white;
                border-radius: 3px;
                padding: 5px;
            }
            QPushButton:hover {
                background-color: #3498DB;
            }
            QLabel {
                font-weight: bold;
                margin: 3px 0;
            }
            QTextEdit {
                border: 1px solid #BDC3C7;
                border-radius: 3px;
                padding: 3px;
            }
        """)

        self.file_selector = QtWidgets.QFileDialog(self, 'Select XML Files or Directory', '', 'XML Files (*.xml)')
        self.file_selector.setFileMode(QtWidgets.QFileDialog.ExistingFiles)
        self.file_selector.setOption(QtWidgets.QFileDialog.DontUseNativeDialog, True)
        self.file_selector.setViewMode(QtWidgets.QFileDialog.Detail)
        self.file_selector.filesSelected.connect(self.updateFileCount)

        self.select_files_button = QtWidgets.QPushButton('Select Files', self)
        self.select_files_button.setFixedSize(200, 30)
        self.select_files_button.clicked.connect(self.file_selector.show)
        self.select_files_button.setStyleSheet("font-size: 16px")
        layout.addWidget(self.select_files_button)

        self.file_count_label = QtWidgets.QLabel('No files selected', self)
        self.file_count_label.setStyleSheet("font-size: 14px")
        layout.addWidget(self.file_count_label)

        self.group_by_label = QtWidgets.QLabel('Group by:', self)
        layout.addWidget(self.group_by_label)

        self.group_by_combo = QtWidgets.QComboBox(self)
        self.group_by_combo.addItems(['Tag', 'Regex'])
        self.group_by_combo.setFixedSize(200, 30)
        layout.addWidget(self.group_by_combo)

        self.group_option_label = QtWidgets.QLabel('Select Grouping Tag or Enter Regex:', self)
        layout.addWidget(self.group_option_label)

        self.group_option_text = QtWidgets.QTextEdit(self)
        self.group_option_text.setFixedSize(400, 100)
        layout.addWidget(self.group_option_text)

        self.extract_by_label = QtWidgets.QLabel('Extract by:', self)
        layout.addWidget(self.extract_by_label)

        self.extract_by_combo = QtWidgets.QComboBox(self)
        self.extract_by_combo.addItems(['Tag', 'Regex'])
        self.extract_by_combo.setFixedSize(200, 30)
        layout.addWidget(self.extract_by_combo)

        self.option_label = QtWidgets.QLabel('Select Tags or Enter Regex:', self)
        layout.addWidget(self.option_label)

        self.option_text = QtWidgets.QTextEdit(self)
        self.option_text.setFixedSize(400, 100)
        layout.addWidget(self.option_text)

        self.export_button = QtWidgets.QPushButton('Export to XLSX', self)
        self.export_button.setFixedSize(200, 40)
        self.export_button.clicked.connect(self.exportToXLSX)
        layout.addWidget(self.export_button)

        self.help_button = QtWidgets.QPushButton('Help', self)
        self.help_button.setFixedSize(200, 40)
        self.help_button.clicked.connect(self.showHelp)
        layout.addWidget(self.help_button)

        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        self.setLayout(layout)
        self.setWindowTitle('XML to XLSX Converter')
        self.setFixedSize(500, 600)

    def updateFileCount(self, files):
        self.file_count_label.setText(f'Selected {len(files)} files')

    def exportToXLSX(self):
        files = self.file_selector.selectedFiles()
        group_by = self.group_by_combo.currentText()
        group_option = self.group_option_text.toPlainText()
        extract_by = self.extract_by_combo.currentText()
        option = self.option_text.toPlainText()

        data = self.extract_content(files, group_by, group_option, extract_by, option)
        self.export_to_xlsx(data)

    def extract_content(self, files, group_by, group_option, extract_by, option):
        extracted_data = []
        for file in files:
            tree = ET.parse(file)
            root = tree.getroot()

            grouping_elements = []
            if group_by == 'Tag':
                grouping_elements = root.findall(f".//{group_option.strip()}")
            elif group_by == 'Regex':
                pattern = re.compile(group_option)
                for element in root.iter():
                    if pattern.search(element.tag) or pattern.search(element.text):
                        grouping_elements.append(element)

            for grouping_element in grouping_elements:
                row = [grouping_element.tag if group_by == 'Tag' else group_option]
                if extract_by == 'Tag':
                    tags = option.split(',')
                    for tag in tags:
                        elements = grouping_element.findall(f".//{tag.strip()}")
                        row.extend([element.text for element in elements])
                elif extract_by == 'Regex':
                    pattern = re.compile(option)
                    for element in grouping_element.iter():
                        if pattern.search(element.tag) or pattern.search(element.text):
                            row.append(element.text)
                extracted_data.append(row)

        return extracted_data

    def export_to_xlsx(self, data, filename='output.xlsx'):
        workbook = Workbook()
        sheet = workbook.active

        if data:
            headers = ['Grouping Tag/Regex'] + [f'Extracted Content {i+1}' for i in range(len(data[0])-1)]
            sheet.append(headers)

        for row in data:
            sheet.append(row)

        workbook.save(filename)

    def showHelp(self):
        help_message = "Help content explaining the usage of the application..."
        QtWidgets.QMessageBox.information(self, 'Help', help_message)

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    ex = XMLToXLSXConverter()
    ex.show()
    sys.exit(app.exec_())
