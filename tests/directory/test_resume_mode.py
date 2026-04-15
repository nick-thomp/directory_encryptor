from directory.encrypt_directory import encrypt_directory
from directory.config import DirectoryConfig
from crypto.encrypt_file import encrypt_file
from pathlib import Path

# Verify that resume_mode properly resumes after already encrypting a file
def test_resume_mode(tmp_path, aes_key):
    folder = tmp_path / "root"
    folder.mkdir()

    f = folder / "a.txt"
    f.write_text("hello")

    # First encryption
    config = DirectoryConfig(
        key=aes_key,
        quiet=True,
        resume=False,
        dry_run=False,
        threads=4,
        fast_delete=True,
    )
    encrypt_directory(folder, config)

    encrypted = folder / "a.txt.aes"
    assert encrypted.exists()

    # Modify timestamp to detect reprocessing
    before = encrypted.stat().st_mtime

    # Second run with resume=True
    config = DirectoryConfig(
        key=aes_key,
        quiet=True,
        resume=True,
        dry_run=False,
        threads=4,
        fast_delete=True,
    )
    encrypt_directory(folder, config)

    after = encrypted.stat().st_mtime

    # File should NOT be re-encrypted
    assert before == after