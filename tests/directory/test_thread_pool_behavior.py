from directory.encrypt_directory import encrypt_directory
from directory.config import DirectoryConfig
from pathlib import Path

# Create 50 files and verify that encrypt_directory properly submits all threads to the thread pool
def test_thread_pool_encrypts_all_files(tmp_path, aes_key):
    folder = tmp_path / "root"
    folder.mkdir()

    # Create many files to force concurrency
    for i in range(50):
        (folder / f"f{i}.txt").write_text(f"data-{i}")

    config = DirectoryConfig(
        key=aes_key,
        quiet=True,
        resume=False,
        dry_run=False,
        threads=8,
        fast_delete=True,
    )

    encrypt_directory(folder, config)

    for i in range(50):
        assert (folder / f"f{i}.txt.aes").exists()