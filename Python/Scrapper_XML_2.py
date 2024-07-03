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
        # Set fixed size for the window
        self.setFixedSize(460, 460)
        self.setWindowTitle('XML Scrapper by WyuMeg')

        # StyleSheet for the whole application
        self.setStyleSheet("""
            QWidget {
                color: white;
                font-size: 14px;
                font-family: Arial, sans-serif;
                background-color: #111111;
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
            QTextEdit {
                border: 1px solid #BDC3C7;
                border-radius: 5px;
                padding: 5px;
            }
            QHeaderView::section {
                background-color: #111111;
                color: white;
            }
            QComboBox {
                background-color: #353535;
                color: white;
                border-radius: 4px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid darkgray;
                selection-background-color: #7d0e0e;
                background-color: #454545;
                color: white;
                border-radius: 4px;
            }
            QComboBox QAbstractItemView:activated {
                border: 1px solid red;
            }
            QComboBox:hover {
                background-color: #454545;
                color: white;
                border-radius: 4px;
            }
            QComboBox::drop-down:button {
                background-color: #7d0e0e;
                width: 15px;
                border-radius: 4px;
            }
            QComboBox::drop-down:hover {
                background-color: #ff0000;
                width: 15px;
                border-radius: 4px;
            }
        """)

        self.file_selector = QtWidgets.QFileDialog(self, 'Select XML Files or Directory', '', 'XML Files (*.xml)')
        self.file_selector.setFileMode(QtWidgets.QFileDialog.ExistingFiles)
        self.file_selector.setOption(QtWidgets.QFileDialog.DontUseNativeDialog, False)
        self.file_selector.setViewMode(QtWidgets.QFileDialog.Detail)
        self.file_selector.filesSelected.connect(self.updateFileCount)
        self.file_selector.resize(800, 500)

        # Select Files/Directory Button
        self.select_files_button = QtWidgets.QPushButton('Select Files', self)
        self.select_files_button.setFixedSize(200, 30)
        self.select_files_button.move(20, 20)
        self.select_files_button.clicked.connect(self.file_selector.show)

        # File count label
        self.file_count_label = QtWidgets.QLabel('No files selected', self)
        self.file_count_label.setStyleSheet("font-size: 14px")
        self.file_count_label.move(240, 22)

        # Group by Label
        self.group_by_label = QtWidgets.QLabel('Group by:', self)
        self.group_by_label.move(20, 60)

        # Group by ComboBox
        self.group_by_combo = QtWidgets.QComboBox(self)
        self.group_by_combo.addItems(['Tag', 'Regex'])
        self.group_by_combo.setFixedSize(100, 30)
        self.group_by_combo.move(120, 60)

        # Group option label
        self.group_option_label = QtWidgets.QLabel('Select Grouping Tag or Regex:', self)
        self.group_option_label.move(20, 100)

        # Group option text edit
        self.group_option_text = QtWidgets.QTextEdit(self)
        self.group_option_text.setFixedSize(420, 50)
        self.group_option_text.move(20, 140)

        # Extract by label
        self.extract_by_label = QtWidgets.QLabel('Extract by:', self)
        self.extract_by_label.move(20, 200)

        # Extract by ComboBox
        self.extract_by_combo = QtWidgets.QComboBox(self)
        self.extract_by_combo.addItems(['Tag', 'Regex'])
        self.extract_by_combo.setFixedSize(100, 30)
        self.extract_by_combo.move(120, 200)

        # Option label
        self.option_label = QtWidgets.QLabel('Select Tags or Regex:', self)
        self.option_label.move(20, 240)

        # Option text edit
        self.option_text = QtWidgets.QTextEdit(self)
        self.option_text.setFixedSize(420, 100)
        self.option_text.move(20, 270)

        # Export Button
        self.export_button = QtWidgets.QPushButton('Export', self)
        self.export_button.setFixedSize(200, 40)
        self.export_button.move(20, 390)
        self.export_button.clicked.connect(self.exportToXLSX)

        # Help Button
        self.help_button = QtWidgets.QPushButton('Help', self)
        self.help_button.setFixedSize(200, 40)
        self.help_button.move(240, 390)
        self.help_button.clicked.connect(self.showHelp)
        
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
    ns = {'ns': 'http://www.portalfiscal.inf.br/nfe'}  # Default namespace, adjust based on actual XML

    for file in files:
        tree = ET.parse(file)
        root = tree.getroot()

        # Determine grouping elements based on user input
        if group_by == 'Tag':
            grouping_elements = root.findall(f".//ns:{group_option}", ns)
        elif group_by == 'Regex':
            pattern = re.compile(group_option)
            grouping_elements = [elem for elem in root.iter() if pattern.match(elem.tag)]

        # Process each grouping element to extract data
        for grouping_element in grouping_elements:
            row = []

            if extract_by == 'Tag':
                tags = option.split(',')
                for tag in tags:
                    elements = grouping_element.findall(f"./ns:{tag.strip()}", ns)
                    extracted_texts = [elem.text for elem in elements if elem is not None]
                    row.extend(extracted_texts)
            elif extract_by == 'Regex':
                pattern = re.compile(option)
                for elem in grouping_element.iter():
                    if pattern.match(elem.tag) or pattern.search(elem.text):
                        row.append(elem.text)

            extracted_data.append(row)
            
        return extracted_data

    def export_to_xlsx(self, data, filename='output.xlsx'):
        workbook = Workbook()
        sheet = workbook.active

        if data:
            headers = ['Grouping Tag/Regex'] + [f'Extracted Content {i+1}' for i in range(len(data[0])-1)]
            sheet.append(headers) # type: ignore

        for row in data:
            sheet.append(row) # type: ignore

        workbook.save(filename)

    def showHelp(self):
        help_message = "Help content explaining the usage of the application..."
        QtWidgets.QMessageBox.information(self, 'Help', help_message)

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    ex = XMLToXLSXConverter()
    ex.show()
    sys.exit(app.exec_())
