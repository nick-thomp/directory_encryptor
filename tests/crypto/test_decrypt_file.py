from crypto.encrypt_file import encrypt_file
from crypto.decrypt_file import decrypt_file


# Verify that decrypt_file function works properly
def test_decrypt_file(tmp_path, aes_key):
    p = tmp_path / "msg.txt"
    p.write_text("hello")

    encrypted = encrypt_file(str(p), aes_key)
    decrypted = decrypt_file(encrypted, aes_key)

    assert (tmp_path / "msg.txt").read_text() == "hello"