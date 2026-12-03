import os
import pytest

from cryptography.exceptions import InvalidTag

from quantum_vault.crypto.aes import (
    encrypt_data,
    decrypt_data
)


def test_aes_encryption():
    key = os.urandom(32)
    data = b"QuantumVault test message"

    nonce, ciphertext = encrypt_data(key, data)

    decrypted = decrypt_data(key, nonce, ciphertext)

    assert decrypted == data


def test_tampered_ciphertext():
    key = os.urandom(32)
    data = b"Secret message"

    nonce, ciphertext = encrypt_data(key, data)

    tampered = ciphertext[:-1] + bytes(
        [ciphertext[-1] ^ 1]
    )

    with pytest.raises(InvalidTag):
        decrypt_data(key, nonce, tampered)