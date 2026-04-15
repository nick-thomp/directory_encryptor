# crypto/encrypt_file.py

"""
Encrypt a single file using AES‑256‑GCM.

This module performs streaming encryption:
- Reads the input file in chunks
- Encrypts using AES-GCM
- Writes the encrypted output as <filename>.aes
- Returns the output file path
"""

import os
import logging
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

CHUNK_SIZE = 262144  # 256 KB
IV_LENGTH = 12      # Recommended size for AES‑GCM

log = logging.getLogger(__name__)


def encrypt_file(path: str, key: bytes) -> Path:
    """
    Encrypt a file using AES‑256‑GCM.

    Args:
        path: Path to the input file.
        key: 32‑byte AES‑256 key.

    Returns:
        The path to the encrypted output file.
    """
    input_path = Path(path)
    output_path = input_path.with_suffix(input_path.suffix + ".aes")

    iv = os.urandom(IV_LENGTH)
    cipher = Cipher(algorithms.AES(key), modes.GCM(iv))
    encryptor = cipher.encryptor()

    log.debug("Encrypting %s -> %s", input_path, output_path)

    try:
        with open(input_path, "rb") as fin, open(output_path, "wb") as fout:
            # Write IV first so decryptor can read it back
            fout.write(iv)

            read = fin.read
            write = fout.write
            update = encryptor.update

            # Encrypt file stream in chunks
            while True:
                chunk = read(CHUNK_SIZE)
                if not chunk:
                    break
                write(update(chunk))

            # Finalize and write any remaining data
            write(encryptor.finalize())

            # Write authentication tag at the end
            write(encryptor.tag)

    except Exception as e:
        log.error("Encryption failed for %s: %s", input_path, e)
        if output_path.exists():
            try:
                output_path.unlink()
            except OSError:
                log.warning("Failed to remove partial output file %s", output_path)
        raise

    return output_path

