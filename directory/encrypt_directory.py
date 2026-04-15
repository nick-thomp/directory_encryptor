# directory/encrypt_directory.py

import os
import logging
from asyncio import as_completed
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from directory.config import DirectoryConfig
from workers.encrypt_worker import EncryptWorker
from util.extensions import should_encrypt, is_encrypted

log = logging.getLogger(__name__)


def encrypt_directory(root: Path, config: DirectoryConfig) -> int:
    """
    Encrypt all eligible files under the given root directory.

    Uses:
    - os.scandir for fast traversal
    - should_encrypt() to filter file types
    - resume mode to skip already encrypted files

    Returns:
    - Number of successfully encrypted files.
    """
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Invalid directory: {root}")

    if not config.quiet:
        log.info("Encrypting folder %s", root)

    # Collect all encryption tasks
    tasks = []

    with ThreadPoolExecutor(max_workers=config.threads) as executor:
        _walk_and_encrypt(root, executor, config, tasks)

        # Count completed encryptions
        count = 0
        for fut in as_completed(tasks):
            result = fut.result()
            if result is not None:
                count += 1

    if not config.quiet:
        log.info("Finished encrypting folder %s", root)
    return count



def _walk_and_encrypt(directory: Path,
                      executor: ThreadPoolExecutor,
                      config: DirectoryConfig,
                      tasks: list) -> None:
    """
    Recursively walk the directory tree and submit encryption tasks.

    - Uses os.scandir (per your preference)
    - Filters files using should_encrypt()
    - Skips .aes files and respects resume mode
    """
    with os.scandir(directory) as it:
        entries = sorted(it, key=lambda e: e.name.lower())

        for entry in entries:
            path = Path(entry.path)

            # Recurse into subdirectories
            if entry.is_dir(follow_symlinks=False):
                _walk_and_encrypt(path, executor, config, tasks)
                continue

            # Skip already encrypted files
            if is_encrypted(path):
                continue

            # Skip files not in the ENCRYPT_EXTENSIONS set
            if not should_encrypt(path):
                continue

            # Resume mode: skip if encrypted output already exists
            encrypted_path = path.with_suffix(path.suffix + ".aes")
            if config.resume and encrypted_path.exists() and encrypted_path.stat().st_size > 0:
                if not config.quiet:
                    log.info("RESUME: skipping already encrypted %s", path)
                continue

            # Submit encryption worker
            worker = EncryptWorker(
                file_path=path,
                key=config.key,
                quiet=config.quiet,
                dry_run=config.dry_run,
                fast_delete=config.fast_delete,
            )
            tasks.append(executor.submit(worker))
