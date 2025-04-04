# Main.py
import sys
from PySide6.QtWidgets import QApplication
from Interface.Interface import SPEDInterface
from Workers.MainWorker import AsyncFileLoader, AsyncUIBuilder
from Processors.MainProcessor import SPEDProcessor

from PySide6.QtCore import QThread

class SPEDAssistant:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.window = SPEDInterface()
        # Variáveis para gerenciar threads
        self.loader_thread = QThread()
        self.builder_thread = QThread()

        # Conectar métodos da interface aos callbacks dos workers
        # Você pode adicionar métodos à classe SPEDInterface para receber esses sinais

    def run(self):
        self.window.show()
        sys.exit(self.app.exec())

if __name__ == "__main__":
    assistant = SPEDAssistant()
    assistant.run()
