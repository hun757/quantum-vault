from unittest.mock import Mock

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from quantum_vault.idle_lock import IdleLockController


def test_idle_lock_timeout(qtbot):
    widget = QWidget()
    qtbot.addWidget(widget)

    callback = Mock()

    controller = IdleLockController(
        widget, callback, timeout_ms=50
    )

    controller.start()

    try:
        qtbot.waitUntil(
            lambda: callback.call_count == 1,
            timeout=2000
        )

        assert not controller.running

    finally:
        controller.stop()


def test_activity_resets_timer(qtbot):
    widget = QWidget()
    qtbot.addWidget(widget)
    widget.show()

    controller = IdleLockController(
        widget, Mock(), timeout_ms=3000
    )

    controller.start()

    try:
        controller.timer.start(100)

        qtbot.keyClick(widget, Qt.Key.Key_A)

        assert controller.timer.remainingTime() > 1000

    finally:
        controller.stop()


def test_stopped_timer_does_not_lock(qtbot):
    widget = QWidget()
    qtbot.addWidget(widget)

    callback = Mock()

    controller = IdleLockController(
        widget, callback, timeout_ms=50
    )

    controller.start()
    controller.stop()

    qtbot.wait(150)

    callback.assert_not_called()

    assert not controller.running