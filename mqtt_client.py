import os
import paho.mqtt.client as mqtt
from PyQt6.QtCore import QObject, pyqtSignal
import settings  
import logging
import datetime
import re
import socket

logger = logging.getLogger('my_logger')


class MQTTClient(QObject):

    # Define new signals for connection events
    connection_status = pyqtSignal(bool, str)  # (success, message)
    disconnection_status = pyqtSignal(str)     # (message)
    message_received = pyqtSignal(str,str)
    log_received = pyqtSignal(str)
    monitor_received = pyqtSignal(str)

    

    def __init__(self):
        super().__init__()  # Initialize QObject
        """
        Initialize the uploader with server and software version.
        """
        self.connected = False
        self.connection_error = None
        self.client_id= f"Programator_{socket.gethostname()}"

        self.client = mqtt.Client(
            client_id = self.client_id,
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            protocol=mqtt.MQTTv311,
            transport="tcp"
        )

        self.keepalive = 60

        self.server = "localhost"

        self.topics_to_subscribe = []

        # Set up MQTT client callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_log = self._on_log

        # Enable verbose logging
        self.client.enable_logger()

        self.class_id = id(self)
        logger.debug(f"🍔 Initialized: Class ID = {self.class_id}")
        logger.info(f"User name: {self.client_id}")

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
            for topic in self.topics_to_subscribe:
                self.client.subscribe(topic,qos=1)
                logger.info(f"✅ Subscribed to {topic}")
           
    
    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        """Callback when the client disconnects from the broker."""
        self.connected = False
        msg = f"Отключение от сервера {self.server}. Причина: {reason_code}"
        self.disconnection_status.emit(msg)
        logger.info(f"✅ {msg}")

    def _on_message(self, client, userdata, message):
        """Handle incoming messages and emit signal"""
        if message.topic.endswith(self.monitor_topic_end):
            self.monitor_received.emit(str(message.payload,encoding='utf-8'))
        else:
            self.message_received.emit(message.topic,
                                       str(message.payload,encoding='utf-8'))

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
    
    def subscribe(self,topic_names):
        if isinstance(topic_names, list):
            self.topics_to_subscribe.extend(topic_names)  # Append instead of overwrite
        else:
            self.topics_to_subscribe.append(topic_names)  # Allow single topic as string
    
    def upload_file(self, chunks, version, output_prefix="chunk"):
        """Publishes chunks into apropreate topics"""
        try:
            #upload chunks
            for number, chunk in enumerate(chunks):
                topic = f"UPGRADE/VER{version}/{output_prefix}{number:03d}"
                self.client.publish(topic, chunk, qos=1, retain=True)

            logger.info("✅All chunks uploaded successfully.")

        except Exception as e:
            raise RuntimeError(f"Ошибка отправки прошивки на сервер {self.server} :{e}")     
       
        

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
    
    def set_monitor_topic_end(self,topic):
        self.monitor_topic_end = topic
    

    def __del__(self):
        logger.debug(f"❌ Deleted: Class ID = {id(self)}")

    
  


    


    