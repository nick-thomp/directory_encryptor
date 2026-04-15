# util/extensions.py

"""
File extension filtering utilities.

This module centralizes:
- The list of file extensions eligible for encryption
- The extension used for encrypted files (.aes)
- Helper functions for checking file types

The extension lists are stored as Python sets for O(1) membership checks.
"""

from pathlib import Path


# ------------------------------------------------------------
# Extensions eligible for encryption
# ------------------------------------------------------------

ENCRYPT_EXTENSIONS = {
    # System files
    "exe", "dll", "so", "rpm", "deb", "vmlinuz", "img",

    # Images
    "jpg", "jpeg", "bmp", "gif", "png", "svg", "psd", "raw",

    # Music and sound
    "mp3", "mp4", "m4a", "aac", "ogg", "flac", "wav", "wma", "aiff", "ape",

    # Video and movies
    "avi", "flv", "m4v", "mkv", "mov", "mpg", "mpeg", "wmv", "swf", "3gp",

    # Microsoft Office
    "doc", "docx", "xls", "xlsx", "ppt", "pptx",

    # OpenOffice, Adobe, Latex, Markdown, etc.
    "odt", "odp", "ods", "txt", "rtf", "tex", "pdf", "epub", "md",

    # Structured data
    "yml", "yaml", "json", "xml", "csv",

    # Databases and disk images
    "db", "sql", "dbf", "mdb", "iso",

    # Web technologies
    "html", "htm", "xhtml", "php", "asp", "aspx", "js", "jsp", "css",

    # C source code
    "c", "cpp", "cxx", "h", "hpp", "hxx",

    # Java source code
    "java", "class", "jar",

    # Windows scripts
    "ps", "bat", "vb",

    # Linux/mac scripts
    "awk", "sh", "cgi", "pl", "ada", "swift",

    # Other source code
    "go", "py", "pyc", "bf", "coffee",

    # Compressed formats
    "zip", "tar", "tgz", "bz2", "7z", "rar", "bak",
}


# ------------------------------------------------------------
# Extensions used for encrypted files
# ------------------------------------------------------------

DECRYPT_EXTENSIONS = {".aes"}


# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------

def is_encrypted(path: Path) -> bool:
    """
    Return True if the file has the .aes extension.
    """
    return path.suffix.lower() == ".aes"


def should_encrypt(path: Path) -> bool:
    """
    Return True if the file extension is in the ENCRYPT_EXTENSIONS set.

    The extension is compared case‑insensitively and without the leading dot.
    """
    ext = path.suffix.lower().lstrip(".")
    return ext in ENCRYPT_EXTENSIONS


def encrypted_output_path(path: Path) -> Path:
    """
    Return the output path for an encrypted file.

    Example:
        input.txt -> input.txt.aes
    """
    return path.with_suffix(path.suffix + ".aes")


def decrypted_output_path(path: Path) -> Path:
    """
    Return the output path for a decrypted file.

    Example:
        input.txt.aes -> input.txt
    """
    return path.with_suffix("")