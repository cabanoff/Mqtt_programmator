#ui from PyQt6 import QtWidgets, uic
from PyQt6 import QtWidgets #py
import resources
from PyQt6.QtCore import QTimer, QTime

from PyQt6.QtWidgets import QMessageBox,QLabel
from PyQt6.QtCore import pyqtSignal, QSettings
from json_highlighter import JsonHighlighter, TimestampJsonHighlighter
import design  # Import the generated design.py file

#ui  class MainWindow(QtWidgets.QMainWindow):
class MainWindow(QtWidgets.QMainWindow, design.Ui_MainWindow):
    openbinFileSignal = pyqtSignal()
    openiniFileSignal = pyqtSignal()
    openMQTTFileSignal = pyqtSignal()
    #selectFolderSignal = pyqtSignal()
    #splitFileSignal = pyqtSignal()
    uploadFilesSignal = pyqtSignal()
    connectSignal = pyqtSignal()
    disconnectSignal = pyqtSignal()
    publishSignal = pyqtSignal()
    previewSignal = pyqtSignal()
    selectCommand = pyqtSignal()
 


    def __init__(self):
        super().__init__()
        #ui uic.loadUi("design.ui", self)
        self.setupUi(self)  #py

        # Persistent settings
        self.settings = QSettings("MyApp", "MQTT send")

        # Connect buttons to signals
        self.openbinFileB.clicked.connect(self.openbinFileSignal.emit)
        self.openiniFileB.clicked.connect(self.openiniFileSignal.emit)
        self.openMQTTFileB.clicked.connect(self.openMQTTFileSignal.emit)
        #self.setSplitB.clicked.connect(self.selectFolderSignal.emit)
        #self.splitB.clicked.connect(self.splitFileSignal.emit)
        self.uploadB.clicked.connect(self.uploadFilesSignal.emit)  # Upload Button
        self.connectB.clicked.connect(self.connectSignal.emit)     # Connect Button
        self.disconnectB.clicked.connect(self.disconnectSignal.emit)
        self.publishB.clicked.connect(self.publishSignal.emit)  # Publish Button
        self.previewB.clicked.connect(self.previewSignal.emit)
        self.commandList.currentIndexChanged.connect(self.selectCommand.emit)

        # Setup serverList ComboBox
        self.serverList.addItems(["local","remote"])  

        # Setup filename ComboBox
        self.filenameList.addItems(["CONFVARZ","MQTT"])

        # Setup commandList ComboBox
        self.commandList.addItems(["run","upg","rw","rwa"])  


        # Set the range for QSpinBox (0 to 10000) for version input
        # self.versionBox.setRange(0, 10000)
        self.versionBox.setValue(0)  # Default version set to 0
        self.versionBox.setEnabled(False)  # Default version set to 0

        self.pub_highlighter = JsonHighlighter(self.viewPublishing.document())
        self.sub_highlighter = TimestampJsonHighlighter(self.viewSubscription.document())

        # Create labels for left-aligned messages
        self.serverLabel = QLabel()
        self.serverColorL = QLabel()
        self.PAKLabel = QLabel()
        self.PAKColorL = QLabel()

        # Create a label for the right-aligned time
        self.timeLable = QLabel()

        # Apply gray font color to all labels
        for label in (self.serverLabel,
                      self.serverColorL,
                      self.PAKLabel,
                      self.PAKColorL,
                      self.timeLable):
            label.setStyleSheet("color: gray;")  # Set font color to gray
        
        # Add labels to status bar
        self.connectStatBar.addWidget(self.serverLabel)  # Leftmost
        self.connectStatBar.addWidget(self.serverColorL)
        self.connectStatBar.addWidget(self.PAKLabel)  # Right of first
        self.connectStatBar.addWidget(self.PAKColorL)
        self.connectStatBar.addPermanentWidget(self.timeLable)  # Right-aligned

        self.loadProgressBar.setMaximum(100)
        self.loadProgressBar.setMinimum(0)
       
         # Create a QTimer to update the time every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)  # 1000 ms = 1 second
        # Initial update
        self.update_time()



    def update_time(self):
        """Updates the time in the status bar."""
        current_time = QTime.currentTime().toString("hh:mm:ss")
        self.timeLable.setText(current_time)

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
    
    def get_mqtt_file_path(self):
        return self.findMQTTFileL.text().strip()


    """ 
    def get_dest_folder(self):
        return self.setSplitL.text().strip()
    """

    def set_bin_file_path(self, path):
        self.findbinFileL.setText(path)

    def set_ini_file_path(self, path):
        self.findiniFileL.setText(path)

    def set_mqtt_file_path(self, path):
        self.findMQTTFileL.setText(path)

    """  
    def set_dest_folder(self, path):
        self.setSplitL.setText(path) 
    """

    def show_message(self, title, text, error=False):
        msg = QMessageBox.critical if error else QMessageBox.information
        msg(self, title, text)

    """ def get_version(self):
        #Get the version entered by the user.
        return self.versionBox.value() """
    
    def get_pak_number(self):
        """Get the pak_number entered by the user."""
        return self.PAK_number.value()
    
    def get_options(self):
        """Get optoions for command publishing"""
        self.options = []
        if self.checkRESET.isChecked() and self.checkRESET.isEnabled():
            self.options.append("RESET")
        if self.checkFILE.isChecked() and self.checkFILE.isEnabled():
            self.options.append("FILE")
        if self.checkRAM.isChecked() and self.checkRAM.isEnabled():
            self.options.append("RAM")
        if self.checkFLASH.isChecked() and self.checkFLASH.isEnabled():
            self.options.append("FLASH")
        if self.checkREPORT.isChecked() and self.checkREPORT.isEnabled():
            self.options.append("REPORT")
        if self.checkVERSION.isChecked() and self.checkVERSION.isEnabled():
            self.options.append("VERSION")
        if self.checkDEVICE.isChecked() and self.checkDEVICE.isEnabled():
            self.options.append("DEVICE")
        return self.options
    
    def update_message_window(self, message, type="pub"):
        """Update the QTextBrowser with the message."""
        # type ["pub","sub","log"]
        if type == "pub":
            self.viewPublishing.setPlainText(message)
        elif type == "sub":
            current_time = QTime.currentTime().toString("hh:mm:ss")
            self.viewSubscription.append(f"{current_time}:{message}")
        else:
            self.viewLogs.append(message)


    def update_chunks_number(self, number):
        self.ChunkNumLable.setText(str(number))  # ChunkNumLable is a QLable widget

    def update_version(self, version):
        self.versionBox.setValue(version)

    def update_pub_topic_name(self, topic):
        """Update the QTextBrowser with the message."""
        self.pubTopicLable.setText(f"🚀 Pub Topic: {topic}")  # pubTopicLable is a QLable widget

    def update_sub_topic_name(self,topic):
        self.subTopicLable.setText(f"📩 Sub Topic: {topic}")

    def update_statusbar(self, message, type, color = "gray"):
        if type == "server":
            self.serverLabel.setText(message)
            if color == "red":
                self.serverColorL.setText("🟠") #👿🟠 ⛔
            elif color == "green":
                self.serverColorL.setText("🟢") # 👬 🟢 🚀
            else: 
                self.serverColorL.setText("⚪") # 💤 ⚪
        if type == "device":
            self.PAKLabel.setText(message)
            if color == "red":
                self.PAKColorL.setText("🟠")
            elif color == "green":
                self.PAKColorL.setText("🟢")
            else: 
                self.PAKColorL.setText("⚪")

    def update_progressbar(self, value, status):
        self.loadProgressL.setText(status)
        self.loadProgressBar.setValue(value)
        
