from pathlib import Path
from tempfile import TemporaryDirectory

from .crypto.kem import generate_keypair
from .key_manager import save_private_key, save_public_key


def profile_status(directory):
    directory = Path(directory)

    if directory.is_symlink():
        return "incomplete"

    if not directory.exists():
        return "new"

    private_path = directory / "private.key"
    public_path = directory / "public.key"

    if private_path.is_file() and public_path.is_file():
        return "ready"

    return "incomplete"


def initialize_profile(directory, password, confirmation):
    directory = Path(directory)

    if profile_status(directory) != "new":
        raise FileExistsError("Profile already exists")

    if password != confirmation:
        raise ValueError("Passwords do not match")

    if len(password) < 12:
        raise ValueError(
            "Password must contain at least 12 characters"
        )

    directory.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(
        prefix=".setup-",
        dir=directory.parent
    ) as temp_dir:

        staged = Path(temp_dir) / "keys"
        staged.mkdir()

        private_key, public_key = generate_keypair()

        save_private_key(
            private_key,
            password,
            staged / "private.key"
        )

        save_public_key(
            public_key,
            staged / "public.key"
        )

        staged.rename(directory)