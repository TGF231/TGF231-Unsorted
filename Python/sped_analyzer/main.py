import sys
from PyQt6.QtWidgets import QApplication
from view import SpedView
from control import SpedController

if __name__ == "__main__":
    app = QApplication(sys.argv)
    view = SpedView()
    controller = SpedController(view)
    view.show()
    sys.exit(app.exec())
