import pytest
from pathlib import Path
from crypto.key_manager import generate_key
from directory.config import DirectoryConfig


@pytest.fixture
def aes_key():
    return generate_key()


@pytest.fixture
def sample_file(tmp_path):
    p = tmp_path / "sample.txt"
    p.write_text("hello world")
    return p


@pytest.fixture
def nested_dir(tmp_path):
    root = tmp_path / "root"
    sub = root / "sub"
    sub.mkdir(parents=True)
    (root / "a.txt").write_text("A")
    (sub / "b.txt").write_text("B")
    return root


@pytest.fixture
def config_fast(aes_key):
    return DirectoryConfig(
        key=aes_key,
        quiet=True,
        resume=False,
        dry_run=False,
        threads=4,
        fast_delete=True,
    )


@pytest.fixture
def config_secure(aes_key):
    return DirectoryConfig(
        key=aes_key,
        quiet=True,
        resume=False,
        dry_run=False,
        threads=4,
        fast_delete=False,
    )