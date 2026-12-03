from pathlib import Path

from .crypto.engine import (
    encrypt_message,
    decrypt_message
)

MAGIC = b"QVLT\x01"
KEM_SIZE = 1088
NONCE_SIZE = 12
TAG_SIZE = 16

HEADER_SIZE = len(MAGIC) + KEM_SIZE + NONCE_SIZE
MAX_FILE_SIZE = 32 * 1024 * 1024


def read_limited(path, limit):
    with Path(path).open("rb") as file:
        data = file.read(limit + 1)

    if len(data) > limit:
        raise ValueError("File is too large")

    return data


def encrypt_file(public_key, source_path, output_path):
    data = read_limited(source_path, MAX_FILE_SIZE)

    kem_ct, nonce, ciphertext = encrypt_message(
        public_key, data
    )

    payload = MAGIC + kem_ct + nonce + ciphertext

    with Path(output_path).open("xb") as file:
        file.write(payload)


def decrypt_file(private_key, source_path, output_path):
    payload = read_limited(
        source_path,
        MAX_FILE_SIZE + HEADER_SIZE + TAG_SIZE
    )

    if not payload.startswith(MAGIC):
        raise ValueError("Invalid QuantumVault file")

    if len(payload) < HEADER_SIZE + TAG_SIZE:
        raise ValueError("Incomplete QuantumVault file")

    start = len(MAGIC)
    end = start + KEM_SIZE

    kem_ct = payload[start:end]
    nonce = payload[end:HEADER_SIZE]
    ciphertext = payload[HEADER_SIZE:]

    data = decrypt_message(
        private_key, kem_ct, nonce, ciphertext
    )

    with Path(output_path).open("xb") as file:
        file.write(data)