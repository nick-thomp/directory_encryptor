# crypto/decrypt_file.py

"""
Decrypt a single AES‑GCM encrypted file.

This module:
- Reads the IV from the encrypted file
- Decrypts chunk‑by‑chunk
- Writes the decrypted output to <filename> (removing .aes)
"""

import logging
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

CHUNK_SIZE = 262144  # 256 KB
IV_LENGTH = 12
TAG_LENGTH = 16  # AES-GCM tag size in bytes

log = logging.getLogger(__name__)


def decrypt_file(path: str, key: bytes) -> Path:
    """
    Decrypt a file encrypted with AES‑256‑GCM.

    Args:
        path: Path to the .aes encrypted file.
        key: 32‑byte AES‑256 key.

    Returns:
        The path to the decrypted output file.
    """
    input_path = Path(path)
    output_path = input_path.with_suffix("")  # Remove .aes

    log.debug("Decrypting %s -> %s", input_path, output_path)

    try:
        with open(input_path, "rb") as fin:

            # Read IV
            iv = fin.read(IV_LENGTH)
            if len(iv) != IV_LENGTH:
                raise ValueError("Invalid encrypted file: missing IV")

            # Read entire file except tag
            ciphertext = fin.read()
            if len(ciphertext) < TAG_LENGTH:
                raise ValueError("Invalid encrypted file: missing GCM tag")

            # Split ciphertext and tag
            tag = ciphertext[-TAG_LENGTH:]
            ciphertext = ciphertext[:-TAG_LENGTH]

            cipher = Cipher(algorithms.AES(key), modes.GCM(iv, tag))
            decryptor = cipher.decryptor()

            # Stream decrypt in chunks
            with open(output_path, "wb") as fout:
                offset = 0
                total = len(ciphertext)

                while offset < total:
                    chunk = ciphertext[offset:offset + CHUNK_SIZE]
                    offset += CHUNK_SIZE
                    fout.write(decryptor.update(chunk))

                # Finalize (verifies tag)
                fout.write(decryptor.finalize())

    except Exception as e:
        log.error("Decryption failed for %s: %s", input_path, e)
        if output_path.exists():
            try:
                output_path.unlink()
            except OSError:
                log.warning("Failed to remove partial output file %s", output_path)
        raise

    return output_path
