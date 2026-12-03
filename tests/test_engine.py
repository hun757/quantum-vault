import pytest

from cryptography.exceptions import InvalidTag
from quantum_vault.crypto.kem import generate_keypair
from quantum_vault.crypto.engine import (
    encrypt_message,
    decrypt_message
)


def test_engine_encryption():
    private_key, public_key = generate_keypair()
    data = b"QuantumVault combined encryption"

    kem_ct, nonce, ciphertext = encrypt_message(
        public_key, data
    )

    decrypted = decrypt_message(
        private_key, kem_ct, nonce, ciphertext
    )

    assert decrypted == data


def test_wrong_private_key():
    _, public_key = generate_keypair()
    wrong_private_key, _ = generate_keypair()

    kem_ct, nonce, ciphertext = encrypt_message(
        public_key, b"Secret data"
    )

    with pytest.raises(InvalidTag):
        decrypt_message(
            wrong_private_key,
            kem_ct, nonce, ciphertext
        )


def test_tampered_kem():
    private_key, public_key = generate_keypair()

    kem_ct, nonce, ciphertext = encrypt_message(
        public_key, b"Secret data"
    )

    tampered = bytes([kem_ct[0] ^ 1]) + kem_ct[1:]

    with pytest.raises(InvalidTag):
        decrypt_message(
            private_key,
            tampered, nonce, ciphertext
        )