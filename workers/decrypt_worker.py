from dataclasses import dataclass
from pathlib import Path
import logging

from crypto.decrypt_file import decrypt_file
from util.secure_delete import shred

log = logging.getLogger(__name__)


@dataclass(slots=True)
class DecryptWorker:
    """
    Represents a single file decryption task.

    This callable object mirrors EncryptWorker:
    - Holds only the data needed for decryption.
    - Can be submitted directly to ThreadPoolExecutor.
    - Performs one unit of work: decrypt a file and securely delete the encrypted version.
    """
    file_path: Path
    key: bytes
    quiet: bool
    dry_run: bool
    fast_delete: bool  # If True, use fast delete instead of secure overwrite

    def __call__(self) -> Path | None:
        """
        Execute the decryption task.

        Steps:
        1. If dry-run mode is enabled, log the action and exit.
        2. Decrypt the file using AES‑GCM.
        3. Verify the output file exists.
        4. Securely delete the encrypted file.
        5. Log success or errors.
        """
        try:
            if self.dry_run:
                if not self.quiet:
                    log.info("DRY-RUN: would decrypt %s", self.file_path)
                return None


            # Perform decryption
            output_path = decrypt_file(self.file_path, self.key)

            # Sanity check: decryption should always produce an output file
            if not output_path.exists():
                log.error("Decryption failed, output missing for %s", self.file_path)
                return None

            shred(self.file_path, fast=self.fast_delete)
            if not self.quiet:
                log.info("Decrypted %s", self.file_path)
            return output_path

        except Exception as exc:
            # Errors are logged but do not crash the thread pool
            log.error("Failed to decrypt %s: %s", self.file_path, exc)