
from unittest.mock import Mock

import pytest

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog

from quantum_vault import onboarding
from quantum_vault.profile import (
    initialize_profile,
    profile_status
)


PASSWORD = "QuantumVault-Test-123!"


@pytest.fixture
def setup_dialog(qtbot, tmp_path):
    directory = tmp_path / "keys"

    dialog = onboarding.OnboardingDialog(directory)

    qtbot.addWidget(dialog)
    dialog.show()

    return dialog, directory


def test_onboarding_creation(qtbot, setup_dialog):
    dialog, directory = setup_dialog

    dialog.password_edit.setText(PASSWORD)
    dialog.confirm_edit.setText(PASSWORD)

    qtbot.mouseClick(
        dialog.create_button,
        Qt.MouseButton.LeftButton
    )

    assert dialog.result() == QDialog.DialogCode.Accepted.value
    assert profile_status(directory) == "ready"


@pytest.mark.parametrize(
    "password, confirmation",
    [
        (PASSWORD, "DifferentPassword"),
        ("1234", "1234")
    ]
)
def test_onboarding_invalid_password(
    qtbot, setup_dialog, password, confirmation
):
    dialog, directory = setup_dialog

    dialog.password_edit.setText(password)
    dialog.confirm_edit.setText(confirmation)

    qtbot.mouseClick(
        dialog.create_button,
        Qt.MouseButton.LeftButton
    )

    assert dialog.error_label.text()
    assert not directory.exists()


def test_onboarding_cancel(qtbot, setup_dialog):
    dialog, directory = setup_dialog

    qtbot.mouseClick(
        dialog.cancel_button,
        Qt.MouseButton.LeftButton
    )

    assert dialog.result() == QDialog.DialogCode.Rejected.value
    assert not directory.exists()


def test_existing_profile_skips_setup(
    tmp_path, monkeypatch
):
    directory = tmp_path / "keys"

    initialize_profile(directory, PASSWORD, PASSWORD)

    dialog = Mock()

    monkeypatch.setattr(
        onboarding, "OnboardingDialog", dialog
    )

    assert onboarding.prepare_profile(directory)

    dialog.assert_not_called()


def test_incomplete_profile_rejected(
    tmp_path, monkeypatch
):
    directory = tmp_path / "keys"
    directory.mkdir()

    (directory / "private.key").write_bytes(b"test")

    messages = Mock()

    monkeypatch.setattr(
        onboarding, "QMessageBox", messages
    )

    assert not onboarding.prepare_profile(directory)

    messages.critical.assert_called_once()
