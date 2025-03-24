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
    monitor_topic_end = "/OUT/MONITOR"
    status_topic_end = "/OUT/STATUS"
    report_topic_end = "/OUT/REPORT"

    def __init__(self):
        self.view = MainWindow()
        self.splitter = FileSplitter()
        self.json_maker = MakeJSONMessage()


        # Connect UI signals to methods
        self.view.openbinFileSignal.connect(self.open_bin_file_dialog)
        #self.view.selectFolderSignal.connect(self.select_destination_folder)
        self.view.openiniFileSignal.connect(self.open_ini_file_dialog)
        self.view.openMQTTFileSignal.connect(self.open_mqtt_file_dialog)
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
        self.my_mqtt_client.monitor_received.connect(self.handle_monitor_message)

        self.my_mqtt_client.set_monitor_topic_end(self.monitor_topic_end)

        # Initially disable the cypher button

        self.update_connect_status()

        self.view.update_progressbar(0, "Ход загрузки")

        # self.view.splitB.setEnabled(False)
        # self.view.setSplitB.setEnabled(False)
        # self.view.setSplitL.setEnabled(False)

        self.comand_changed()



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
            try:
                self.splitter.check_bin_file(file_path)
            except Exception as e:
                logger.error(f"Error in self.splitter.check_bin_file(): {e}")

            # self.update_connect_status()
            self.update_bin_file_status(file_path)

    def update_bin_file_status(self,file_path):
        if self.splitter.is_valid():
            self.view.update_chunks_number(self.splitter.get_chunks_number())
            self.view.update_version(self.splitter.get_version())
            self.view.show_message("Success", 
                f"{os.path.basename(file_path)} \n"
                f"содержит {self.splitter.get_version()} версию ПО \n"
                f"разбит на: {self.splitter.get_chunks_number()} частей")
            self.handle_monitor_message("init")
            self.view.uploadB.setEnabled(self.my_mqtt_client.is_connected())
        else:
            self.view.update_chunks_number(0)
            self.view.update_version(0)
            self.view.show_message("Warning", 
                f"{os.path.basename(file_path)} \n"
                f"не подходит для удалённой прошивки \n"
                f"УСХОПД ",
                error=True)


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
        valid,self.server,self.port,self.username,self.password,encryption = mqtt_parameters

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
            f"Username - {self.username if not encryption else "*****"}\n"
            f"Password - {self.password if not encryption else "*****"}"
            )
            self.view.show_message("Success", message)


    def handle_connection_update(self, success, message):
        """Handle connection status updates"""
        self.update_connect_status()
        if success:
            self.view.show_message("Success", message)
        else:
            self.view.show_message("Error", message, error=True)

    def handle_disconnection(self, message):
        """Handle disconnection events"""
        #self.view.show_message("Info", message)
        logger.debug(message)
        self.update_connect_status()

    def handle_in_message(self, topic, message):
        self.view.update_message_window(message,type="sub")
        if topic == self.status_topic:
            logger.debug(f"📩 From topic {topic} message {message.split(':')[0]}")
            self.update_connect_status(message.split(':')[0])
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
        self.report_topic = f"PAK_{pak_number}{self.report_topic_end}"
        self.status_topic = f"PAK_{pak_number}{self.status_topic_end}"
        self.monitor_topic = f"PAK_{pak_number}{self.monitor_topic_end}"
        self.my_mqtt_client.subscribe([self.report_topic,
                                       self.status_topic,
                                       self.monitor_topic])
        self.view.update_sub_topic_name(self.report_topic)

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

        try:
            #self.my_mqtt_client.upload_files(split_folder,version)
            self.my_mqtt_client.upload_file(self.splitter.get_chunks(),
                                            self.splitter.get_version())
            self.view.show_message("Success", "Все части bin файла успешно"
                                    "загружены на MQTT сервер")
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
                self.handle_monitor_message("start")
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
                                version = self.splitter.get_version(),
                                options = self.view.get_options(),
                                chunks = self.splitter.get_chunks_number(),
                                filename = self.view.get_selected_filename()+".INI",
                                input_file = self.view.get_ini_file_path()
                        )                                             
        self.view.update_message_window(message,type="pub")
        return valid, topic, message

    def comand_changed(self):
        command = self.view.get_selected_command()
        if command == "upg":
            self.view.checkFILE.setEnabled(False)
            self.view.checkRAM.setEnabled(False)
            self.view.checkFLASH.setEnabled(False)
            self.view.checkREPORT.setEnabled(True)
            self.view.checkDEVICE.setEnabled(False)
        elif command == "run":
            self.view.checkFILE.setEnabled(False)
            self.view.checkRAM.setEnabled(False)
            self.view.checkFLASH.setEnabled(False)
            self.view.checkREPORT.setEnabled(False)
            self.view.checkDEVICE.setEnabled(True)
        else :
            self.view.checkFILE.setEnabled(True)
            self.view.checkRAM.setEnabled(True)
            self.view.checkFLASH.setEnabled(True)
            self.view.checkREPORT.setEnabled(True)
            self.view.checkDEVICE.setEnabled(False)
            

    def update_connect_status(self, message = None):
        name = self.my_mqtt_client.get_server()
        dev_num = self.view.get_pak_number()
        status = self.my_mqtt_client.is_connected()
        if status:
            self.view.publishB.setEnabled(True)
            self.view.PAK_number.setEnabled(False)
            self.view.update_statusbar(f"{name}: подключен","server","green")
            self.view.disconnectB.setEnabled(True)
            self.view.connectB.setEnabled(False)
            self.view.uploadB.setEnabled(self.splitter.is_valid())
            if message == "online":
                self.view.update_statusbar(f"ПАК-{dev_num}: подключен",
                                           "device","green")
            elif message == "offline":
                self.view.update_statusbar(f"ПАК-{dev_num}: не подключен",
                                           "device","red")  
            else:
                self.view.update_statusbar(f"ПАК-{dev_num}: неизвестно",
                                           "device","gray")
            
        else:
            self.view.publishB.setEnabled(False)
            self.view.uploadB.setEnabled(False)
            self.view.PAK_number.setEnabled(True)
            self.view.update_statusbar(f"{name}: не подключен","server","red")
            self.view.update_statusbar(f"ПАК-{dev_num}: неизвестно","device","gray")
            self.view.disconnectB.setEnabled(False)
            self.view.connectB.setEnabled(True)

    def handle_monitor_message(self, message = "init"):
        words = message.split()
        if words[0] == "init":
            self.view.update_progressbar(0, "Ход загрузки")
        elif words[0] == "start":
            self.view.update_progressbar(0, "Ожидание ответа от УСХОПД")
        elif words[0] == "upg":
            self.view.update_progressbar(0, "Ход загрузки")
        elif len(words) > 1 and words[1].isdigit():
            overall = self.splitter.get_chunks_number()
            if overall == 0 or overall < int(words[1]):
                self.view.update_progressbar(0, "Ошибка загрузки")
            elif overall - 1 == int(words[1]):
                self.view.update_progressbar(100, "ПО Загружено")
            else:
                self.view.update_progressbar(int(100 * int(words[1]) / overall),
                                             "Ход загрузки")
        
       
            


    def run(self):
        self.view.show()
