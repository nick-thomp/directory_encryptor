# util/secure_delete.py

"""
Secure file deletion utilities.

This module overwrites a file with random data before removing it.
It is not a perfect forensic wipe, but it is a strong practical layer
of protection for typical SSD/HDD usage.
"""

import os
import logging
from pathlib import Path

log = logging.getLogger(__name__)


def shred(path: Path | str, passes: int = 1, fast: bool = False) -> None:
    """
    Securely delete a file by overwriting it with random bytes,
    or delete quickly if fast=True.

    Args:
        path: Path to the file to delete.
        passes: Number of overwrite passes.
        fast: If True, skip overwriting and delete immediately.
    """
    file_path = Path(path)

    if not file_path.exists():
        log.debug("shred(): file does not exist, skipping %s", file_path)
        return

    try:
        if fast:
            file_path.unlink()
            log.debug("Fast-deleted %s", file_path)
            return

        size = file_path.stat().st_size
        chunk_size = 1024 * 1024  # 1 MB

        # Overwrite the file with random data
        for _ in range(passes):
            with open(file_path, "r+b") as f:
                remaining = size
                while remaining > 0:
                    to_write = min(chunk_size, remaining)
                    f.write(os.urandom(to_write))
                    remaining -= to_write

                f.flush()
                os.fsync(f.fileno())

        file_path.unlink()
        log.debug("Securely deleted %s", file_path)

    except Exception as exc:
        log.error("Failed to securely delete %s: %s", file_path, exc)
