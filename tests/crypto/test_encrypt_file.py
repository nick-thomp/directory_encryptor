from crypto.encrypt_file import encrypt_file
from crypto.decrypt_file import decrypt_file


#Verify that the encrypt_file function works properly
def test_encrypt_file_round_trip(tmp_path, aes_key):
    original = tmp_path / "data.txt"
    original.write_text("secret123")

    encrypted = encrypt_file(str(original), aes_key)
    decrypted = decrypt_file(encrypted, aes_key)

    assert (tmp_path / "data.txt").read_text() == "secret123"