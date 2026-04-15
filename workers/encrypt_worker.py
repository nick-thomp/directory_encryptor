from dataclasses import dataclass
from pathlib import Path
import logging

from crypto.encrypt_file import encrypt_file
from util.secure_delete import shred

log = logging.getLogger(__name__)


@dataclass(slots=True)
class EncryptWorker:
    """
    Represents a single file encryption task.

    This object is intentionally lightweight:
    - It holds the parameters needed for encryption.
    - It is callable, so it can be submitted directly to ThreadPoolExecutor.
    - It performs one unit of work: encrypt a file and securely delete the original.
    """
    file_path: Path
    key: bytes
    quiet: bool
    dry_run: bool
    fast_delete: bool  # If True, use fast delete instead of secure overwrite

    def __call__(self) -> Path | None:
        """
        Execute the encryption task.

        Steps:
        1. If dry-run mode is enabled, log the action and exit.
        2. Encrypt the file using AES‑GCM.
        3. Verify the output file exists.
        4. Securely delete the original file.
        5. Log success or errors.
        """
        try:
            if self.dry_run:
                if not self.quiet:
                    log.info("DRY-RUN: would encrypt %s", self.file_path)
                return None

            # Perform encryption (must return a Path)
            output_path = encrypt_file(self.file_path, self.key)

            # Verify output exists
            if not output_path.exists():
                log.error("Encryption failed, output missing for %s", self.file_path)
                return None

            # Delete original
            shred(self.file_path, fast=self.fast_delete)

            if not self.quiet:
                log.info("Encrypted %s", self.file_path)

            return output_path

        except Exception as exc:
            log.error("Failed to encrypt %s: %s", self.file_path, exc)
            return None


# This code UNUSED, but is functionally identical to the dataclass,
# but using a standard class. I have left this in for learning purposes.

# You should use a data class when the class is MOSTLY just data, like this one.
# The class contains fields (file_path, key, quiet, dry_run) and not a complex state.
# Dataclasses automatically generate __init__ __repr__ __eq__ for free.

# You would use a regular class if you need custom initialization logic.
# Like if the constructure does more than simply assign attributes.
# For example, validation, resource acquisition, dynamic defaults, or dependency injection.
# If a class has complex methods, dataclasses do not add any value.
# Basically, if you need OOP regular classes are better.

# Encrypt worker is exactly what dataclasses were designed for. It holds simple data,
# has one main primary  __call__ behavior, and is created many times, and passed to a thread pool.

# The following two example classes are virtually identical:
class EncryptWorker_:
    def __init__(self, file_path, key, quiet, dry_run):
        self.file_path = Path(file_path)
        self.key = key
        self.quiet = quiet
        self.dry_run = dry_run

@dataclass
class EncryptWorker_:
    file_path: Path
    key: bytes
    quiet: bool
    dry_run: bool

# Below is an identical java example
"""
public class EncryptWorker_ {

    private final Path filePath;
    private final byte[] key;
    private final boolean quiet;
    private final boolean dryRun;

    public EncryptWorker_(String filePath, byte[] key, boolean quiet, boolean dryRun) {
        this.filePath = Paths.get(filePath);
        this.key = key;
        this.quiet = quiet;
        this.dryRun = dryRun;
    }
}
"""


class EncryptWorkerOOP:
    """
    Classic Python class version of the encryption worker.

    This version is functionally identical to the dataclass version,
    but requires explicit boilerplate:
    - __init__ must assign attributes manually
    - __repr__ is not automatically generated
    - type hints are optional but recommended
    """

    def __init__(self, file_path: Path, key: bytes, quiet: bool, dry_run: bool):
        # Manual attribute assignment (dataclasses do this automatically)
        self.file_path = file_path
        self.key = key
        self.quiet = quiet
        self.dry_run = dry_run

    def __call__(self) -> Path | None:
        """
        Execute the encryption task.

        Same behavior as the dataclass version:
        - Dry-run support
        - AES-GCM encryption
        - Secure deletion
        - Logging
        """
        try:
            if self.dry_run:
                log.info("DRY-RUN: would encrypt %s", self.file_path)
                return

            # Perform encryption
            output_path = encrypt_file(str(self.file_path), self.key)

            # Sanity check
            if not output_path.exists():
                log.error("Encryption failed, output missing for %s", self.file_path)
                return

            # Securely delete original
            shred(str(self.file_path))

            log.info("Encrypted %s", self.file_path)

        except Exception as exc:
            log.error("Failed to encrypt %s: %s", self.file_path, exc)

