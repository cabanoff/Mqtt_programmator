import os
import paho.mqtt.client as mqtt
from PyQt6.QtCore import QObject, pyqtSignal
import settings  
import logging
import datetime
import re

logger = logging.getLogger('my_logger')


class MQTTClient(QObject):

    # Define new signals for connection events
    connection_status = pyqtSignal(bool, str)  # (success, message)
    disconnection_status = pyqtSignal(str)     # (message)
    message_received = pyqtSignal(str,bytes)
    log_received = pyqtSignal(str)

    topic_to_subscribe = ""

    def __init__(self):
        super().__init__()  # Initialize QObject
        """
        Initialize the uploader with server and software version.
        """
        self.connected = False
        self.connection_error = None

        self.client = mqtt.Client(
            client_id="python_client",
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            protocol=mqtt.MQTTv311,
            transport="tcp"
        )

        self.keepalive = 60

        self.server = "localhost"



        # Set up MQTT client callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_log = self._on_log

        # Enable verbose logging
        self.client.enable_logger()

        self.class_id = id(self)
        logger.debug(f"🍔 Initialized: Class ID = {self.class_id}")

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        """Callback when the client connects to the broker."""
        if reason_code.is_failure:
            self.connected = False
            self.connection_error = f"Подключение неудачное, причина: {reason_code}"
            msg = f"Подключение неудачное, причина: {reason_code}"
            self.connection_status.emit(False, msg)
            logger.debug(msg)
        else:
            msg = f"Подключен к серверу {self.server}"
            self.connected = True
            self.connection_error = None
            self.connection_status.emit(True, msg)
            logger.info(msg)
            if self.topic_to_subscribe:
                self.client.subscribe(self.topic_to_subscribe,qos=1)
                logger.info(f"✅ Subscribed to {self.topic_to_subscribe}")

    
    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        """Callback when the client disconnects from the broker."""
        self.connected = False
        msg = f"Отключение от сервера {self.server}. Причина: {reason_code}"
        self.disconnection_status.emit(msg)
        logger.info(f"✅ {msg}")

    def _on_message(self, client, userdata, message):
        """Handle incoming messages and emit signal"""
        self.message_received.emit(message.topic, message.payload)

    def _on_log(self,client,userdata,level,buf):
        """Capture Paho MQTT internal logs"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_received.emit(f"{timestamp}:{buf}")
        

    
    def connect(self,server = "local", 
                username = "", password = "", port = 1883):

        self.server = "localhost" if server == "local" else server
        
        """
        Establish connection to MQTT broker.
        """

        self.client.username_pw_set(username=username, password=password)
        self.client.connect(host=self.server, port=port, keepalive=self.keepalive)

        self.client.loop_start()
    
    def subscribe(self,topic_name):
        self.topic_to_subscribe = topic_name

    def upload_files(self, folder_path,version):
        """
        Uploads all .bin files from a given folder to the MQTT broker.
        """
        if not os.path.isdir(folder_path):
            raise FileNotFoundError(f"Каталог '{folder_path}' не найден")

        for file_name in os.listdir(folder_path):
            if file_name.endswith(".bin"):
                file_path = os.path.join(folder_path, file_name)
                topic_name = os.path.splitext(file_name)[0]

                try:
                    with open(file_path, "rb") as file:
                        binary_data = file.read()
                except FileNotFoundError:
                    logger.debug(f"⚠️File {file_path} not found.")
                    continue

                if binary_data:
                    topic = f"UPGRADE/VER{version}/{topic_name}"
                    self.client.publish(topic, binary_data, qos=1, retain=True)
                else:
                    logger.debug(f"Skipping {file_name}, empty file.")

        logger.info("✅All files uploaded successfully.")
    
    def upload_file(self, input_file, chunk_number, version,
                    chunk_size=4 * 1024,output_prefix="chunk"):
        """Splits a file into chunks and stores them in the 'Split' folder."""
        if not os.path.isfile(input_file):
            raise FileNotFoundError(f"Не найден файл: {input_file}")

        _chunk_number = 0
        _version = 0
        chunks = []
        
        pattern = rb"sig#_(\d+)_#gis"  # Binary regex pattern
        try:
            with open(input_file, "rb") as infile:
                content = infile.read()

            #check version number
            match = re.search(pattern, content)
            if match:
                version_str = match.group(1).decode()  # Extract and decode the number
                _version = int(version_str)
            if _version != version:
                raise RuntimeError(f"Версии {os.path.basename(input_file)} не совпадают")
            
            #check chunks number
            total_size = len(content)
            for i in range(0, total_size, chunk_size):
                chunk = content[i:i + chunk_size]
                # Pad last chunk if smaller than chunk size
                if len(chunk) < chunk_size:
                    chunk += os.urandom(chunk_size - len(chunk))
                chunks.append(chunk)
                _chunk_number += 1
            if _chunk_number != chunk_number:
                raise RuntimeError(f"{os.path.basename(input_file)}"
                               f"не может быть разбит на {chunk_number} частей")
            #upload chunks
            for number, chunk in enumerate(chunks):
                topic = f"UPGRADE/VER{version}/{output_prefix}{number:03d}"
                self.client.publish(topic, chunk, qos=1, retain=True)

            logger.info("✅All files uploaded successfully.")

        except Exception as e:
            raise RuntimeError(f"Ошибка чтения файла {input_file} :{e}")     
       
        


    def disconnect(self):
        """
        Disconnect from the MQTT broker.
        """
        self.client.loop_stop()
        self.client.disconnect()

    def publish_message(self, topic, message):
        """Publishes a message to the given topic."""
        if not self.connected:
            raise ConnectionError("Нет подключения к MQTT серверу.")
        self.client.publish(topic, message, qos=1, retain=False)

    def is_connected(self):
        return self.client.is_connected()
    
    def get_server(self):
        return self.server
    
    def get_pak_num(self):
        match = re.search(r'_(\d+)/', self.topic_to_subscribe) 
        if not match:
           return 0
        return int(match.group(1))

    def __del__(self):
        logger.debug(f"❌ Deleted: Class ID = {id(self)}")
  


    


    