import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def encrypt_data(key, data, aad=None):
    if len(key) != 32:
        raise ValueError("AES-256 requires a 32-byte key")

    nonce = os.urandom(12)

    aes = AESGCM(key)
    ciphertext = aes.encrypt(nonce, data, aad)

    return nonce, ciphertext


def decrypt_data(key, nonce, ciphertext, aad=None):
    if len(key) != 32:
        raise ValueError("AES-256 requires a 32-byte key")

    if len(nonce) != 12:
        raise ValueError("Invalid nonce length")

    aes = AESGCM(key)

    return aes.decrypt(nonce, ciphertext, aad)