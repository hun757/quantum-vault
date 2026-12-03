from .kem import encapsulate, decapsulate
from .aes import encrypt_data, decrypt_data

CONTEXT = b"QuantumVault-v1"


def encrypt_message(public_key, data):
    secret, kem_ciphertext = encapsulate(public_key)

    aad = CONTEXT + kem_ciphertext

    nonce, ciphertext = encrypt_data(
        secret, data, aad
    )

    return kem_ciphertext, nonce, ciphertext


def decrypt_message(private_key, kem_ciphertext,
                    nonce, ciphertext):

    secret = decapsulate(
        private_key, kem_ciphertext
    )

    aad = CONTEXT + kem_ciphertext

    return decrypt_data(
        secret, nonce, ciphertext, aad
    )