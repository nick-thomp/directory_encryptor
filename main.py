#!/usr/bin/env python3

"""
Entry point for the AES‑GCM directory encryption/decryption tool.

This script:
- Parses command‑line arguments
- Loads or generates AES‑256 keys
- Configures global logging
- Builds a DirectoryConfig object
- Dispatches to encrypt_directory() or decrypt_directory()
"""

import argparse
import sys

from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow
from runners.runner import run_program
# ------------------------------------------------------------
# Argument parsing
# ------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    """
    Define and parse command‑line arguments.

    The CLI supports:
    - Encryption
    - Decryption
    - Key generation
    - Optional password protection
    - Resume mode
    - Dry‑run mode
    - Thread count override
    - GUI
    """
    parser = argparse.ArgumentParser(
        description="AES‑256‑GCM directory encryptor/decryptor (Pythonic version)"
    )

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--encrypt", action="store_true", help="Encrypt a directory")
    mode.add_argument("--decrypt", action="store_true", help="Decrypt a directory")
    mode.add_argument("--new-key", action="store_true", help="Generate a new AES‑256 key")
    mode.add_argument("--gui", action="store_true", help="Start up encrptor GUI")

    parser.add_argument("keyfile", nargs="?", help="Path to key file")
    parser.add_argument("folder", nargs="?", help="Folder to encrypt/decrypt")

    parser.add_argument("--password", help="Password for key encryption/decryption")
    parser.add_argument("--quiet", action="store_true", help="Suppress non‑error output")
    parser.add_argument("--resume", action="store_true", help="Skip files already processed")
    parser.add_argument("--dry-run", action="store_true", help="Simulate actions without modifying files")
    parser.add_argument("--threads", type=int, default=None, help="Number of worker threads")
    parser.add_argument(
        "--fast-delete",
        action="store_true",
        help="Use simple delete instead of secure overwrite (much faster, less secure)",
    )

    return parser.parse_args()

# ------------------------------------------------------------
# Main entry point
# ------------------------------------------------------------

def main() -> None:
    args = parse_args()

    print(args)

    if (args.gui == True):
        app = QApplication(sys.argv)
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
    else:
        run_program(args)


if __name__ == "__main__":
    main()
