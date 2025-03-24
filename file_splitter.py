import os
from pathlib import Path
import re
import logging

logger = logging.getLogger('my_logger')

class FileSplitter:
    def __init__(self, chunk_size=4 * 1024):
        """Initialize with the default chunk size (4KB)."""
        self.chunk_size = chunk_size
        self.chunks = []
        self.chunks_number = 0
        self.version = 0
        self.valid = False
        
    def check_bin_file(self, input_file):
        """
        Splits a file into chunks counts them, finds out version signature.
        Save chunks in chunks[]
        """
        if not os.path.isfile(input_file):
            raise FileNotFoundError(f"Не найден файл: {input_file}")
        
        _chunk_number = 0
        _version = 0
        _chunks = []
        pattern = rb"sig#_(\d+)_#gis"  # Binary regex pattern
        self.valid = False
        try:
            with open(input_file, "rb") as infile:
                content = infile.read()
            match = re.search(pattern, content)
            logger.info(f"file {os.path.basename(input_file)} is opened")
            if match:
                logger.info(f"file {os.path.basename(input_file)} contains pattern")
                version_str = match.group(1).decode()  # Extract and decode the number
                _version = int(version_str) 
                #find chunks number
                total_size = len(content)   
                for i in range(0, total_size, self.chunk_size):
                    chunk = content[i:i + self.chunk_size]
                    # Pad last chunk if smaller than chunk size
                    if len(chunk) < self.chunk_size:
                        chunk += os.urandom(self.chunk_size - len(chunk))
                    _chunks.append(chunk)
                    _chunk_number += 1 
                self.version = _version
                self.chunks_number = _chunk_number
                self.chunks = _chunks
                self.valid = True
            else:
                logger.info(f"file {os.path.basename(input_file)} doesn't contain pattern")
        except Exception as e:
            raise RuntimeError(f"Ошибка чтения файла {input_file} :{e}")   
        
    def is_valid(self):
        return self.valid
    
    def get_version(self):
        return self.version
    
    def get_chunks_number(self):
        return self.chunks_number
    
    def get_chunks(self):
        return self.chunks

       
