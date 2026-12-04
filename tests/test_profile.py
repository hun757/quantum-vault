import pytest

from quantum_vault.profile import (
    profile_status,
    initialize_profile
)


PASSWORD = "QuantumVault-Test-123!"


def test_profile_creation(tmp_path):
    directory = tmp_path / "keys"

    assert profile_status(directory) == "new"

    initialize_profile(
        directory, PASSWORD, PASSWORD
    )

    assert profile_status(directory) == "ready"
    assert (directory / "private.key").is_file()
    assert (directory / "public.key").is_file()


def test_password_mismatch(tmp_path):
    directory = tmp_path / "keys"

    with pytest.raises(ValueError):
        initialize_profile(
            directory,
            PASSWORD,
            "DifferentPassword"
        )

    assert not directory.exists()


def test_short_password(tmp_path):
    directory = tmp_path / "keys"

    with pytest.raises(ValueError):
        initialize_profile(directory, "1234", "1234")

    assert not directory.exists()


def test_profile_no_overwrite(tmp_path):
    directory = tmp_path / "keys"

    initialize_profile(directory, PASSWORD, PASSWORD)

    private_before = (directory / "private.key").read_bytes()
    public_before = (directory / "public.key").read_bytes()

    with pytest.raises(FileExistsError):
        initialize_profile(directory, PASSWORD, PASSWORD)

    assert (directory / "private.key").read_bytes() == private_before
    assert (directory / "public.key").read_bytes() == public_before


def test_incomplete_profile(tmp_path):
    directory = tmp_path / "keys"
    directory.mkdir()

    (directory / "private.key").write_bytes(b"test")

    assert profile_status(directory) == "incomplete"

    with pytest.raises(FileExistsError):
        initialize_profile(directory, PASSWORD, PASSWORD)