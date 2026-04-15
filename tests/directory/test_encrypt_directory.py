from directory.encrypt_directory import encrypt_directory
from crypto.decrypt_file import decrypt_file
from pathlib import Path


# Verify that encrypt_directory can traverse into a directory and encrypt properly
def test_encrypt_directory_round_trip(nested_dir, config_fast, aes_key):
    encrypt_directory(nested_dir, config_fast)

    encrypted_files = list(nested_dir.rglob("*.aes"))
    assert len(encrypted_files) == 2

    for ef in encrypted_files:
        decrypt_file(str(ef), aes_key)

    assert (nested_dir / "a.txt").read_text() == "A"
    assert (nested_dir / "sub" / "b.txt").read_text() == "B"