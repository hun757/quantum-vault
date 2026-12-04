import pytest

from cryptography.exceptions import InvalidTag

from quantum_vault.crypto.kem import generate_keypair
from quantum_vault.crypto.engine import (
    encrypt_message,
    decrypt_message
)
from quantum_vault.key_manager import (
    save_public_key,
    load_public_key,
    save_private_key,
    load_private_key
)


def test_key_storage(tmp_path):
    private_key, public_key = generate_keypair()

    private_path = tmp_path / "private.key"
    public_path = tmp_path / "public.key"
    password = "QuantumVault-test-password"

    save_private_key(private_key, password, private_path)
    save_public_key(public_key, public_path)

    loaded_private = load_private_key(
        password, private_path
    )

    loaded_public = load_public_key(public_path)

    data = b"Key storage test"

    kem_ct, nonce, ciphertext = encrypt_message(
        loaded_public, data
    )

    assert decrypt_message(
        loaded_private, kem_ct, nonce, ciphertext
    ) == data


def test_wrong_password(tmp_path):
    private_key, _ = generate_keypair()
    path = tmp_path / "private.key"

    save_private_key(private_key, "CorrectPassword", path)

    with pytest.raises(InvalidTag):
        load_private_key("WrongPassword", path)