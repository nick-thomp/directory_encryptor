# directory/decrypt_directory.py

import os
import logging
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from directory.config import DirectoryConfig
from workers.decrypt_worker import DecryptWorker
from util.extensions import is_encrypted, decrypted_output_path

log = logging.getLogger(__name__)


def decrypt_directory(root: Path, config: DirectoryConfig) -> int:
    """
    Decrypt all .aes files under the given root directory.

    Uses:
    - os.scandir for traversal
    - is_encrypted() to filter encrypted files
    - resume mode to skip already decrypted files

    Returns:
    - Number of successfully decrypted files.
    """
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Invalid directory: {root}")

    if not config.quiet:
        log.info("Decrypting folder %s", root)

    tasks = []

    with ThreadPoolExecutor(max_workers=config.threads) as executor:
        _walk_and_decrypt(root, executor, config, tasks)

        count = 0
        for fut in as_completed(tasks):
            result = fut.result()
            if result is not None:
                count += 1

    if not config.quiet:
        log.info("Finished decrypting folder %s", root)
    return count

def _walk_and_decrypt(directory: Path,
                      executor: ThreadPoolExecutor,
                      config: DirectoryConfig,
                      tasks: list) -> None:
    """
    Recursively walk the directory tree and submit decryption tasks.

    - Uses os.scandir
    - Filters files using is_encrypted()
    - Respects resume mode
    """
    with os.scandir(directory) as it:
        entries = sorted(it, key=lambda e: e.name.lower())

        for entry in entries:
            path = Path(entry.path)

            # Recurse into subdirectories
            if entry.is_dir(follow_symlinks=False):
                _walk_and_decrypt(path, executor, config, tasks)
                continue

            # Only decrypt .aes files
            if not is_encrypted(path):
                continue

            # Resume mode: skip if decrypted output already exists
            output_path = decrypted_output_path(path)
            if config.resume and output_path.exists() and output_path.stat().st_size > 0:
                if not config.quiet:
                    log.info("RESUME: skipping already decrypted %s", path)
                continue

            worker = DecryptWorker(
                file_path=path,
                key=config.key,
                quiet=config.quiet,
                dry_run=config.dry_run,
                fast_delete=config.fast_delete,
            )
            tasks.append(executor.submit(worker))