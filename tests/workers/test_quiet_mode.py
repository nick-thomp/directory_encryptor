import logging
from workers.encrypt_worker import EncryptWorker
from pathlib import Path

def test_encrypt_worker_quiet_mode(tmp_path, aes_key, caplog):
    p = tmp_path / "file.txt"
    p.write_text("hello")

    worker = EncryptWorker(
        file_path=p,
        key=aes_key,
        quiet=True,
        dry_run=False,
        fast_delete=True,
    )

    with caplog.at_level(logging.INFO):
        worker()

    # No INFO logs should appear
    assert all(record.levelno != logging.INFO for record in caplog.records)