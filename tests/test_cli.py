from quantum_vault.cli import main


def test_cli_workflow(tmp_path, monkeypatch):
    key_dir = tmp_path / "keys"
    source = tmp_path / "sample.txt"
    encrypted = tmp_path / "sample.txt.qvault"
    recovered = tmp_path / "recovered.txt"

    source.write_bytes(b"QuantumVault CLI test")

    monkeypatch.setattr(
        "quantum_vault.cli.getpass",
        lambda _: "TestPassword123"
    )

    assert main([
        "keygen",
        "--out-dir", str(key_dir)
    ]) == 0

    assert main([
        "encrypt",
        str(source),
        str(encrypted),
        "--public-key", str(key_dir / "public.key")
    ]) == 0

    assert main([
        "decrypt",
        str(encrypted),
        str(recovered),
        "--private-key", str(key_dir / "private.key")
    ]) == 0

    assert recovered.read_bytes() == source.read_bytes()


def test_cli_wrong_password(tmp_path, monkeypatch):
    key_dir = tmp_path / "keys"

    monkeypatch.setattr(
        "quantum_vault.cli.getpass",
        lambda _: "CorrectPassword"
    )

    assert main([
        "keygen",
        "--out-dir", str(key_dir)
    ]) == 0

    source = tmp_path / "sample.txt"
    encrypted = tmp_path / "sample.qvault"
    recovered = tmp_path / "recovered.txt"

    source.write_bytes(b"Secret data")

    assert main([
        "encrypt",
        str(source),
        str(encrypted),
        "--public-key", str(key_dir / "public.key")
    ]) == 0

    monkeypatch.setattr(
        "quantum_vault.cli.getpass",
        lambda _: "WrongPassword"
    )

    assert main([
        "decrypt",
        str(encrypted),
        str(recovered),
        "--private-key", str(key_dir / "private.key")
    ]) == 1

    assert not recovered.exists()


def test_keygen_no_overwrite(tmp_path):
    key_dir = tmp_path / "keys"
    key_dir.mkdir()

    private = key_dir / "private.key"
    private.write_bytes(b"Existing key")

    assert main([
        "keygen",
        "--out-dir", str(key_dir)
    ]) == 1

    assert private.read_bytes() == b"Existing key"