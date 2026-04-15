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
import os
from pathlib import Path

from util.logging_config import configure_logging
from crypto.key_manager import (
    generate_key,
    save_key,
    load_key,
    save_key_encrypted,
    load_key_encrypted,
)
from directory.config import DirectoryConfig
from directory.encrypt_directory import encrypt_directory
from directory.decrypt_directory import decrypt_directory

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
    """
    parser = argparse.ArgumentParser(
        description="AES‑256‑GCM directory encryptor/decryptor (Pythonic version)"
    )

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--encrypt", action="store_true", help="Encrypt a directory")
    mode.add_argument("--decrypt", action="store_true", help="Decrypt a directory")
    mode.add_argument("--new-key", action="store_true", help="Generate a new AES‑256 key")

    parser.add_argument("keyfile", help="Path to key file")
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

    # Configure global logging before doing anything else
    configure_logging(quiet=args.quiet)

    # Validate folder early
    if not args.new_key:
        if not args.folder:
            print("Error: Folder path required for encryption/decryption")
            sys.exit(1)

        folder = Path(args.folder)
        if not folder.exists() or not folder.is_dir():
            print(f"Invalid folder: {folder}")
            sys.exit(1)

    # Key generation mode
    if args.new_key:
        key = generate_key()

        if args.password:
            save_key_encrypted(key, args.keyfile, args.password)
            if not args.quiet:
                print(f"[INFO] New password‑protected key saved: {args.keyfile}")
        else:
            save_key(key, args.keyfile)
            if not args.quiet:
                print(f"[INFO] New AES‑256 key saved: {args.keyfile}")

        return

    # Load or create key
    key_path = Path(args.keyfile)

    if not key_path.exists():
        if not args.quiet:
            print(f"[WARN] Key file missing. Generating new key: {key_path}")

        key = generate_key()

        if args.password:
            save_key_encrypted(key, key_path, args.password)
        else:
            save_key(key, key_path)

    else:
        if args.password:
            key = load_key_encrypted(key_path, args.password)
        else:
            key = load_key(key_path)

    # Thread count
    if args.threads is None:
        cores = os.cpu_count() or 2
        threads = max(4, cores * 2)
    else:
        threads = args.threads

    # Create a variable that we'll be passing around to different methods
    config = DirectoryConfig(
        key=key,
        quiet=args.quiet,
        resume=args.resume,
        dry_run=args.dry_run,
        threads=threads,
        fast_delete=args.fast_delete,
    )

    if args.encrypt:
        count = encrypt_directory(folder, config)
        if not config.quiet:
            print(f"Encrypted {count} files")
        return

    if args.decrypt:
        count = decrypt_directory(folder, config)
        if not config.quiet:
            print(f"Decrypted {count} files")
        return


if __name__ == "__main__":
    main()
