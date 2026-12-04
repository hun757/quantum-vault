import argparse
import sys

from getpass import getpass
from pathlib import Path
from cryptography.exceptions import InvalidTag

from .crypto.kem import generate_keypair
from .file_vault import encrypt_file, decrypt_file
from .key_manager import (
    save_public_key,
    save_private_key,
    load_public_key,
    load_private_key
)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="QuantumVault CLI"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Key generation
    keygen = subparsers.add_parser("keygen")
    keygen.add_argument("--out-dir", default="keys")

    # File encryption
    encrypt = subparsers.add_parser("encrypt")
    encrypt.add_argument("source")
    encrypt.add_argument("output")
    encrypt.add_argument(
        "--public-key", default="keys/public.key"
    )

    # File decryption
    decrypt = subparsers.add_parser("decrypt")
    decrypt.add_argument("source")
    decrypt.add_argument("output")
    decrypt.add_argument(
        "--private-key", default="keys/private.key"
    )

    args = parser.parse_args(argv)

    try:
        if args.command == "keygen":
            directory = Path(args.out_dir)

            directory.mkdir(parents=True, exist_ok=True)

            private_path = directory / "private.key"
            public_path = directory / "public.key"

            if private_path.exists() or public_path.exists():
                raise FileExistsError("Key already exists")

            password = getpass("Enter password: ")
            confirm = getpass("Confirm password: ")

            if not password or password != confirm:
                raise ValueError("Invalid or mismatched password")

            private_key, public_key = generate_keypair()

            save_private_key(
                private_key, password, private_path
            )

            save_public_key(public_key, public_path)

            print("Key generation successful")

        elif args.command == "encrypt":
            public_key = load_public_key(args.public_key)

            encrypt_file(
                public_key, args.source, args.output
            )

            print("Encryption successful")

        elif args.command == "decrypt":
            password = getpass("Enter password: ")

            private_key = load_private_key(
                password, args.private_key
            )

            decrypt_file(
                private_key, args.source, args.output
            )

            print("Decryption successful")

        return 0

    except InvalidTag:
        print("Authentication failed", file=sys.stderr)
        return 1

    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())