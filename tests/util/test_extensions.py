from util.extensions import should_encrypt, is_encrypted
from pathlib import Path


def test_should_encrypt():
    assert should_encrypt(Path("file.txt"))
    assert not should_encrypt(Path("file.unknownext"))


def test_is_encrypted():
    assert is_encrypted(Path("x.aes"))
    assert not is_encrypted(Path("x.txt"))