import os
from pathlib import Path
import re
import logging

logger = logging.getLogger('my_logger')

class FileSplitter:
    def __init__(self, chunk_size=4 * 1024):
        """Initialize with the default chunk size (4KB)."""
        self.chunk_size = chunk_size

    def split_file(self, input_file, dest_folder, output_prefix="chunk"):
        """Splits a file into chunks and stores them in the 'Split' folder."""
        if not os.path.isfile(input_file):
            raise FileNotFoundError(f"Не найден файл: {input_file}")

        # Create "Split" directory inside destination folder
        split_folder = Path(dest_folder) / "Split"
        os.makedirs(split_folder, exist_ok=True)

        chunk_number = 0
        version = 0
        pattern = rb"sig#_(\d+)_#gis"  # Binary regex pattern
        try:
            with open(input_file, "rb") as f:
                content = f.read()
            match = re.search(pattern, content)
            if match:
                version_str = match.group(1).decode()  # Extract and decode the number
                version = int(version_str)
        except Exception as e:
            raise RuntimeError(f"Ошибка чтения файла {input_file} :{e}")       
        try:
            with open(input_file, "rb") as infile:
                while True:
                    chunk = infile.read(self.chunk_size)
                    if not chunk:
                        break

                    # Pad chunk if smaller than chunk size
                    if len(chunk) < self.chunk_size:
                        chunk += os.urandom(self.chunk_size - len(chunk))

                    output_file = split_folder / f"{output_prefix}{chunk_number:03d}.bin"
                    with open(output_file, "wb") as outfile:
                        outfile.write(chunk)

                    chunk_number += 1

            return split_folder, chunk_number, version

        except Exception as e:
            raise RuntimeError(f"Ошибка разбиения файла {input_file}: {e}")
        
    def check_bin_file(self, input_file):
        """Splits a file into chunks counts them, finds out version signature."""
        if not os.path.isfile(input_file):
            raise FileNotFoundError(f"Не найден файл: {input_file}")
        
        chunk_number = 0
        version = 0
        pattern = rb"sig#_(\d+)_#gis"  # Binary regex pattern
        try:
            with open(input_file, "rb") as f:
                content = f.read()
            match = re.search(pattern, content)
            if match:
                version_str = match.group(1).decode()  # Extract and decode the number
                version = int(version_str) 
        except Exception as e:
            raise RuntimeError(f"Ошибка чтения файла {input_file} :{e}")   

        try:
            with open(input_file, "rb") as infile:
                while True:
                    chunk = infile.read(self.chunk_size)
                    if not chunk:
                        break
                    chunk_number += 1
            logger.info(f"File {os.path.basename(input_file)} "
                        f"has {chunk_number} chunks and version {version}")
            return chunk_number, version

        except Exception as e:
            raise RuntimeError(f"Ошибка разбиения файла {input_file}: {e}") 
