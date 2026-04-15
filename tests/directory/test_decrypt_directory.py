from directory.encrypt_directory import encrypt_directory
from directory.decrypt_directory import decrypt_directory


# Verify that decrypt_directory can traverse into a directory and decrypt properly
def test_decrypt_directory(nested_dir, config_fast, aes_key):
    encrypt_directory(nested_dir, config_fast)
    decrypt_directory(nested_dir, config_fast)

    assert (nested_dir / "a.txt").read_text() == "A"
    assert (nested_dir / "sub" / "b.txt").read_text() == "B"