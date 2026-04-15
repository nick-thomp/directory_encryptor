from workers.encrypt_worker import EncryptWorker
from pathlib import Path

def test_encrypt_worker_dry_run(tmp_path, aes_key):
    p = tmp_path / "file.txt"
    p.write_text("hello")

    worker = EncryptWorker(
        file_path=p,
        key=aes_key,
        quiet=True,
        dry_run=True,
        fast_delete=True,
    )

    result = worker()

    assert result is None
    assert p.exists()
    assert not (tmp_path / "file.txt.aes").exists()