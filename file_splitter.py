import os
from pathlib import Path

class FileSplitter:
    def __init__(self, chunk_size=4 * 1024):
        """Initialize with the default chunk size (4KB)."""
        self.chunk_size = chunk_size

    def split_file(self, input_file, dest_folder, output_prefix="chunk"):
        """Splits a file into chunks and stores them in the 'Split' folder."""
        if not os.path.isfile(input_file):
            raise FileNotFoundError(f"File not found: {input_file}")

        # Create "Split" directory inside destination folder
        split_folder = Path(dest_folder) / "Split"
        os.makedirs(split_folder, exist_ok=True)

        chunk_number = 0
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

            return split_folder, chunk_number  # Return the path and the number of chunks

        except Exception as e:
            raise RuntimeError(f"Error splitting file: {e}")
