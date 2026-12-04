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
from .onboarding import (
    default_key_directory,
    prepare_profile
)
from PySide6.QtWidgets import QDialog
from .vault_session import VaultSession
from .unlock_dialog import UnlockDialog
from PySide6.QtCore import Qt
from .idle_lock import IdleLockController

class QuantumVaultWindow(QWidget):
    

    def __init__(
        self,
        key_directory=None,
        session=None,
        idle_timeout_ms=300000
    ):
        super().__init__()

        self.session = session
        self.idle_lock = None

        self.key_directory = (
            str(key_directory)
            if key_directory is not None
            else ""
        )
        if self.session is not None:
            self.idle_lock = IdleLockController(
                self,
                self.handle_auto_lock,
                idle_timeout_ms
            )

            if self.session.is_unlocked:
                self.idle_lock.start()    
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
        if self.session is not None:
            self.lock_button = QPushButton("Lock Vault")
            self.lock_button.clicked.connect(self.lock_vault)
            layout.addWidget(self.lock_button)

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
        if not self.can_use_vault():
            return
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
        if not self.can_use_vault():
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
        if not self.can_use_vault():
            return
        source, _ = QFileDialog.getOpenFileName(
            self, "Select file to encrypt"
        )

        if not source:
            return

        key_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select public key",
            self.key_directory,
            "Key Files (*.key)"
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
        if not self.can_use_vault():
            return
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
        if not self.can_use_vault():
            return
        source, _ = QFileDialog.getOpenFileName(
            self,
            "Select encrypted file",
            "",
            "QuantumVault Files (*.qvault)"
        )

        if not source:
            return

        key_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select private key",
            self.key_directory,
            "Key Files (*.key)"
        )

        if not key_path:
            return

        default_output = Path(source).with_suffix("")
        default_output = default_output.with_name(
            "recovered_" + default_output.name
        )

        output, _ = QFileDialog.getSaveFileName(
            self,
            "Save decrypted file",
            str(default_output)
        )

        if not output:
            return
        if not self.can_use_vault():
            return
        try:
            if (
                self.session is not None
                and Path(key_path).resolve()
                == self.session.private_path.resolve()
            ):
                private_key = self.session.require_private_key()

            else:
                password, ok = QInputDialog.getText(
                    self,
                    "Unlock Private Key",
                    "Enter your password:",
                    QLineEdit.EchoMode.Password
                )

                if not ok or not self.can_use_vault():
                    return

                private_key = load_private_key(
                    password,
                    key_path
                )

            decrypt_file(private_key, source, output)

            QMessageBox.information(
                self,
                "Success",
                "File decrypted successfully"
            )

        except InvalidTag:
            QMessageBox.critical(
                self,
                "Authentication Failed",
                "Wrong password, wrong key or tampered file"
            )

        except (ValueError, OSError) as error:
            QMessageBox.critical(
                self,
                "Error",
                str(error)
            )
    def can_use_vault(self):
        return (
            self.session is None
            or self.session.is_unlocked
        )

    def lock_vault(self):
        if self.session is None:
            return

        if not self.session.is_unlocked:
            return

        self.idle_lock.stop()
        self.session.lock()

        dialog = UnlockDialog(self.session, self)

        if (
            dialog.exec() == QDialog.DialogCode.Accepted.value
            and self.session.is_unlocked
        ):
            self.idle_lock.start()

        else:
            self.close()

    def handle_auto_lock(self):
        if self.session is None:
            return

        if not self.session.is_unlocked:
            return

        active_dialog = QApplication.activeModalWidget()

        if active_dialog is not None:
            self.session.lock()

            if isinstance(active_dialog, QDialog):
                active_dialog.reject()
            else:
                active_dialog.close()

            self.close()
            QApplication.instance().quit()
            return

        self.lock_vault()

    def closeEvent(self, event):
        if self.idle_lock is not None:
            self.idle_lock.stop()

        if self.session is not None:
            self.session.lock()

        super().closeEvent(event)
        


def main():
    QApplication.setAttribute(
        Qt.ApplicationAttribute.AA_DontUseNativeDialogs,
        True
    )
    app = QApplication(sys.argv)
    app.setApplicationName("QuantumVault")

    try:
        directory = default_key_directory()

        if not prepare_profile(directory):
            return

    except OSError as error:
        QMessageBox.critical(
            None,
            "Startup Error",
            str(error)
        )
        return
    session = VaultSession(directory)
    dialog = UnlockDialog(session)
    if dialog.exec() != QDialog.DialogCode.Accepted.value:
        session.lock()
        return
    window = QuantumVaultWindow(directory, session)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()