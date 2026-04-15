# directory/config.py

from dataclasses import dataclass


@dataclass(frozen=True)
class DirectoryConfig:
    """
    Holds configuration for directory encryption/decryption.

    This object is passed into the directory orchestrators so they
    remain pure, stateless functions.
    """
    key: bytes            # AES‑256 key
    quiet: bool           # Suppress logging
    resume: bool          # Skip files already processed
    dry_run: bool         # Simulate actions without modifying files
    threads: int          # Thread pool size
    fast_delete: bool     # Use fast delete instead of secure overwrite

    def __post_init__(self):
        # Validate thread count
        if self.threads < 1:
            raise ValueError("threads must be >= 1")

        # Validate key type
        if not isinstance(self.key, (bytes, bytearray)):
            raise TypeError("key must be bytes")

        # Validate booleans
        for name in ("quiet", "resume", "dry_run", "fast_delete"):
            if not isinstance(getattr(self, name), bool):
                raise TypeError(f"{name} must be a bool")
