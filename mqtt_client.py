import os
import paho.mqtt.client as mqtt
from PyQt6.QtCore import QObject, pyqtSignal


class MQTTClient(QObject):

    # Define new signals for connection events
    connection_status = pyqtSignal(bool, str)  # (success, message)
    disconnection_status = pyqtSignal(str)     # (message)
    message_received = pyqtSignal(str,bytes)
    topic_to_subscribe = ""

    def __init__(self, server="local"):
        super().__init__()  # Initialize QObject
        """
        Initialize the uploader with server and software version.
        """
        self.server = server
        self.connected = False
        self.connection_error = None

        self.client = mqtt.Client(
            client_id="python_client",
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            protocol=mqtt.MQTTv311,
            transport="tcp"
        )

        # Set up MQTT client callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

        self.class_id = id(self)
        print(f"Initialized: Class ID = {self.class_id}")

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        """Callback when the client connects to the broker."""
        if reason_code.is_failure:
            self.connected = False
            self.connection_error = f"Connection failed: {reason_code}"
            msg = f"Connection failed: {reason_code}"
            self.connection_status.emit(False, msg)
            print(f"⚠️ Connection failed: {reason_code}")
        else:
            msg = f"Connected to {self.server} server"
            self.connected = True
            self.connection_error = None
            self.connection_status.emit(True, msg)
            print(f"✅ Connected to {self.server} MQTT broker")
            if self.topic_to_subscribe:
                self.client.subscribe(self.topic_to_subscribe,qos=1)
                print(f"✅ Subscribed to {self.topic_to_subscribe}")
    
    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        """Callback when the client disconnects from the broker."""
        self.connected = False
        msg = f"Disconnected: {reason_code}"
        self.disconnection_status.emit(msg)
        print(f"⚠️ Disconnected from broker. Reason: {reason_code}")

    def _on_message(self, client, userdata, message):
        """Handle incoming messages and emit signal"""
        self.message_received.emit(message.topic, message.payload)

    
    def connect(self):
        """
        Establish connection to MQTT broker.
        """
        if self.server == "wqtt":
            self.client.username_pw_set(username="u_0HKHKI", password="gO6Ifiva")
            self.client.connect("m1.wqtt.ru", port=11126, keepalive=60)
        else:
            self.client.connect("localhost", port=1883, keepalive=60)

        self.client.loop_start()
    
    def subscribe(self,topic_name):
        self.topic_to_subscribe = topic_name

    def upload_files(self, folder_path,version):
        """
        Uploads all .bin files from a given folder to the MQTT broker.
        """
        if not os.path.isdir(folder_path):
            raise FileNotFoundError(f"Directory '{folder_path}' not found.")

        for file_name in os.listdir(folder_path):
            if file_name.endswith(".bin"):
                file_path = os.path.join(folder_path, file_name)
                topic_name = os.path.splitext(file_name)[0]

                try:
                    with open(file_path, "rb") as file:
                        binary_data = file.read()
                except FileNotFoundError:
                    print(f"File {file_path} not found.")
                    continue

                if binary_data:
                    topic = f"UPGRADE/VER{version}/{topic_name}"
                    self.client.publish(topic, binary_data, qos=1, retain=True)
                else:
                    print(f"Skipping {file_name}, empty file.")

        print("All files uploaded successfully.")

    def disconnect(self):
        """
        Disconnect from the MQTT broker.
        """
        self.client.loop_stop()
        self.client.disconnect()

    def publish_message(self, topic, message):
        """Publishes a message to the given topic."""
        if not self.connected:
            raise ConnectionError("Not connected to MQTT broker.")
        self.client.publish(topic, message, qos=1, retain=False)

    def __del__(self):
        print(f"Deleted: Class ID = {id(self)}")
        # Define new signals for connection events
  


    


    