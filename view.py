from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import pyqtSignal, QSettings
from json_highlighter import JsonHighlighter

class MainWindow(QtWidgets.QMainWindow):
    openbinFileSignal = pyqtSignal()
    openiniFileSignal = pyqtSignal()
    selectFolderSignal = pyqtSignal()
    splitFileSignal = pyqtSignal()
    uploadFilesSignal = pyqtSignal()
    connectSignal = pyqtSignal()
    disconnectSignal = pyqtSignal()
    publishSignal = pyqtSignal()
    previewSignal = pyqtSignal()

    testSignal = pyqtSignal()
    

    def __init__(self):
        super().__init__()
        uic.loadUi("design.ui", self)

        # Persistent settings
        self.settings = QSettings("MyApp", "MQTT send")

        # Connect buttons to signals
        self.openbinFileB.clicked.connect(self.openbinFileSignal.emit)
        self.openiniFileB.clicked.connect(self.openiniFileSignal.emit)
        self.setSplitB.clicked.connect(self.selectFolderSignal.emit)
        self.splitB.clicked.connect(self.splitFileSignal.emit)
        self.uploadB.clicked.connect(self.uploadFilesSignal.emit)  # Upload Button
        self.connectB.clicked.connect(self.connectSignal.emit)     # Connect Button
        self.disconnectB.clicked.connect(self.disconnectSignal.emit)
        self.publishB.clicked.connect(self.publishSignal.emit)  # Publish Button
        self.previewB.clicked.connect(self.previewSignal.emit)
       
        self.testB.clicked.connect(self.testSignal.emit)

        # Setup serverList ComboBox
        self.serverList.addItems(["local","wqtt"])  

        # Setup filename ComboBox
        self.filenameList.addItems(["CONFVARZ","MQTT"])

        # Setup commandList ComboBox
        self.commandList.addItems(["run","upg","rw","rwa"])  

        # Set the range for QSpinBox (0 to 10000) for version input
        # self.versionBox.setRange(0, 10000)
        self.versionBox.setValue(0)  # Default version set to 0

        self.highlighter = JsonHighlighter(self.viewPublishing.document())



    def get_selected_server(self):
        """Returns the selected server from the combo box."""
        return self.serverList.currentText()
    
    def get_selected_command(self):
        """Returns the selected command from the combo box."""
        return self.commandList.currentText()
    
    def get_selected_filename(self):
        """Returns the selected command from the combo box."""
        return self.filenameList.currentText()

    def get_bin_file_path(self):
        return self.findbinFileL.text().strip()
    
    def get_ini_file_path(self):
        return self.findiniFileL.text().strip()


    def get_dest_folder(self):
        return self.setSplitL.text().strip()

    def set_bin_file_path(self, path):
        self.findbinFileL.setText(path)

    def set_ini_file_path(self, path):
        self.findiniFileL.setText(path)

    def set_dest_folder(self, path):
        self.setSplitL.setText(path)

    def show_message(self, title, text, error=False):
        msg = QMessageBox.critical if error else QMessageBox.information
        msg(self, title, text)

    def get_version(self):
        """Get the version entered by the user."""
        return self.versionBox.value()
    
    def get_pak_number(self):
        """Get the pak_number entered by the user."""
        return self.PAK_number.value()
    
    def get_options(self):
        """Get optoions for command publishing"""
        self.options = []
        if self.checkRESET.isChecked():
            self.options.append("RESET")
        if self.checkFILE.isChecked():
            self.options.append("FILE")
        if self.checkRAM.isChecked():
            self.options.append("RAM")
        if self.checkFLASH.isChecked():
            self.options.append("FLASH")
        if self.checkREPORT.isChecked():
            self.options.append("REPORT")
        return self.options
    
    def update_message_window(self, message):
        """Update the QTextBrowser with the message."""
        # viewPublishing is a QTextBrowser widget
        # higlighted text in json stile
        self.viewPublishing.setPlainText(message)  
        self.highlighter.setDocument(self.viewPublishing.document())
        # Attach highlighter to the current document and highlight
        self.highlighter.highlight()

    def update_chunks_number(self, number):
        self.ChunkNumLable.setText(str(number))  # ChunkNumLable is a QLable widget

    def update_pub_topic_name(self, topic):
        """Update the QTextBrowser with the message."""
        self.pubTopicLable.setText(f"Pub Topic: {topic}")  # pubTopicLable is a QLable widget

    def update_sub_topic_name(self,topic):
        self.subTopicLable.setText(f"Sub Topic: {topic}")
