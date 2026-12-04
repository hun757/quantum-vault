
from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QMessageBox
)

from .profile import profile_status, initialize_profile


def default_key_directory():
    location = QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppLocalDataLocation
    )

    if not location:
        raise OSError("Application data directory unavailable")

    return Path(location) / "keys"


class OnboardingDialog(QDialog):

    def __init__(self, directory):
        super().__init__()

        self.directory = Path(directory)

        self.setWindowTitle("QuantumVault Setup")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(14)

        title = QLabel("QuantumVault")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; color: #60A5FA;"
        )

        subtitle = QLabel("Create Your Secure Vault")

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.password_edit.setPlaceholderText(
            "At least 12 characters"
        )

        self.confirm_edit = QLineEdit()
        self.confirm_edit.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.confirm_edit.setPlaceholderText(
            "Confirm your password"
        )

        self.error_label = QLabel("")
        self.error_label.setWordWrap(True)
        self.error_label.setStyleSheet("color: #F87171;")

        self.create_button = QPushButton("Create Vault")
        self.cancel_button = QPushButton("Cancel")

        notice = QLabel(
            "Keep your password and private key safe. "
            "Existing encrypted files require their original key."
        )
        notice.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(QLabel("Master Password"))
        layout.addWidget(self.password_edit)
        layout.addWidget(QLabel("Confirm Password"))
        layout.addWidget(self.confirm_edit)
        layout.addWidget(self.error_label)
        layout.addWidget(self.create_button)
        layout.addWidget(self.cancel_button)
        layout.addWidget(notice)

        self.setStyleSheet("""
            QDialog {
                background-color: #101827;
            }

            QLabel {
                color: #E2E8F0;
                font-family: Segoe UI;
                font-size: 14px;
            }

            QLineEdit {
                background-color: #1E293B;
                color: #E2E8F0;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 12px;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)

        self.create_button.clicked.connect(self.create_vault)
        self.cancel_button.clicked.connect(self.reject)

    def create_vault(self):
        password = self.password_edit.text()
        confirmation = self.confirm_edit.text()

        self.error_label.clear()
        self.create_button.setEnabled(False)

        try:
            initialize_profile(
                self.directory,
                password,
                confirmation
            )

        except (ValueError, OSError) as error:
            self.error_label.setText(str(error))
            return

        finally:
            self.create_button.setEnabled(True)

        self.password_edit.clear()
        self.confirm_edit.clear()

        self.accept()


def prepare_profile(directory):
    status = profile_status(directory)

    if status == "ready":
        return True

    if status == "incomplete":
        QMessageBox.critical(
            None,
            "Profile Error",
            "Your key files are incomplete. "
            "Restore your original keys before continuing."
        )
        return False

    dialog = OnboardingDialog(directory)

    return (
        dialog.exec() == QDialog.DialogCode.Accepted.value
    )
