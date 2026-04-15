from workers.encrypt_worker import EncryptWorker
from crypto.decrypt_file import decrypt_file
from pathlib import Path


def test_encrypt_worker(tmp_path, aes_key):
    p = tmp_path / "file.txt"
    p.write_text("hello")

    worker = EncryptWorker(
        file_path=p,
        key=aes_key,
        quiet=True,
        dry_run=False,
        fast_delete=True,
    )

    worker()

    encrypted = p.with_suffix(".txt.aes")
    assert encrypted.exists()

    decrypted = decrypt_file(str(encrypted), aes_key)
    assert (tmp_path / "file.txt").read_text() == "hello"