"""
conver Qt designer .ui file into .py file
pyuic6 -x design.ui -o design.py

pip install pyinstaller

add icon
pip install pyside6
pyside6-rcc -o resources.py resources.qrc

make exe
pyinstaller --name=some_name --onefile --windowed main.py
or
pyinstaller USHOPDprogrammer.spec

save dependencies
pip freeze > requirements.txt
pip install - r requirements.txt
"""

import sys
from PyQt6.QtWidgets import QApplication
from controller import MainApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_app = MainApp()
    main_app.run()
    sys.exit(app.exec())

