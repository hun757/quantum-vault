import sys

from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QMessageBox
)
from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QInputDialog,
    QLineEdit
)

from cryptography.exceptions import InvalidTag

from .crypto.kem import generate_keypair
from .file_vault import encrypt_file, decrypt_file
from .key_manager import (
    save_public_key,
    save_private_key,
    load_public_key,
    load_private_key
)


class QuantumVaultWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("QuantumVault")
        self.resize(520, 380)

        layout = QVBoxLayout()
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)

        title = QLabel("QuantumVault")
        title.setObjectName("title")

        subtitle = QLabel("Post-Quantum File Security")

        self.key_button = QPushButton("Generate Key Pair")
        self.encrypt_button = QPushButton("Encrypt File")
        self.decrypt_button = QPushButton("Decrypt File")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(15)

        layout.addWidget(self.key_button)
        layout.addWidget(self.encrypt_button)
        layout.addWidget(self.decrypt_button)

        layout.addStretch()

        layout.addWidget(
            QLabel("ML-KEM-768 | AES-256-GCM | Argon2id")
        )

        self.setLayout(layout)

        self.setStyleSheet("""
            QWidget {
                background-color: #101827;
                color: #E2E8F0;
                font-family: Segoe UI;
                font-size: 14px;
            }

            QLabel#title {
                font-size: 30px;
                font-weight: bold;
                color: #60A5FA;
            }

            QPushButton {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #2563EB;
            }
        """)

        self.key_button.clicked.connect(self.generate_keys)
        self.encrypt_button.clicked.connect(self.encrypt)
        self.decrypt_button.clicked.connect(self.decrypt)

    def generate_keys(self):
        directory = QFileDialog.getExistingDirectory(
            self, "Select key folder"
        )

        if not directory:
            return

        private_path = Path(directory) / "private.key"
        public_path = Path(directory) / "public.key"

        if private_path.exists() or public_path.exists():
            QMessageBox.warning(
                self, "Error", "Keys already exist"
            )
            return

        password, ok = QInputDialog.getText(
            self,
            "Create Password",
            "Enter your password:",
            QLineEdit.EchoMode.Password
        )

        if not ok or not password:
            return

        confirm, ok = QInputDialog.getText(
            self,
            "Confirm Password",
            "Confirm your password:",
            QLineEdit.EchoMode.Password
        )

        if not ok:
            return

        if password != confirm:
            QMessageBox.warning(
                self, "Error", "Passwords do not match"
            )
            return

        try:
            private_key, public_key = generate_keypair()

            save_private_key(
                private_key, password, private_path
            )

            save_public_key(public_key, public_path)

            QMessageBox.information(
                self, "Success", "Key pair generated"
            )

        except (ValueError, OSError) as error:
            QMessageBox.critical(
                self, "Error", str(error)
            )

    def encrypt(self):
        source, _ = QFileDialog.getOpenFileName(
            self, "Select file to encrypt"
        )

        if not source:
            return

        key_path, _ = QFileDialog.getOpenFileName(
            self, "Select public key",
            "", "Key Files (*.key)"
        )

        if not key_path:
            return

        output, _ = QFileDialog.getSaveFileName(
            self,
            "Save encrypted file",
            source + ".qvault",
            "QuantumVault Files (*.qvault)"
        )

        if not output:
            return

        if not output.lower().endswith(".qvault"):
            output += ".qvault"

        try:
            public_key = load_public_key(key_path)

            encrypt_file(public_key, source, output)

            QMessageBox.information(
                self, "Success", "File encrypted successfully"
            )

        except (ValueError, OSError) as error:
            QMessageBox.critical(
                self, "Error", str(error)
            )

    def decrypt(self):
        source, _ = QFileDialog.getOpenFileName(
            self,
            "Select encrypted file",
            "",
            "QuantumVault Files (*.qvault)"
        )

        if not source:
            return

        key_path, _ = QFileDialog.getOpenFileName(
            self, "Select private key",
            "", "Key Files (*.key)"
        )

        if not key_path:
            return

        default_output = Path(source).with_suffix("")
        default_output = default_output.with_name(
            "recovered_" + default_output.name
        )

        output, _ = QFileDialog.getSaveFileName(
            self, "Save decrypted file", str(default_output)
        )

        if not output:
            return

        password, ok = QInputDialog.getText(
            self,
            "Unlock Private Key",
            "Enter your password:",
            QLineEdit.EchoMode.Password
        )

        if not ok:
            return

        try:
            private_key = load_private_key(
                password, key_path
            )

            decrypt_file(private_key, source, output)

            QMessageBox.information(
                self, "Success", "File decrypted successfully"
            )

        except InvalidTag:
            QMessageBox.critical(
                self,
                "Authentication Failed",
                "Wrong password, wrong key or tampered file"
            )

        except (ValueError, OSError) as error:
            QMessageBox.critical(
                self, "Error", str(error)
            )


def main():
    app = QApplication(sys.argv)

    window = QuantumVaultWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()