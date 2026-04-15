import logging
from workers.encrypt_worker import EncryptWorker
from pathlib import Path

def test_encrypt_worker_handles_errors(tmp_path, aes_key, monkeypatch, caplog):
    p = tmp_path / "file.txt"
    p.write_text("hello")

    # Force encrypt_file to raise
    def boom(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr("workers.encrypt_worker.encrypt_file", boom)

    worker = EncryptWorker(
        file_path=p,
        key=aes_key,
        quiet=True,
        dry_run=False,
        fast_delete=True,
    )

    with caplog.at_level(logging.ERROR):
        result = worker()

    assert result is None
    assert any("Failed to encrypt" in r.message for r in caplog.records)