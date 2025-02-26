import json
import os
from pathlib import Path

class MakeJSONMessage:
    def make_command(self, command: str, version:int = None, chunks:int = None, 
                    options:list = None,
                    filename:str = None,
                    file_contain:dict = None) -> tuple:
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
            if not file_contain:
                return False, f"Missing parameters for '{command}' command"
            message_structure[command] = file_contain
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
                                 
            


            
            