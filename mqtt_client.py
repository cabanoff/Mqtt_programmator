import os
import paho.mqtt.client as mqtt


class MQTTClient:
    def __init__(self, server="local"):
        """
        Initialize the uploader with server and software version.
        """
        self.server = server
        self.client = mqtt.Client(
            client_id="python_client",
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            protocol=mqtt.MQTTv311,
            transport="tcp"
        )

        self.connected = False
        self.connection_error = None
        # Set up MQTT client callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        """Callback when the client connects to the broker."""
        if reason_code.is_failure:
            self.connected = False
            self.connection_error = f"Connection failed: {reason_code}"
            print(f"⚠️ Connection failed: {reason_code}")
        else:
            self.connected = True
            self.connection_error = None
            print(f"✅ Connected to {self.server} MQTT broker")
    
    def _on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        """Callback when the client disconnects from the broker."""
        self.connected = False
        print(f"⚠️ Disconnected from broker. Reason: {reason_code}")

    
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
        """
        Subscribe to a topic if connected.
        Returns success message or error reason.
        """
        if self.connected:
            self.client.subscribe(topic_name)
            return f"Subscribed to {self.server} broker topic '{topic_name}'"
        else:
            if self.connection_error:
                return_message = self.connection_error
            else:
                return_message = "Not connected to broker"
            return return_message
        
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
