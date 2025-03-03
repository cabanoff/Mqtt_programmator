import json
import os
from pathlib import Path

class MakeJSONMessage:
    def make_command(self, command: str, version:int = None, chunks:int = None, 
                    options:list = None,
                    filename:str = None,
                    input_file:any = None) -> tuple:
        """
        Construct a JSON message based on the command and parameters.
        Returns (success: bool, message: str or error: str).
        """
        message_structure = {}

        # Validate command-specific parameters
        if command == "upg":
            if not version or not chunks:
                return False, "Version and chunks are required for 'upg' command"
            message_structure["upg"] = {"VER": version, "CHUNKS": chunks}
            
        elif command in ("rw", "rwa"):
            #if not os.path.isfile(input_file):
            #    return False, f"Missing parameters for '{command}' command"
            
            original_json = self.read_json_from_ini(input_file)
            if not original_json:
                return False, f"Missing parameters for '{command}' command"
            
            message_structure[command] = original_json
                
            if filename:
                message_structure["name"] = filename

        elif command == "run":
            if not options:
                return False, "Options are required for 'run' command"
            message_structure["run"] = options
        
        # Add global options
        if options and command != "run":
            message_structure["opt"] = options

        # Serialize to JSON
        try:
            return True, json.dumps(message_structure, indent=2)
        except TypeError as e:
            return False, f"Serialization error: {str(e)}"
                                 
    # Read JSON from .INI file
    def read_json_from_ini(self,file_path):

        try:
            # with open(file_path, 'r', encoding='utf-8') as file:
            with open(file_path, 'r') as file:
                data = json.load(file)       # Load the entire JSON object
        except FileNotFoundError:
            print(f"File {file_path} is not found.")
            data = None
        finally:
            return data                     # Fetch the specific key

    def read_settings_from_mqtt(self, file_path):
        defaults = {
            "MQTT_ADDR": "",
            "MQTT_PORT": 0,
            "MQTT_USER": "",
            "MQTT_PSWD": ""
        }

        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                settings = {
                    key: data.get(key, default) 
                    for key, default in defaults.items()
                }
            return True, *settings.values()
        except FileNotFoundError:
            print(f"File {file_path} not found.")
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {file_path}.")
        
        return False, *defaults.values()

     