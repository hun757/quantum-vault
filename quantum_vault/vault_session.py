from pathlib import Path

from .key_manager import load_private_key


class VaultSession:

    def __init__(self, directory):
        self.directory = Path(directory)
        self.private_path = self.directory / "private.key"

        self._private_key = None

    @property
    def is_unlocked(self):
        return self._private_key is not None

    def unlock(self, password):
        self.lock()

        self._private_key = load_private_key(
            password,
            self.private_path
        )

    def lock(self):
        self._private_key = None

    def require_private_key(self):
        if not self.is_unlocked:
            raise ValueError("Vault is locked")

        return self._private_key