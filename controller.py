import os
from PyQt6.QtWidgets import QFileDialog
from file_splitter import FileSplitter
from mqtt_client import MQTTClient
from view import MainWindow

class MainApp:
    def __init__(self):
        self.view = MainWindow()
        self.splitter = FileSplitter()
        self.my_mqtt_client = None

        # Connect UI signals to methods
        self.view.openFileSignal.connect(self.open_file_dialog)
        self.view.selectFolderSignal.connect(self.select_destination_folder)
        self.view.splitFileSignal.connect(self.split_file)
        self.view.connectSignal.connect(self.connect_to_server)
        self.view.disconnectSignal.connect(self.disconnect_from_server)
        self.view.uploadFilesSignal.connect(self.upload_files)
        self.view.publishSignal.connect(self.publish_message)  # Publish Button

    def open_file_dialog(self):
        """Opens a file dialog and updates the view."""
        last_folder = self.view.settings.value("last_folder", os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Open File", last_folder, "BIN Files (*.bin);;All Files (*)")
        
        if file_path:
            self.view.set_file_path(file_path)
            self.view.settings.setValue("last_folder", os.path.dirname(file_path))

    def select_destination_folder(self):
        """Opens a folder selection dialog and updates the view."""
        last_folder = self.view.settings.value("dest_folder", os.path.expanduser("~"))
        dest_folder = QFileDialog.getExistingDirectory(self.view, "Select Destination Folder", last_folder)

        if dest_folder:
            self.view.set_dest_folder(dest_folder)
            self.view.settings.setValue("dest_folder", dest_folder)

    def split_file(self):
        """Splits the selected file into chunks."""
        file_path = self.view.get_file_path()
        dest_folder = self.view.get_dest_folder()

        if not file_path or not dest_folder:
            self.view.show_message("Warning", "Please select both a file and a destination folder.", error=True)
            return

        try:
            split_folder, chunk_count = self.splitter.split_file(file_path, dest_folder)
            self.view.show_message("Success", f"File split into {chunk_count} parts!\nSaved in: {split_folder}")

        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
    
    def connect_to_server(self):
        """Connect to the MQTT server based on the selected option."""
        if self.my_mqtt_client:
            self.view.show_message("Info", "Already connected.")
            return

        selected_server = self.view.get_selected_server()
        version = self.view.get_version()  # Get version from QSpinBox
        print(f"Version number is {version}")
        try:
            self.my_mqtt_client = MQTTClient(selected_server, version)
            self.my_mqtt_client.connect()
            self.view.show_message("Success", f"Connected to {selected_server} server.")
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
            self.my_mqtt_client = None

    def disconnect_from_server(self):
        """Disconnect from the MQTT server."""
        if not self.my_mqtt_client:
            self.view.show_message("Info", "Not connected.")
            return

        try:
            self.my_mqtt_client.disconnect()
            self.view.show_message("Success", "Disconnected from server.")
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
        finally:
            self.my_mqtt_client = None

    def upload_files(self):
        """Uploads the split files to the connected MQTT server."""
        if not self.my_mqtt_client:
            self.view.show_message("Error", 
                                   "Please connect to the server first.", 
                                   error=True)
            return

        dest_folder = self.view.get_dest_folder()
        split_folder = os.path.join(dest_folder, "Split")

        if not os.path.exists(split_folder):
            self.view.show_message("Error", 
                                   "Split folder does not exist. \
                                    Please split a file first.", 
                                   error=True)
            return

        try:
            self.my_mqtt_client.upload_files(split_folder)
            self.view.show_message("Success", "All files uploaded successfully!")
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)

    def publish_message(self):
        """Publishes a message to a topic based on pak_number."""
        pak_number = self.view.get_pak_number()
        topic = f"PAK_{pak_number}/IN/COMMAND"
        message = "{\"run\": [\"VERSION\"]}"
        print_message = self.view.get_options()
        print(print_message)

        try:
            # Using publish_message method from MQTTClient
            self.my_mqtt_client.publish_message(topic, message)  
            self.view.show_message("Success", f"Message published to {topic}.")
        except Exception as e:
            self.view.show_message("Error", 
                                   f"An error occurred while publishing: {str(e)}",
                                    error=True)


    def run(self):
        self.view.show()
