from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM768PrivateKey


def generate_keypair():
    private_key = MLKEM768PrivateKey.generate()
    public_key = private_key.public_key()

    return private_key, public_key


def encapsulate(public_key):
    shared_secret, ciphertext = public_key.encapsulate()

    return shared_secret, ciphertext


def decapsulate(private_key, ciphertext):
    shared_secret = private_key.decapsulate(ciphertext)

    return shared_secret