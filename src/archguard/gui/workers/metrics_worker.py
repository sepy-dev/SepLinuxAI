"""Background worker for periodic metrics collection."""

from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from archguard.gui.app_controller import AppController


class MetricsWorker(QThread):
    snapshot_ready = Signal(object)
    failed = Signal(str)

    def __init__(self, controller: AppController, interval_seconds: int = 3) -> None:
        super().__init__()
        self._controller = controller
        self._interval = interval_seconds
        self._running = True

    def run(self) -> None:
        while self._running:
            try:
                snapshot = self._controller.collect_snapshot(log_lines=50)
                self.snapshot_ready.emit(snapshot)
            except Exception as exc:
                self.failed.emit(str(exc))
            self.msleep(self._interval * 1000)

    def stop(self) -> None:
        self._running = False
        self.wait(3000)
