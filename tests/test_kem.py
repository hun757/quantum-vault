from quantum_vault.crypto.kem import (
    generate_keypair,
    encapsulate,
    decapsulate
)


def test_mlkem():
    private_key, public_key = generate_keypair()

    secret1, ciphertext = encapsulate(public_key)

    secret2 = decapsulate(private_key, ciphertext)

    assert secret1 == secret2
    assert len(secret1) == 32