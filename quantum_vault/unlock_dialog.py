from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout
)

from cryptography.exceptions import InvalidTag


class UnlockDialog(QDialog):

    def __init__(self, session, parent=None):
        super().__init__(parent)

        self.session = session

        self.setWindowTitle("Unlock QuantumVault")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)

        title = QLabel("QuantumVault")
        title.setStyleSheet(
            "font-size: 28px; font-weight: bold; color: #60A5FA;"
        )

        subtitle = QLabel("Enter your master password")

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.password_edit.setPlaceholderText(
            "Master Password"
        )

        self.error_label = QLabel("")
        self.error_label.setWordWrap(True)
        self.error_label.setStyleSheet("color: #F87171;")

        self.unlock_button = QPushButton("Unlock Vault")
        self.unlock_button.setDefault(True)

        self.cancel_button = QPushButton("Cancel")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.password_edit)
        layout.addWidget(self.error_label)
        layout.addWidget(self.unlock_button)
        layout.addWidget(self.cancel_button)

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

        self.unlock_button.clicked.connect(
            self.unlock_vault
        )

        self.cancel_button.clicked.connect(self.reject)

    def unlock_vault(self):
        password = self.password_edit.text()
        self.password_edit.clear()

        try:
            self.session.unlock(password)

        except (InvalidTag, ValueError, OSError):
            self.error_label.setText(
                "Unable to unlock vault. "
                "Check your password and key files."
            )
            return

        self.accept()