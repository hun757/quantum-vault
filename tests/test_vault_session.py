
from unittest.mock import Mock

import pytest

from cryptography.exceptions import InvalidTag

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog

from quantum_vault import gui
from quantum_vault.profile import initialize_profile
from quantum_vault.vault_session import VaultSession
from quantum_vault.unlock_dialog import UnlockDialog
from quantum_vault.file_vault import encrypt_file
from quantum_vault.key_manager import load_public_key


PASSWORD = "QuantumVault-Test-123!"


@pytest.fixture
def session(tmp_path):
    directory = tmp_path / "keys"

    initialize_profile(directory, PASSWORD, PASSWORD)

    return VaultSession(directory)


def test_session_lock_unlock(session):
    assert not session.is_unlocked

    with pytest.raises(ValueError):
        session.require_private_key()

    session.unlock(PASSWORD)

    assert session.is_unlocked
    assert session.require_private_key() is not None

    session.lock()

    assert not session.is_unlocked

    with pytest.raises(ValueError):
        session.require_private_key()


def test_wrong_password(session):
    session.unlock(PASSWORD)

    with pytest.raises((InvalidTag, ValueError)):
        session.unlock("WrongPassword")

    assert not session.is_unlocked


def test_unlock_dialog_success(qtbot, session):
    dialog = UnlockDialog(session)

    qtbot.addWidget(dialog)
    dialog.show()

    dialog.password_edit.setText(PASSWORD)

    qtbot.mouseClick(
        dialog.unlock_button,
        Qt.MouseButton.LeftButton
    )

    assert session.is_unlocked
    assert dialog.result() == QDialog.DialogCode.Accepted.value


def test_unlock_dialog_wrong_password(qtbot, session):
    dialog = UnlockDialog(session)

    qtbot.addWidget(dialog)
    dialog.show()

    dialog.password_edit.setText("WrongPassword")

    qtbot.mouseClick(
        dialog.unlock_button,
        Qt.MouseButton.LeftButton
    )

    assert not session.is_unlocked
    assert dialog.error_label.text()


def test_lock_button(qtbot, session, monkeypatch):
    session.unlock(PASSWORD)

    window = gui.QuantumVaultWindow(
        session.directory, session
    )

    qtbot.addWidget(window)
    window.show()

    dialog = Mock()

    def unlock_again():
        assert not session.is_unlocked

        session.unlock(PASSWORD)

        return QDialog.DialogCode.Accepted.value

    dialog.exec.side_effect = unlock_again

    monkeypatch.setattr(
        gui, "UnlockDialog", Mock(return_value=dialog)
    )

    qtbot.mouseClick(
        window.lock_button,
        Qt.MouseButton.LeftButton
    )

    assert session.is_unlocked

    dialog.exec.assert_called_once()

    window.close()

    assert not session.is_unlocked


def test_lock_cancel(qtbot, session, monkeypatch):
    session.unlock(PASSWORD)

    window = gui.QuantumVaultWindow(
        session.directory, session
    )

    qtbot.addWidget(window)
    window.show()

    dialog = Mock()

    dialog.exec.return_value = (
        QDialog.DialogCode.Rejected.value
    )

    monkeypatch.setattr(
        gui, "UnlockDialog", Mock(return_value=dialog)
    )

    qtbot.mouseClick(
        window.lock_button,
        Qt.MouseButton.LeftButton
    )

    assert not session.is_unlocked
    assert not window.isVisible()


def test_decrypt_uses_session(
    qtbot, session, tmp_path, monkeypatch
):
    session.unlock(PASSWORD)

    source = tmp_path / "sample.txt"
    encrypted = tmp_path / "sample.qvault"
    output = tmp_path / "recovered.txt"

    source.write_bytes(b"QuantumVault session test")

    public_key = load_public_key(
        session.directory / "public.key"
    )

    encrypt_file(public_key, source, encrypted)

    window = gui.QuantumVaultWindow(
        session.directory, session
    )

    qtbot.addWidget(window)
    window.show()

    files = Mock()
    inputs = Mock()
    messages = Mock()

    files.getOpenFileName.side_effect = [
        (str(encrypted), ""),
        (str(session.private_path), "")
    ]

    files.getSaveFileName.return_value = (
        str(output), ""
    )

    monkeypatch.setattr(gui, "QFileDialog", files)
    monkeypatch.setattr(gui, "QInputDialog", inputs)
    monkeypatch.setattr(gui, "QMessageBox", messages)

    qtbot.mouseClick(
        window.decrypt_button,
        Qt.MouseButton.LeftButton
    )

    assert output.read_bytes() == source.read_bytes()

    inputs.getText.assert_not_called()

    messages.information.assert_called_once()


def test_main_passes_session(tmp_path, monkeypatch):
    directory = tmp_path / "keys"

    app = Mock()
    app.exec.return_value = 0

    session = Mock()

    dialog = Mock()
    dialog.exec.return_value = (
        QDialog.DialogCode.Accepted.value
    )

    window_factory = Mock()

    monkeypatch.setattr(
        gui, "QApplication", Mock(return_value=app)
    )

    monkeypatch.setattr(
        gui, "default_key_directory",
        Mock(return_value=directory)
    )

    monkeypatch.setattr(
        gui, "prepare_profile", Mock(return_value=True)
    )

    monkeypatch.setattr(
        gui, "VaultSession", Mock(return_value=session)
    )

    monkeypatch.setattr(
        gui, "UnlockDialog", Mock(return_value=dialog)
    )

    monkeypatch.setattr(
        gui, "QuantumVaultWindow", window_factory
    )

    with pytest.raises(SystemExit):
        gui.main()

    window_factory.assert_called_once_with(
        directory, session
    )
