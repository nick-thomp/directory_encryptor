from workers.decrypt_worker import DecryptWorker
from crypto.encrypt_file import encrypt_file

def test_decrypt_worker_dry_run(tmp_path, aes_key):
    p = tmp_path / "data.txt"
    p.write_text("xyz")

    encrypted = encrypt_file(p, aes_key)

    worker = DecryptWorker(
        file_path=encrypted,
        key=aes_key,
        quiet=True,
        dry_run=True,
        fast_delete=True,
    )

    result = worker()

    assert result is None
    assert encrypted.exists()
    assert p.exists()  # original plaintext still there
