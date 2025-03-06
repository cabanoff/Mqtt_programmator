import os
from PyQt6.QtWidgets import QFileDialog
from file_splitter import FileSplitter
from mqtt_client import MQTTClient
from make_json_message import MakeJSONMessage
from view import MainWindow
import settings  
import logging

logger = logging.getLogger('my_logger')

class MainApp:
    def __init__(self):
        self.view = MainWindow()
        self.splitter = FileSplitter()
        self.json_maker = MakeJSONMessage()
        self.chunk_count = 0
        self.version = 0

        # Connect UI signals to methods
        self.view.openbinFileSignal.connect(self.open_bin_file_dialog)
        self.view.selectFolderSignal.connect(self.select_destination_folder)
        self.view.openiniFileSignal.connect(self.open_ini_file_dialog)
        self.view.openMQTTFileSignal.connect(self.open_mqtt_file_dialog)
        self.view.splitFileSignal.connect(self.split_file)
        self.view.connectSignal.connect(self.connect_to_server)
        self.view.disconnectSignal.connect(self.disconnect_from_server)
        self.view.uploadFilesSignal.connect(self.upload_files)
        self.view.publishSignal.connect(self.publish_message)  # Publish Button
        self.view.previewSignal.connect(self.preview_message)  # Preview Button

        self.view.selectCommand.connect(self.comand_changed)

        self.my_mqtt_client = MQTTClient()
        self.my_mqtt_client.connection_status.connect(self.handle_connection_update)
        self.my_mqtt_client.disconnection_status.connect(self.handle_disconnection)
        self.my_mqtt_client.message_received.connect(self.handle_in_message)
        self.my_mqtt_client.log_received.connect(self.handle_log_message)

        # Initially disable the cypher button

        self.update_connect_status(False)

        self.view.splitB.setEnabled(False)
        self.view.setSplitB.setEnabled(False)
        self.view.setSplitL.setEnabled(False)



    def open_bin_file_dialog(self):
        """Opens a file dialog and updates the view."""
        last_folder = self.view.settings.value("last_bin_folder", 
                                               os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Open bin File", 
                                                   last_folder, 
                                                   "BIN Files (*.bin);;All Files (*)")
        
        if file_path:
            self.view.set_bin_file_path(file_path)
            self.view.settings.setValue("last_bin_folder", os.path.dirname(file_path))
            logger.info(f"File found - {file_path}")

            self.chunk_count, self.version = self.splitter.check_bin_file(file_path)
            if self.chunk_count and self.version:
                self.view.update_chunks_number(self.chunk_count)
                self.view.update_version(self.version)
                self.view.show_message("Success", 
                                   f"{os.path.basename(file_path)} \n"
                                   f"содержит {self.version} версию ПО \n"
                                   f"разбит на: {self.chunk_count} частей")


    def open_ini_file_dialog(self):
        """Opens an .ini file dialog and updates the view."""
        logger.info("Ini file dialog is opened")
        last_folder = self.view.settings.value("last_ini_folder", 
                                               os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Open INI File", 
                                                   last_folder,"INI Files (*.ini)")
        
        if file_path:
            self.view.set_ini_file_path(file_path)
            self.view.settings.setValue("last_ini_folder", os.path.dirname(file_path))

    def open_mqtt_file_dialog(self):
        """Find file with mqtt settings in json format"""
        last_folder = self.view.settings.value("last_mqtt_folder", 
                                               os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Open MQTT file", 
                                                   last_folder,"INI Files (*.ini)")
        
        if file_path:
            self.view.set_mqtt_file_path(file_path)
            self.view.settings.setValue("last_mqtt_folder", 
                                        os.path.dirname(file_path))
        
        self.get_mqtt_from_file(file_path)
        
    
    def get_mqtt_from_file(self,file_path,show_mess = True ):
        mqtt_parameters = self.json_maker.read_settings_from_mqtt(file_path)
        valid,self.server,self.port,self.username,self.password = mqtt_parameters

        if not valid:
            self.view.show_message("Error",
                                   f"Файл с настройками MQTT сервера не найден.")
        elif not self.port or not self.server:
            self.view.show_message("Error",
                                   f"В файле с настройками MQTT"
                                   f" сервера нет необходимых параметров.")

        elif show_mess:
            message = (
            "Настройки MQTT сервера:\n"
            f"Server   - {self.server}\n"
            f"Port     - {self.port}\n"
            f"Username - {self.username}\n"
            f"Password - {self.password}"
            )
            self.view.show_message("Success", message)

    def select_destination_folder(self):
        """Opens a folder selection dialog and updates the view."""
        last_folder = self.view.settings.value("dest_folder", os.path.expanduser("~"))
        dest_folder = QFileDialog.getExistingDirectory(
            self.view, 
            "Выберите катоалог для хранения разбивки прошивки УСХОПД", 
            last_folder
        )

        if dest_folder:
            self.view.set_dest_folder(dest_folder)
            self.view.settings.setValue("dest_folder", dest_folder)

    def split_file(self):
        """Splits the selected file into chunks."""
        file_path = self.view.get_bin_file_path()
        dest_folder = self.view.get_dest_folder()

        if not file_path or not dest_folder:
            self.view.show_message("Warning", 
                                   f"Выберите .bin файл и каталог" 
                                   f"для хранения разбивки", 
                                   error=True
            )
            return

        try:
            split_folder,self.chunk_count,self.version = self.splitter.split_file(
                file_path, 
                dest_folder)
            self.view.update_chunks_number(self.chunk_count)
            self.view.update_version(self.version)
            self.view.show_message("Success", 
                                   f"Файл разбит на {self.chunk_count} частей!\n"
                                   f"Сохранено в: {split_folder}"
            )

        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
    
    def handle_connection_update(self, success, message):
        """Handle connection status updates"""
        if success:
            self.view.show_message("Success", message)
            self.update_connect_status(True)
        else:
            self.view.show_message("Error", message, error=True)
            self.update_connect_status(False)

    def handle_disconnection(self, message):
        """Handle disconnection events"""
        #self.view.show_message("Info", message)
        logger.debug(message)
        self.update_connect_status(False)
       

    def handle_in_message(self, topic, payload):
        message = str(payload,encoding='utf-8')
        self.view.update_message_window(message,type="sub")
        #print(f"📩 From topic {topic}")
        #print(message)

    def handle_log_message(self, message):
        self.view.update_message_window(message,type="log")

    def connect_to_server(self):
        """Connect to the MQTT server based on the selected option."""
        if self.my_mqtt_client.is_connected():
            self.view.show_message("Info", "Уже подключен")
            return
        
        try:
            # Connect MQTT client signals
            if self.view.get_selected_server() == "local":
                self.my_mqtt_client.connect(server = "local",
                                            username="",
                                            password="",
                                            port=1883)
            else:
                input_file = self.view.get_mqtt_file_path()
                self.get_mqtt_from_file(input_file,show_mess = False)
                self.my_mqtt_client.connect(server = self.server,
                                            username=self.username,
                                            password=self.password,
                                            port=self.port)
            
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
           
        pak_number = self.view.get_pak_number()
        topic = f"PAK_{pak_number}/OUT/REPORT"
        self.my_mqtt_client.subscribe(topic)
        self.view.update_sub_topic_name(topic)

    def disconnect_from_server(self):
        """Disconnect from the MQTT server."""
        if not self.my_mqtt_client.is_connected():
            self.view.show_message("Info", "Нет подключения к MQTT серверу.")
            return

        try:
            self.my_mqtt_client.disconnect()
            self.view.show_message("Success", "Отключение от MQTT сервера") 
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)


    def upload_files(self):
        """Uploads the split files to the connected MQTT server."""
        if not self.my_mqtt_client.is_connected():
            self.view.show_message("Error", 
                                   "Необходимо подключиться к MQTT серверу.", 
                                   error=True)
            return

        dest_folder = self.view.get_dest_folder()
        split_folder = os.path.join(dest_folder, "Split")
        version = self.view.get_version()  # Get version from QSpinBox

        if not os.path.exists(split_folder):
            self.view.show_message("Error", 
                                   "Split folder does not exist. \
                                    Please split a file first.", 
                                   error=True)
            return

        try:
            #self.my_mqtt_client.upload_files(split_folder,version)
            self.my_mqtt_client.upload_file(self.view.get_bin_file_path(),
                                            self.chunk_count,
                                            self.version)
            self.view.show_message("Success", "Все части bin файла успешно загружены на MQTT сервер")
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)

    def publish_message(self):
        """Publishes a message to a topic based on pak_number."""
        valid, topic, message = self.preview_message()
        if valid:
            try:
                # Using publish_message method from MQTTClient
                self.my_mqtt_client.publish_message(topic, message)  
                self.view.show_message("Success", f"Сообщение отправлено на {topic}.")
            except Exception as e:
                self.view.show_message("Error", 
                                    f"Во время отправки сообщения произошла ошибка: {str(e)}",
                                    error=True)
            
    def preview_message(self):
        """Prepare and show the message in QTextBrowser before publishing."""
        pak_number = self.view.get_pak_number()
        topic = f"PAK_{pak_number}/IN/COMMAND"
        self.view.update_pub_topic_name(topic)
        # Display the message in the QTextBrowser before publishing
        valid,message = self.json_maker.make_command(
                                command = self.view.get_selected_command(),
                                version = self.view.get_version(),
                                options = self.view.get_options(),
                                chunks = self.chunk_count,
                                filename = self.view.get_selected_filename()+".INI",
                                input_file = self.view.get_ini_file_path()
                        )                                             
        self.view.update_message_window(message,type="pub")
        return valid, topic, message

    def comand_changed(self):
        command = self.view.get_selected_command()
        if command == "run" or command == "upg":
            self.view.checkFILE.setEnabled(False)
            self.view.checkRAM.setEnabled(False)
            self.view.checkFLASH.setEnabled(False)
        else :
            self.view.checkFILE.setEnabled(True)
            self.view.checkRAM.setEnabled(True)
            self.view.checkFLASH.setEnabled(True)

    def update_connect_status(self, status:bool,message = None):
        name = self.my_mqtt_client.get_server()
        dev_num = self.my_mqtt_client.get_pak_num()
        if status:
            self.view.publishB.setEnabled(True)
            self.view.PAK_number.setEnabled(False)
            self.view.update_statusbar(f"{name}: подключен","server")
            self.view.disconnectB.setEnabled(True)
            self.view.connectB.setEnabled(False)
            try:
                if message["CON"] == "ok":
                    self.view.update_statusbar(f"ПАК-{dev_num}: подключен","device")
                elif message["CON"] == "disconnect":
                    self.view.update_statusbar(f"ПАК-{dev_num}: не подключен","device")
            except:
                self.view.update_statusbar(f"ПАК-{dev_num}: неизвестно","device")

            if self.version and self.chunk_count:
                self.view.uploadB.setEnabled(True)
            
        else:
            self.view.publishB.setEnabled(False)
            self.view.uploadB.setEnabled(False)
            self.view.PAK_number.setEnabled(True)
            self.view.update_statusbar(f"{name}: не подключен","server")
            self.view.update_statusbar(f"ПАК-{dev_num}: неизвестно","device")
            self.view.disconnectB.setEnabled(False)
            self.view.connectB.setEnabled(True)



    def run(self):
        self.view.show()
