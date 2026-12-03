import pytest

from cryptography.exceptions import InvalidTag
from quantum_vault.crypto.kem import generate_keypair
from quantum_vault.file_vault import (
    encrypt_file,
    decrypt_file
)


def test_file_encryption(tmp_path):
    private_key, public_key = generate_keypair()

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "original.txt.qvault"
    recovered = tmp_path / "recovered.txt"

    original.write_bytes(b"QuantumVault file test")

    encrypt_file(public_key, original, encrypted)
    decrypt_file(private_key, encrypted, recovered)

    assert encrypted.exists()
    assert recovered.read_bytes() == original.read_bytes()


def test_file_tampering(tmp_path):
    private_key, public_key = generate_keypair()

    original = tmp_path / "original.txt"
    encrypted = tmp_path / "encrypted.qvault"
    recovered = tmp_path / "recovered.txt"

    original.write_bytes(b"Secret file")

    encrypt_file(public_key, original, encrypted)

    data = bytearray(encrypted.read_bytes())
    data[-1] ^= 1

    encrypted.write_bytes(data)

    with pytest.raises(InvalidTag):
        decrypt_file(private_key, encrypted, recovered)

    assert not recovered.exists()


def test_invalid_file(tmp_path):
    private_key, _ = generate_keypair()

    invalid = tmp_path / "invalid.qvault"
    recovered = tmp_path / "recovered.txt"

    invalid.write_bytes(b"Invalid file format")

    with pytest.raises(ValueError):
        decrypt_file(private_key, invalid, recovered)

    assert not recovered.exists()