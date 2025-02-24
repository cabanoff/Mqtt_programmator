from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import pyqtSignal, QSettings

class MainWindow(QtWidgets.QMainWindow):
    openFileSignal = pyqtSignal()
    selectFolderSignal = pyqtSignal()
    splitFileSignal = pyqtSignal()
    uploadFilesSignal = pyqtSignal()
    connectSignal = pyqtSignal()
    disconnectSignal = pyqtSignal()

    def __init__(self):
        super().__init__()
        uic.loadUi("design.ui", self)

        # Persistent settings
        self.settings = QSettings("MyApp", "MQTT send")

        # Connect buttons to signals
        self.openFileB.clicked.connect(self.openFileSignal.emit)
        self.setSplitB.clicked.connect(self.selectFolderSignal.emit)
        self.splitB.clicked.connect(self.splitFileSignal.emit)
        self.uploadB.clicked.connect(self.uploadFilesSignal.emit)  # Upload Button
        self.connectB.clicked.connect(self.connectSignal.emit)
        self.disconnectB.clicked.connect(self.disconnectSignal.emit)

        # Setup serverList ComboBox
        self.serverList.addItems(["wqtt", "local"])  # Default options

    def get_selected_server(self):
        """Returns the selected server from the combo box."""
        return self.serverList.currentText()

    def get_file_path(self):
        return self.findFileL.text().strip()

    def get_dest_folder(self):
        return self.setSplitL.text().strip()

    def set_file_path(self, path):
        self.findFileL.setText(path)

    def set_dest_folder(self, path):
        self.setSplitL.setText(path)

    def show_message(self, title, text, error=False):
        msg = QMessageBox.critical if error else QMessageBox.information
        msg(self, title, text)

