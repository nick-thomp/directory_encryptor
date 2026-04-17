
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

import sys

def run_program(args):

    if not args.keyfile:
        print("Error: The following arguments are required: keyfile")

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
