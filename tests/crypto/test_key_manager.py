from crypto.key_manager import generate_key, save_key, load_key
from pathlib import Path


# Verify that the key_manager can save/load keys
def test_key_save_load(tmp_path):
    key = generate_key()
    keyfile = tmp_path / "key.bin"

    save_key(key, keyfile)
    loaded = load_key(keyfile)

    assert key == loaded