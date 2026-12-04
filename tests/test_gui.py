
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from PySide6.QtCore import Qt
from quantum_vault import gui


PASSWORD = "QuantumVault-Test-123!"


@pytest.fixture
def ui(qtbot, monkeypatch, tmp_path):
    files = Mock()
    inputs = Mock()
    messages = Mock()

    files.getExistingDirectory.return_value = ""
    files.getOpenFileName.return_value = ("", "")
    files.getSaveFileName.return_value = ("", "")

    inputs.getText.return_value = ("", False)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(gui, "QFileDialog", files)
    monkeypatch.setattr(gui, "QInputDialog", inputs)
    monkeypatch.setattr(gui, "QMessageBox", messages)

    window = gui.QuantumVaultWindow()

    qtbot.addWidget(window)
    window.show()

    def click(button):
        qtbot.mouseClick(
            button,
            Qt.MouseButton.LeftButton
        )

    return SimpleNamespace(
        window=window,
        files=files,
        inputs=inputs,
        messages=messages,
        click=click
    )


def create_keys(ui, directory):
    ui.files.getExistingDirectory.return_value = str(directory)

    ui.inputs.getText.side_effect = [
        (PASSWORD, True),
        (PASSWORD, True)
    ]

    ui.click(ui.window.key_button)

    private_path = directory / "private.key"
    public_path = directory / "public.key"

    assert private_path.is_file()
    assert public_path.is_file()

    return private_path, public_path


@pytest.fixture
def encrypted_sample(ui, tmp_path):
    private_path, public_path = create_keys(ui, tmp_path)

    source = tmp_path / "sample.txt"
    source.write_bytes(b"QuantumVault GUI test")

    output = tmp_path / "encrypted"
    encrypted = tmp_path / "encrypted.qvault"

    ui.messages.reset_mock()

    ui.files.getOpenFileName.side_effect = [
        (str(source), ""),
        (str(public_path), "")
    ]

    ui.files.getSaveFileName.return_value = (
        str(output), ""
    )

    ui.click(ui.window.encrypt_button)

    assert encrypted.is_file()

    ui.messages.information.assert_called_once()

    return source, encrypted, private_path


def decrypt_sample(ui, encrypted, private_path, output, password):
    ui.messages.reset_mock()

    ui.files.getOpenFileName.side_effect = [
        (str(encrypted), ""),
        (str(private_path), "")
    ]

    ui.files.getSaveFileName.return_value = (
        str(output), ""
    )

    ui.inputs.getText.side_effect = [
        (password, True)
    ]

    ui.click(ui.window.decrypt_button)


def test_gui_window(ui):
    assert ui.window.windowTitle() == "QuantumVault"
    assert ui.window.key_button.text() == "Generate Key Pair"
    assert ui.window.encrypt_button.text() == "Encrypt File"
    assert ui.window.decrypt_button.text() == "Decrypt File"


def test_gui_key_generation(ui, tmp_path):
    private_path, public_path = create_keys(ui, tmp_path)

    assert private_path.stat().st_size > 0
    assert public_path.stat().st_size > 0

    ui.messages.information.assert_called_once()


def test_gui_password_mismatch(ui, tmp_path):
    ui.files.getExistingDirectory.return_value = str(tmp_path)

    ui.inputs.getText.side_effect = [
        ("password123", True),
        ("different-password", True)
    ]

    ui.click(ui.window.key_button)

    assert not (tmp_path / "private.key").exists()
    assert not (tmp_path / "public.key").exists()

    ui.messages.warning.assert_called_once_with(
        ui.window,
        "Error",
        "Passwords do not match"
    )


def test_gui_empty_password(ui, tmp_path):
    ui.files.getExistingDirectory.return_value = str(tmp_path)

    ui.inputs.getText.return_value = ("", True)

    ui.click(ui.window.key_button)

    assert not (tmp_path / "private.key").exists()
    assert not (tmp_path / "public.key").exists()


def test_gui_existing_keys(ui, tmp_path):
    private_path = tmp_path / "private.key"
    public_path = tmp_path / "public.key"

    private_path.write_bytes(b"existing-private")
    public_path.write_bytes(b"existing-public")

    ui.files.getExistingDirectory.return_value = str(tmp_path)

    ui.click(ui.window.key_button)

    assert private_path.read_bytes() == b"existing-private"
    assert public_path.read_bytes() == b"existing-public"

    ui.messages.warning.assert_called_once()

    ui.inputs.getText.assert_not_called()


def test_gui_encryption(encrypted_sample):
    source, encrypted, _ = encrypted_sample

    assert encrypted.suffix == ".qvault"
    assert encrypted.read_bytes() != source.read_bytes()


def test_gui_decryption(ui, tmp_path, encrypted_sample):
    source, encrypted, private_path = encrypted_sample

    output = tmp_path / "recovered.txt"

    decrypt_sample(
        ui,
        encrypted,
        private_path,
        output,
        PASSWORD
    )

    assert output.is_file()
    assert output.read_bytes() == source.read_bytes()

    ui.messages.information.assert_called_once()


def test_gui_wrong_password(ui, tmp_path, encrypted_sample):
    _, encrypted, private_path = encrypted_sample

    output = tmp_path / "recovered.txt"

    decrypt_sample(
        ui,
        encrypted,
        private_path,
        output,
        "WrongPassword"
    )

    assert not output.exists()

    ui.messages.critical.assert_called_once()
    ui.messages.information.assert_not_called()


def test_gui_tampered_file(ui, tmp_path, encrypted_sample):
    _, encrypted, private_path = encrypted_sample

    data = bytearray(encrypted.read_bytes())
    data[-1] ^= 1

    encrypted.write_bytes(data)

    output = tmp_path / "recovered.txt"

    decrypt_sample(
        ui,
        encrypted,
        private_path,
        output,
        PASSWORD
    )

    assert not output.exists()

    ui.messages.critical.assert_called_once()
    ui.messages.information.assert_not_called()


def test_gui_cancel_file_selection(ui):
    ui.click(ui.window.encrypt_button)

    ui.files.getOpenFileName.assert_called_once()
    ui.files.getSaveFileName.assert_not_called()

    ui.messages.information.assert_not_called()
    ui.messages.critical.assert_not_called()
