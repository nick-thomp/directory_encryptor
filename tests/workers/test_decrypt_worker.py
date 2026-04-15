from workers.decrypt_worker import DecryptWorker
from crypto.encrypt_file import encrypt_file


def test_decrypt_worker(tmp_path, aes_key):
    p = tmp_path / "data.txt"
    p.write_text("xyz")

    encrypted = encrypt_file(str(p), aes_key)

    worker = DecryptWorker(
        file_path=encrypted,
        key=aes_key,
        quiet=True,
        dry_run=False,
        fast_delete=True,
    )

    worker()

    assert (tmp_path / "data.txt").read_text() == "xyz"