# crypto/key_manager.py

"""
Key management utilities for AES‑256‑GCM.

This module supports:
- Generating AES‑256 keys
- Saving/loading raw keys
- Saving/loading password‑protected keys using PBKDF2 + AES‑GCM
"""

import os

from pathlib import Path
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes

AES_KEY_SIZE = 32
PBKDF2_ITERATIONS = 100_000
SALT_LENGTH = 16
IV_LENGTH = 12

# ------------------------------------------------------------
# Key generation + validation
# ------------------------------------------------------------

def generate_key() -> bytes:
    """Generate a new 32‑byte AES‑256 key."""
    return os.urandom(AES_KEY_SIZE)


def validate_key(key: bytes) -> None:
    """Ensure the key is exactly 32 bytes."""
    if key is None or len(key) != AES_KEY_SIZE:
        raise ValueError(
            f"Invalid AES‑256 key (expected {AES_KEY_SIZE} bytes, got {len(key) if key is not None else 'None'})")


# ------------------------------------------------------------
# Raw key save/load
# ------------------------------------------------------------

def save_key(key: bytes, path: os.PathLike) -> None:
    """Save a raw AES‑256 key to disk."""
    validate_key(key)
    p = Path(path)
    with p.open("wb") as f:
        f.write(key)



def load_key(path: os.PathLike) -> bytes:
    """Load a raw AES‑256 key from disk."""
    p = Path(path)
    with p.open("rb") as f:
        key = f.read()
    validate_key(key)
    return key



# ------------------------------------------------------------
# Password‑protected key wrapping
# ------------------------------------------------------------

def _derive_key(password: str, salt: bytes) -> bytes:
    """
    Derive a 32‑byte key from a password using PBKDF2‑HMAC‑SHA256.
    """
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=AES_KEY_SIZE,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def save_key_encrypted(key: bytes, path: str, password: str) -> None:
    """
    Encrypt and save an AES‑256 key using a password.

    File format:
    [salt | iv | ciphertext]
    """
    validate_key(key)

    salt = os.urandom(SALT_LENGTH)
    wrapping_key = _derive_key(password, salt)

    iv = os.urandom(IV_LENGTH)
    aesgcm = AESGCM(wrapping_key)
    ciphertext = aesgcm.encrypt(iv, key, None)

    with open(path, "wb") as f:
        f.write(salt)
        f.write(iv)
        f.write(ciphertext)


def load_key_encrypted(path: str, password: str) -> bytes:
    """
    Load and decrypt a password‑protected AES‑256 key.
    """
    with open(path, "rb") as f:
        data = f.read()

    if len(data) < SALT_LENGTH + IV_LENGTH + 16:
        raise ValueError("Encrypted key file too short")

    salt = data[:SALT_LENGTH]
    iv = data[SALT_LENGTH:SALT_LENGTH + IV_LENGTH]
    ciphertext = data[SALT_LENGTH + IV_LENGTH:]

    wrapping_key = _derive_key(password, salt)
    aesgcm = AESGCM(wrapping_key)

    key = aesgcm.decrypt(iv, ciphertext, None)
    validate_key(key)
    return key