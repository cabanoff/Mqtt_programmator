import os
from PyQt6.QtWidgets import QFileDialog
from file_splitter import FileSplitter
from mqtt_client import MQTTClient
from make_json_message import MakeJSONMessage
from view import MainWindow

class MainApp:
    def __init__(self):
        self.view = MainWindow()
        self.splitter = FileSplitter()
        self.json_maker = MakeJSONMessage()
        self.my_mqtt_client = None
        self.chunk_count = None


        # Connect UI signals to methods
        self.view.openbinFileSignal.connect(self.open_bin_file_dialog)
        self.view.selectFolderSignal.connect(self.select_destination_folder)
        self.view.openiniFileSignal.connect(self.open_ini_file_dialog)
        self.view.splitFileSignal.connect(self.split_file)
        self.view.connectSignal.connect(self.connect_to_server)
        self.view.disconnectSignal.connect(self.disconnect_from_server)
        self.view.uploadFilesSignal.connect(self.upload_files)
        self.view.publishSignal.connect(self.publish_message)  # Publish Button
        self.view.previewSignal.connect(self.preview_message)  # Preview Button

        self.view.testSignal.connect(self.testButton)
        
        # Initially disable the publish button
        self.view.publishB.setEnabled(False)
        self.view.uploadB.setEnabled(False)

    def testButton(self):
        print("TEST button is pressed")
          

    def open_bin_file_dialog(self):
        """Opens a file dialog and updates the view."""
        print("Bin file dialog is opened")
        last_folder = self.view.settings.value("last_folder", os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Open File", 
                                                   last_folder, 
                                                   "BIN Files (*.bin);;All Files (*)"
                        )
        
        if file_path:
            self.view.set_bin_file_path(file_path)
            self.view.settings.setValue("last_folder", os.path.dirname(file_path))

    def open_ini_file_dialog(self):
        """Opens an .ini file dialog and updates the view."""
        print("Ini file dialog is opened")
        last_folder = self.view.settings.value("last_folder", os.path.expanduser("~"))
        file_path, _ = QFileDialog.getOpenFileName(self.view, "Open File", 
                                                   last_folder,
                                                   "INI Files (*.ini);;All Files (*)"
                        )
        
        if file_path:
            self.view.set_ini_file_path(file_path)
            self.view.settings.setValue("last_folder", os.path.dirname(file_path))

    def select_destination_folder(self):
        """Opens a folder selection dialog and updates the view."""
        last_folder = self.view.settings.value("dest_folder", os.path.expanduser("~"))
        dest_folder = QFileDialog.getExistingDirectory(self.view, 
                                                       "Select Destination Folder", 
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
                                   "Please select both a file and a destination folder.", 
                                   error=True
            )
            return

        try:
            split_folder, self.chunk_count = self.splitter.split_file(file_path, 
                                                                      dest_folder)
            self.view.update_chunks_number(self.chunk_count)
            self.view.show_message("Success", 
                                   f"File split into {self.chunk_count} parts!\n \
                                   Saved in: {split_folder}"
            )

        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
    
    def handle_connection_update(self, success, message):
        """Handle connection status updates"""
        if success:
            self.view.show_message("Success", message)
            self.view.publishB.setEnabled(True)
            self.view.uploadB.setEnabled(True)
        else:
            self.view.show_message("Error", message, error=True)
            self.my_mqtt_client = None
            self.view.publishB.setEnabled(False)
            self.view.uploadB.setEnabled(False)

    def handle_disconnection(self, message):
        """Handle disconnection events"""
        self.view.show_message("Info", message)
        print("def handle_disconnection(self, message):")
        self.view.publishB.setEnabled(False)
        self.view.uploadB.setEnabled(False)
        # self.my_mqtt_client = None

    def handle_in_message(self, topic, payload):
        print(f"📩 From topic {topic}: {payload}")

    def connect_to_server(self):
        """Connect to the MQTT server based on the selected option."""
        if self.my_mqtt_client:
            self.view.show_message("Info", "Already connected.")
            return

        selected_server = self.view.get_selected_server()
        
        try:
            self.my_mqtt_client = MQTTClient(selected_server)
            # Connect MQTT client signals
            self.my_mqtt_client.connection_status.connect(self.handle_connection_update)
            self.my_mqtt_client.disconnection_status.connect(self.handle_disconnection)
            self.my_mqtt_client.message_received.connect(self.handle_in_message)
            self.my_mqtt_client.connect()
            print("def connect_to_server(self): try:")
            
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
            print("def connect_to_server(self): except:")
            self.my_mqtt_client = None
        if self.my_mqtt_client:
            try:
                pak_number = self.view.get_pak_number()
                topic = f"PAK_{pak_number}/OUT/REPORT"
                message = self.my_mqtt_client.subscribe(topic)
                print(message)
                self.view.update_sub_topic_name(topic)
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)


    def disconnect_from_server(self):
        """Disconnect from the MQTT server."""
        if not self.my_mqtt_client:
            self.view.show_message("Info", "Not connected.")
            print(" def disconnect_from_server(self): if:")
            return

        try:
            # Disconnect signals before deleting the object
            self.my_mqtt_client.connection_status.disconnect(self.handle_connection_update)
            self.my_mqtt_client.disconnection_status.disconnect(self.handle_disconnection)
            self.my_mqtt_client.message_received.disconnect(self.handle_in_message)
            self.my_mqtt_client.disconnect()
            self.view.show_message("Success", "Disconnected from server.") 
            print(" def disconnect_from_server(self): try:")
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)
            print(" def disconnect_from_server(self): except:")
        finally:
            self.my_mqtt_client = None
            print(" def disconnect_from_server(self): finally:")

    def upload_files(self):
        """Uploads the split files to the connected MQTT server."""
        if not self.my_mqtt_client:
            self.view.show_message("Error", 
                                   "Please connect to the server first.", 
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
            self.my_mqtt_client.upload_files(split_folder,version)
            self.view.show_message("Success", "All files uploaded successfully!")
        except Exception as e:
            self.view.show_message("Error", str(e), error=True)

    def publish_message(self):
        """Publishes a message to a topic based on pak_number."""
        valid, topic, message = self.preview_message()
        if valid:
            try:
                # Using publish_message method from MQTTClient
                self.my_mqtt_client.publish_message(topic, message)  
                self.view.show_message("Success", f"Message published to {topic}.")
            except Exception as e:
                self.view.show_message("Error", 
                                    f"An error occurred while publishing: {str(e)}",
                                    error=True
                )
            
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
        self.view.update_message_window(message)
        return valid, topic, message


    def run(self):
        self.view.show()
