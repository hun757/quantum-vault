import os
from pathlib import Path

from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from cryptography.hazmat.primitives.asymmetric.mlkem import (
    MLKEM768PrivateKey,
    MLKEM768PublicKey
)

from .crypto.aes import encrypt_data, decrypt_data

MAGIC = b"QVKEY\x01"


def derive_key(password, salt):
    if not password:
        raise ValueError("Password cannot be empty")

    kdf = Argon2id(
        salt=salt,
        length=32,
        iterations=3,
        lanes=4,
        memory_cost=64 * 1024
    )

    return kdf.derive(password.encode("utf-8"))


def save_public_key(public_key, path):
    with Path(path).open("xb") as file:
        file.write(public_key.public_bytes_raw())


def load_public_key(path):
    with Path(path).open("rb") as file:
        data = file.read(1185)

    return MLKEM768PublicKey.from_public_bytes(data)


def save_private_key(private_key, password, path):
    salt = os.urandom(16)
    key = derive_key(password, salt)

    seed = private_key.private_bytes_raw()

    nonce, ciphertext = encrypt_data(
        key, seed, MAGIC + salt
    )

    with Path(path).open("xb") as file:
        file.write(MAGIC + salt + nonce + ciphertext)


def load_private_key(password, path):
    with Path(path).open("rb") as file:
        data = file.read(115)

    if len(data) != 114 or not data.startswith(MAGIC):
        raise ValueError("Invalid private key file")

    salt = data[6:22]
    nonce = data[22:34]
    ciphertext = data[34:]

    key = derive_key(password, salt)

    seed = decrypt_data(
        key, nonce, ciphertext, MAGIC + salt
    )

    return MLKEM768PrivateKey.from_seed_bytes(seed)