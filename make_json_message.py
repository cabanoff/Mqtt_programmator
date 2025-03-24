import json
import os
from pathlib import Path
import logging
import hashlib
from base64 import b64encode, b64decode
from Crypto.Cipher import ChaCha20

logger = logging.getLogger('my_logger')

class MakeJSONMessage:
    seed_phrase = b"this is a sample seed phrase for key generation"
    nonce_phrase = b"second encription"

    def __init__(self):
        self.key = hashlib.sha256(self.seed_phrase).digest()
        self.nonce = hashlib.sha256(self.nonce_phrase).digest()[:12]
        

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
                return False, f"Для формирования клманды 'upg' "\
                              f"выберите файл с прошивкой УСХОПД"
            message_structure["upg"] = {"VER": version, "CHUNKS": chunks}
            
        elif command in ("rw", "rwa"):
            #if not os.path.isfile(input_file):
            #    return False, f"Missing parameters for '{command}' command"
            
            original_json = self.read_json_from_ini(input_file)
            if not original_json:
                return False, f"Выберите INI файл с настройками УСХОПД '{command}'"
            
            message_structure[command] = original_json
                
            if filename:
                message_structure["name"] = filename

        elif command == "run":
            if not options:
                return False, "Для команды 'run' необходимы опции"
            message_structure["run"] = options
        
        # Add global options
        if options and command != "run":
            message_structure["opt"] = options

        # Serialize to JSON
        try:
            return True, json.dumps(message_structure, indent=2)
        except TypeError as e:
            return False, f"Ошибка преобразования в json: {str(e)}"
                                 
    # Read JSON from .INI file
    def read_json_from_ini(self,file_path):

        try:
            # with open(file_path, 'r', encoding='utf-8') as file:
            with open(file_path, 'r') as file:
                data = json.load(file)       # Load the entire JSON object
        except FileNotFoundError:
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
                encription = False
                settings = {
                    key: data.get(key, default) 
                    for key, default in defaults.items()
                }
                if "MQTT_ENCR" in data.keys():
                    cipher_base64 = b64decode(data["MQTT_ENCR"])
                    cipher_dec = ChaCha20.new(key=self.key, nonce=self.nonce)
                    decripted = cipher_dec.decrypt(cipher_base64).decode("utf-8")
                    check = int(decripted.split(":")[0])                 
                    logger.debug(f"MQTT_ENCR is {decripted}. Check is {check}")
                    login = decripted.split(":")[1][:check]
                    password = decripted.split(":")[1][check:]
                    logger.debug(f"Login is {login}. Password is {password}")
                    settings["MQTT_USER"] = login
                    settings["MQTT_PSWD"] = password
                    encription = True
            return True, *settings.values(), encription
        except FileNotFoundError:
            logger.debug(f"Файл {file_path} не найден.")
        except json.JSONDecodeError:
            logger.debug(f"Ошибка чтения json из файла {file_path}.")
        except Exception as e:
            logger.debug(f"Ошибка чтения настроек из файла {file_path}: {str(e)}")
        
        return False, *defaults.values(), False

     