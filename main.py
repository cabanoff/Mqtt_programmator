"""
conver Qt designer .ui file into .py file
pyuic6 -x design.ui -o design.py

pip install pyinstaller

pyinstaller --name=some_name --onefile --windowed main.py
"""

import sys
from PyQt6.QtWidgets import QApplication
from controller import MainApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_app = MainApp()
    main_app.run()
    sys.exit(app.exec())

