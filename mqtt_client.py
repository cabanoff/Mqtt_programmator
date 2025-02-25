import os
import paho.mqtt.client as mqtt


class MQTTClient:
    def __init__(self, server="local", version=500):
        """
        Initialize the uploader with server and software version.
        """
        self.server = server
        self.version = version
        self.client = mqtt.Client(
            client_id="python_client",
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            protocol=mqtt.MQTTv311,
            transport="tcp"
        )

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

    def upload_files(self, folder_path):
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
                    topic = f"UPGRADE/VER{self.version}/{topic_name}"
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
        print("Disconnected from MQTT broker.")

    def publish_message(self, topic, message):
        """Publishes a message to the given topic."""
        if not self.client:
            raise ConnectionError("Not connected to the MQTT broker.")

        try:
            self.client.publish(topic, message, qos=1, retain=False)
        except Exception as e:
            raise Exception(f"Failed to publish message: {str(e)}")
