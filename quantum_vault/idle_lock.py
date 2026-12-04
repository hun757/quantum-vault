from PySide6.QtCore import QObject, QTimer, QEvent
from PySide6.QtWidgets import QApplication


class IdleLockController(QObject):

    ACTIVITY_EVENTS = {
        QEvent.Type.MouseMove,
        QEvent.Type.MouseButtonPress,
        QEvent.Type.MouseButtonDblClick,
        QEvent.Type.KeyPress,
        QEvent.Type.Wheel,
        QEvent.Type.TouchBegin,
        QEvent.Type.TouchUpdate
    }

    def __init__(self, parent, on_timeout, timeout_ms=300000):
        super().__init__(parent)

        self.app = QApplication.instance()
        self.on_timeout = on_timeout
        self.timeout_ms = timeout_ms
        self.running = False

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.handle_timeout)

    def start(self):
        if not self.running:
            self.app.installEventFilter(self)
            self.running = True

        self.timer.start(self.timeout_ms)

    def stop(self):
        self.timer.stop()

        if self.running:
            self.app.removeEventFilter(self)
            self.running = False

    def eventFilter(self, watched, event):
        if (
            self.running
            and event.type() in self.ACTIVITY_EVENTS
        ):
            self.timer.start(self.timeout_ms)

        return False

    def handle_timeout(self):
        self.stop()
        self.on_timeout()