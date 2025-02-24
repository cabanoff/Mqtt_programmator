import sys
from PyQt6.QtWidgets import QApplication
from controller import MainApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_app = MainApp()
    main_app.run()
    sys.exit(app.exec())